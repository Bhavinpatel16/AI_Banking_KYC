"""
utils/face_match.py
AI Face Verification workflow:
  1. Detect face on the uploaded ID card image.
  2. Detect face on the live selfie image.
  3. Crop each image down to just the face (critical — an ID card photo
     contains a lot of non-face content, which badly hurts embedding
     quality if fed to the model uncropped).
  4. Generate facial embeddings (TensorFlow, via DeepFace's Facenet model).
  5. Compare embeddings.
  6. Calculate a similarity score (0-100%).
  7. Return the verification result.

Uses OpenCV Haar Cascade both as a fast pre-check for "is there a face
here" and to crop the face region before handing it to DeepFace.
"""

import os
import tempfile
import cv2
import numpy as np

SIMILARITY_THRESHOLD = 60.0  # % similarity required to mark as VERIFIED (fallback path only)


def _preprocess_for_detection(image_path: str):
    """Enhance image contrast & clarity to improve face detection on poor-quality ID scans."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Improve contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return enhanced


def detect_face(image_path: str) -> bool:
    """
    Quick check using OpenCV Haar Cascade to confirm a face is present.
    More sensitive detection with preprocessing for poor-quality ID photos.
    """
    img = cv2.imread(image_path)
    if img is None:
        return False
    
    # Try enhanced version first, then fallback to standard
    enhanced = _preprocess_for_detection(image_path)
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    # Enhanced detection (more sensitive)
    faces = face_cascade.detectMultiScale(enhanced, scaleFactor=1.05, minNeighbors=3, minSize=(50, 50))
    
    # Fallback to standard detection if no faces found
    if len(faces) == 0:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))
    
    return len(faces) > 0


def crop_largest_face(image_path: str, save_path: str = None):
    """
    Detect and crop the largest face in an image with better robustness.
    Uses preprocessing and adjustable parameters for ID card photos.
    """
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    # Try enhanced detection first
    enhanced = _preprocess_for_detection(image_path)
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    # First try: sensitive detection on enhanced image
    faces = face_cascade.detectMultiScale(enhanced, scaleFactor=1.05, minNeighbors=3, minSize=(50, 50))
    
    # Fallback: standard detection
    if len(faces) == 0:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60))
    
    if len(faces) == 0:
        return None
    
    # Pick the largest face
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    
    # Better padding: more padding for better context, but not too much
    pad = int(0.25 * max(w, h))
    x1, y1 = max(0, x - pad), max(0, y - pad)
    x2, y2 = min(img.shape[1], x + w + pad), min(img.shape[0], y + h + pad)
    
    crop = img[y1:y2, x1:x2]
    
    if save_path:
        cv2.imwrite(save_path, crop)
        return save_path
    return crop


def _distance_to_similarity(distance: float, threshold: float) -> float:
    """
    Converts a DeepFace distance score into an intuitive 0-100% similarity,
    anchored so that exactly-at-threshold = 50%, not an arbitrary cliff to 0%.
    Genuine matches (distance well below threshold) land in the 70-100% range;
    non-matches decay smoothly below 50% instead of hard-clipping to 0.
    """
    if distance <= threshold:
        similarity = 50 + ((threshold - distance) / threshold) * 50
    else:
        similarity = 50 * (threshold / distance)
    return round(max(0.0, min(similarity, 99.9)), 1)


def verify_faces(id_image_path: str, selfie_image_path: str) -> dict:
    """
    Compares the face on the ID document with the live selfie using
    DeepFace (TensorFlow/Keras backend, Facenet model) to generate
    embeddings and compute similarity.

    Returns a dict: {similarity, status, distance, id_face_found, selfie_face_found}
    """
    id_face_found = detect_face(id_image_path)
    selfie_face_found = detect_face(selfie_image_path)

    if not id_face_found or not selfie_face_found:
        return {
            "similarity": 0.0,
            "status": "REJECTED",
            "distance": None,
            "id_face_found": id_face_found,
            "selfie_face_found": selfie_face_found,
            "message": "Could not detect a face in one or both images.",
        }

    # Crop both images down to just the face before embedding — this is the
    # single biggest accuracy factor, since ID card photos contain a lot of
    # non-face content (text, QR codes, background) that otherwise pollutes
    # the embedding.
    tmp_dir = tempfile.gettempdir()
    id_crop_path = os.path.join(tmp_dir, "kyc_id_face_crop.jpg")
    selfie_crop_path = os.path.join(tmp_dir, "kyc_selfie_face_crop.jpg")

    id_cropped = crop_largest_face(id_image_path, id_crop_path)
    selfie_cropped = crop_largest_face(selfie_image_path, selfie_crop_path)

    # If cropping failed for some reason, fall back to the original images
    compare_id_path = id_cropped or id_image_path
    compare_selfie_path = selfie_cropped or selfie_image_path

    try:
        from deepface import DeepFace

        result = DeepFace.verify(
            img1_path=compare_id_path,
            img2_path=compare_selfie_path,
            model_name="Facenet",
            detector_backend="skip",  # we already cropped the face ourselves
            enforce_detection=False,
        )
        distance = result.get("distance", 1.0)
        threshold = result.get("threshold", 0.4)
        verified = result.get("verified", False)

        similarity = _distance_to_similarity(distance, threshold)
        status = "VERIFIED" if verified else "REJECTED"

        return {
            "similarity": similarity,
            "status": status,
            "distance": round(distance, 4),
            "id_face_found": True,
            "selfie_face_found": True,
            "message": "Verification complete.",
        }

    except Exception as e:
        # Fallback: simple pixel-histogram similarity if DeepFace/TensorFlow
        # is unavailable (e.g. model weights could not be downloaded).
        similarity = _fallback_similarity(compare_id_path, compare_selfie_path, already_cropped=True)
        status = "VERIFIED" if similarity >= SIMILARITY_THRESHOLD else "REJECTED"
        return {
            "similarity": similarity,
            "status": status,
            "distance": None,
            "id_face_found": True,
            "selfie_face_found": True,
            "message": f"Used fallback comparison (DeepFace error: {e}).",
        }


def _fallback_similarity(id_image_path: str, selfie_image_path: str, already_cropped: bool = False) -> float:
    """A crude backup similarity measure using cropped-face histogram correlation."""
    if already_cropped:
        id_crop = cv2.imread(id_image_path)
        selfie_crop = cv2.imread(selfie_image_path)
    else:
        id_crop = crop_largest_face(id_image_path)
        selfie_crop = crop_largest_face(selfie_image_path)

    if id_crop is None or selfie_crop is None:
        return 0.0

    size = (150, 150)
    id_resized = cv2.resize(id_crop, size)
    selfie_resized = cv2.resize(selfie_crop, size)

    id_hsv = cv2.cvtColor(id_resized, cv2.COLOR_BGR2HSV)
    selfie_hsv = cv2.cvtColor(selfie_resized, cv2.COLOR_BGR2HSV)

    hist_id = cv2.calcHist([id_hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
    hist_selfie = cv2.calcHist([selfie_hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
    cv2.normalize(hist_id, hist_id)
    cv2.normalize(hist_selfie, hist_selfie)

    correlation = cv2.compareHist(hist_id, hist_selfie, cv2.HISTCMP_CORREL)
    similarity = max(0.0, min(correlation, 1.0)) * 100
    return round(similarity, 1)