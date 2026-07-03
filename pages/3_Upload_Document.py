"""
pages/3_Upload_Document.py
Upload identity documents, preview them, run OCR extraction, and save.
"""

import os
import streamlit as st
from database.database import init_db, get_all_customers, add_document
from utils.ocr import extract_info

st.set_page_config(page_title="Document Upload", page_icon="📄", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "documents")
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.title("📄 Document Upload")
st.markdown("---")

customers = get_all_customers()
if not customers:
    st.warning("No customers found. Please register a customer first.")
    st.stop()

customer_options = {f"{c['name']} ({c['customer_id']})": c["customer_id"] for c in customers}
selected_label = st.selectbox("Select Customer *", list(customer_options.keys()))
customer_id = customer_options[selected_label]

document_type = st.selectbox(
    "Document Type *", ["Aadhaar Card", "PAN Card", "Passport", "Driving License"]
)

col1, col2 = st.columns(2)
with col1:
    front_file = st.file_uploader("Upload Front Side *", type=["jpg", "jpeg", "png"], key="front")
with col2:
    back_file = st.file_uploader("Upload Back Side (Optional)", type=["jpg", "jpeg", "png"], key="back")

if front_file:
    st.subheader("Preview")
    prev_col1, prev_col2 = st.columns(2)
    with prev_col1:
        st.image(front_file, caption="Front Side", use_column_width=True)
    if back_file:
        with prev_col2:
            st.image(back_file, caption="Back Side", use_column_width=True)

if st.button("💾 Save Document & Run OCR", use_container_width=True, disabled=not front_file):
    front_path = os.path.join(UPLOAD_DIR, f"{customer_id}_front.jpg")
    with open(front_path, "wb") as f:
        f.write(front_file.getbuffer())

    back_path = ""
    if back_file:
        back_path = os.path.join(UPLOAD_DIR, f"{customer_id}_back.jpg")
        with open(back_path, "wb") as f:
            f.write(back_file.getbuffer())

    with st.spinner("Running OCR extraction (EasyOCR + OpenCV preprocessing)..."):
        try:
            extracted = extract_info(front_path, document_type)
        except Exception as e:
            st.error(f"OCR extraction failed: {e}")
            extracted = {"name": "", "dob": "", "document_number": "", "address": ""}

    add_document(
        customer_id, document_type, extracted["document_number"],
        front_path, back_path,
        extracted["name"], extracted["dob"], extracted["address"],
    )

    st.success("✅ Document saved successfully!")

    st.subheader("🔍 Extracted Information (Review Before Verification)")
    ecol1, ecol2 = st.columns(2)
    with ecol1:
        st.text_input("Extracted Name", value=extracted["name"], disabled=True)
        st.text_input("Extracted DOB", value=extracted["dob"], disabled=True)
    with ecol2:
        st.text_input("Extracted Document Number", value=extracted["document_number"], disabled=True)
        st.text_input("Extracted Address", value=extracted["address"], disabled=True)

    with st.expander("🛠️ Raw OCR text (for debugging extraction accuracy)"):
        if extracted.get("raw_text"):
            for line in extracted["raw_text"]:
                st.text(line)
        else:
            st.caption("No text detected — try a clearer, well-lit, non-glare photo.")

    st.info("Next step: go to **📷 Face Verification** to capture a live selfie and verify identity.")
