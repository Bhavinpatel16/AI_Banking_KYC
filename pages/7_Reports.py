"""
pages/7_Reports.py
Generate and download a professional PDF verification report for a customer.
"""

import os
import streamlit as st
from database.database import (
    init_db, get_all_customers, get_customer, get_latest_document,
    get_latest_verification,
)
from utils.pdf_report import generate_report

st.set_page_config(page_title="PDF Reports", page_icon="📄", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("📄 PDF Verification Report")
st.markdown("---")

customers = get_all_customers()
if not customers:
    st.warning("No customers found. Please register a customer first.")
    st.stop()

customer_options = {f"{c['name']} ({c['customer_id']})": c["customer_id"] for c in customers}
selected_label = st.selectbox("Select Customer *", list(customer_options.keys()))
customer_id = customer_options[selected_label]

customer = get_customer(customer_id)
document = get_latest_document(customer_id)
verification = get_latest_verification(customer_id)

st.subheader("Preview")
col1, col2, col3 = st.columns(3)
with col1:
    st.write("**Customer**")
    st.write(customer["name"])
    st.write(customer["customer_id"])
with col2:
    st.write("**Document**")
    st.write(document["document_type"] if document else "Not uploaded")
    st.write(document["document_number"] if document else "-")
with col3:
    st.write("**Verification**")
    if verification:
        st.write(f"{verification['match_score']}% — {verification['verification_status']}")
    else:
        st.write("Not verified yet")

logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "bank_logo.png")

if st.button("📄 Generate PDF Report", use_container_width=True):
    with st.spinner("Generating report..."):
        filepath = generate_report(
            customer, document or {}, verification or {},
            logo_path=logo_path if os.path.exists(logo_path) else None,
        )
    st.success("✅ Report generated successfully!")

    with open(filepath, "rb") as f:
        st.download_button(
            "⬇️ Download PDF Report",
            data=f,
            file_name=os.path.basename(filepath),
            mime="application/pdf",
            use_container_width=True,
        )
