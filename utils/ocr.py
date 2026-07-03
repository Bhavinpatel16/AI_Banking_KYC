"""
utils/ocr.py
Extracts text information (name, DOB, document number, address) from an
identity document image using EasyOCR + OpenCV preprocessing.
"""

import re
import os
import cv2
import numpy as np

_reader = None


def get_reader():
    """Lazy-load EasyOCR reader (it's slow to initialize)."""
    global _reader
    if _reader is None:
        import easyocr
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader


def preprocess_image(image_path: str):
    """Enhanced OpenCV preprocessing to improve OCR accuracy on ID card scans."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 1. CLAHE for contrast improvement (better than histogram equalization on documents)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    
    # 2. Bilateral filter to smooth while preserving edges (better than regular blur)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    
    # 3. Adaptive thresholding for text extraction
    gray = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
    )
    
    # 4. Optional morphological operations to clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    gray = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel, iterations=1)
    
    return gray


# Words that commonly appear as printed labels/boilerplate on ID cards.
# Used to (a) exclude label lines from being mistaken for a name/address, and
# (b) stop the "last resort" fallback from grabbing a label instead of real data.
LABEL_KEYWORDS = [
    "government", "govt", "india", "male", "female", "dob", "date", "birth",
    "income", "tax", "department", "permanent", "account", "number", "card",
    "authority", "unique", "identification", "republic", "passport",
    "license", "licence", "driving", "aadhaar", "signature", "father",
    "name", "address", "issue", "expiry", "valid", "sign", "no.", "toll",
    "queries", "sector", "plot", "unit", "services", "kendra", "found",
    "lost", "return", "inform", "kindly",
]

MIN_CONFIDENCE = 0.45  # Increased from 0.35 to filter out junk text better


def extract_dob(text_lines):
    """Search all lines for a date pattern (DD/MM/YYYY, DD-MM-YYYY, etc.)."""
    date_pattern = re.compile(r"\b(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})\b")
    for line in text_lines:
        match = date_pattern.search(line)
        if match:
            return match.group(1)
    return ""


def extract_document_number(text_lines, document_type="Aadhaar Card"):
    """
    Extract a document number based on the expected pattern for the doc type.
    Searches line-by-line first (to avoid a pattern accidentally matching
    across two unrelated lines), then falls back to the joined text.
    A strict pattern match is trusted even in the fallback stage; only the
    *last-resort* generic fallback is blacklist-filtered, since that's the
    one prone to grabbing label words like "INCOME".
    """
    patterns = {
        "Aadhaar Card": r"\b(\d{4}\s?\d{4}\s?\d{4})\b",
        "PAN Card": r"\b([A-Z]{5}\s?\d{4}\s?[A-Z])\b",
        "Passport": r"\b([A-PR-WY][0-9]\s?\d{6})\b",
        "Driving License": r"\b([A-Z]{2}[\-\s]?\d{2}[\-\s]?\d{4,11})\b",
    }
    pattern = patterns.get(document_type)

    if pattern:
        for line in text_lines:
            match = re.search(pattern, line.upper())
            if match:
                return re.sub(r"\s+", "", match.group(1)) if document_type == "PAN Card" else match.group(1)
        joined = " ".join(text_lines)
        match = re.search(pattern, joined.upper())
        if match:
            return re.sub(r"\s+", "", match.group(1)) if document_type == "PAN Card" else match.group(1)

    # Last-resort fallback: any long alphanumeric token that ISN'T a known label word
    for line in text_lines:
        for token in re.findall(r"\b([A-Z0-9]{6,15})\b", line.upper()):
            if token.lower() not in LABEL_KEYWORDS and not any(k in token.lower() for k in LABEL_KEYWORDS):
                return token
    return ""


def extract_name(text_lines):
    """
    Two-pass name extraction:
    1) Label-based (most reliable): find a line containing the word "name"
       (but not "father's name") and return the very next line — this
       matches how virtually all Indian ID cards are laid out.
    2) Heuristic fallback: a short, all-alphabetic, non-label line.
    """
    # Pass 1: label-based
    for i, line in enumerate(text_lines):
        lower = line.lower()
        if "name" in lower and "father" not in lower:
            if i + 1 < len(text_lines):
                candidate = text_lines[i + 1].strip()
                words = candidate.split()
                if candidate and all(w.replace(".", "").isalpha() for w in words) and 1 <= len(words) <= 5:
                    return candidate

    # Pass 2: heuristic fallback
    candidates = []
    for line in text_lines:
        clean = line.strip()
        if not clean or len(clean) < 3:
            continue
        lower = clean.lower()
        if any(k in lower for k in LABEL_KEYWORDS):
            continue
        if re.search(r"\d", clean):
            continue
        words = clean.split()
        if 1 <= len(words) <= 4 and all(w.replace(".", "").isalpha() for w in words):
            candidates.append(clean)

    return candidates[0] if candidates else ""


def extract_address(text_lines):
    """Heuristic: longest line with digits/commas, excluding label/boilerplate lines."""
    address_lines = [
        l for l in text_lines
        if len(l) > 15
        and ("," in l or re.search(r"\d", l))
        and not any(k in l.lower() for k in LABEL_KEYWORDS)
    ]
    return max(address_lines, key=len) if address_lines else ""


def extract_info(image_path: str, document_type: str = "Aadhaar Card") -> dict:
    """
    Main entry point: runs OCR on the given document image and returns a
    dictionary with extracted name, DOB, document number, and address.

    Uses preprocessed image for better accuracy on ID card scans.
    Filters out low-confidence OCR detections (glare, texture, artifacts on
    the card commonly get misread as short garbage tokens) before running
    any of the extraction heuristics.
    """
    reader = get_reader()
    
    # Preprocess the image for better OCR accuracy
    preprocessed = preprocess_image(image_path)
    
    # Save preprocessed image to a temp file for EasyOCR to read
    import tempfile
    temp_dir = tempfile.gettempdir()
    temp_preprocessed_path = os.path.join(temp_dir, "kyc_ocr_preprocessed.jpg")
    
    if preprocessed is not None:
        cv2.imwrite(temp_preprocessed_path, preprocessed)
        ocr_input = temp_preprocessed_path
    else:
        # Fallback to original if preprocessing fails
        ocr_input = image_path
    
    raw_results = reader.readtext(ocr_input, detail=1, paragraph=False)

    text_lines = [
        text.strip()
        for (_bbox, text, confidence) in raw_results
        if text.strip() and confidence >= MIN_CONFIDENCE
    ]

    return {
        "raw_text": text_lines,
        "name": extract_name(text_lines),
        "dob": extract_dob(text_lines),
        "document_number": extract_document_number(text_lines, document_type),
        "address": extract_address(text_lines),
    }
