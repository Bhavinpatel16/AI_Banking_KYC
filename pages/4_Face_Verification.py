"""
pages/4_Face_Verification.py
Capture a live selfie via webcam, run AI face verification against the
uploaded ID document, and display the similarity score + result.
"""

import os
import streamlit as st
from database.database import (
    init_db, get_all_customers, get_latest_document,
    add_face_verification,
)
from utils.face_match import verify_faces

st.set_page_config(page_title="Face Verification", page_icon="📷", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

SELFIE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "selfies")
os.makedirs(SELFIE_DIR, exist_ok=True)

st.title("📷 AI Face Verification")
st.markdown("---")

customers = get_all_customers()
if not customers:
    st.warning("No customers found. Please register a customer first.")
    st.stop()

customer_options = {f"{c['name']} ({c['customer_id']})": c["customer_id"] for c in customers}
selected_label = st.selectbox("Select Customer *", list(customer_options.keys()))
customer_id = customer_options[selected_label]

document = get_latest_document(customer_id)
if not document or not document.get("front_image_path") or not os.path.exists(document["front_image_path"]):
    st.warning("No uploaded document found for this customer. Please upload a document first.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    st.subheader("🪪 ID Document Photo")
    st.image(document["front_image_path"], use_container_width=True)

with col2:
    st.subheader("🤳 Live Selfie Capture")
    selfie = st.camera_input("Open webcam and capture a selfie")

st.markdown("---")

if selfie is not None:
    selfie_path = os.path.join(SELFIE_DIR, f"{customer_id}_selfie.jpg")
    with open(selfie_path, "wb") as f:
        f.write(selfie.getbuffer())

    st.write("✅ Selfie captured. Click below to run verification.")

    if st.button("🔍 Run AI Face Verification", use_container_width=True):
        with st.spinner("Detecting faces and generating embeddings (TensorFlow)..."):
            result = verify_faces(document["front_image_path"], selfie_path)

        add_face_verification(
            customer_id, selfie_path, result["similarity"], result["status"],
            verified_by=st.session_state.get("username", "admin"),
        )

        st.markdown("---")
        st.subheader("📊 Verification Result")

        rcol1, rcol2 = st.columns(2)
        with rcol1:
            st.metric("Similarity Score", f"{result['similarity']}%")
        with rcol2:
            if result["status"] == "VERIFIED":
                st.success(f"Status: ✅ {result['status']}")
            else:
                st.error(f"Status: ❌ {result['status']}")

        st.caption(result.get("message", ""))
        st.info("Go to **📋 Customer Management** or **📄 PDF Reports** to view the full record.")
else:
    st.info("👆 Capture a selfie above to continue.")
