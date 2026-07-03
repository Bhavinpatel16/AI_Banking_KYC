"""
pages/6_Verification_History.py
Search verification history by customer name, mobile, document number,
status, or date.
"""

import streamlit as st
import pandas as pd
from database.database import init_db, search_verifications

st.set_page_config(page_title="Verification History", page_icon="📝", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("📝 Verification History")
st.markdown("---")

with st.form("search_form"):
    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input("Customer Name")
        status = st.selectbox("Verification Status", ["All", "VERIFIED", "REJECTED"])
    with col2:
        mobile = st.text_input("Mobile Number")
        date = st.date_input("Verification Date", value=None)
    with col3:
        doc_number = st.text_input("Document Number")

    search_clicked = st.form_submit_button("🔎 Search", use_container_width=True)

date_str = str(date) if date else ""
results = search_verifications(
    name=name, mobile=mobile, doc_number=doc_number, status=status, date=date_str
)

st.markdown("---")
st.write(f"Found **{len(results)}** record(s)")

if results:
    df = pd.DataFrame(results)
    display_cols = ["customer_id", "name", "mobile", "document_number",
                     "match_score", "verification_status", "verification_date", "verified_by"]
    display_cols = [c for c in display_cols if c in df.columns]
    df_display = df[display_cols].rename(columns={
        "customer_id": "Customer ID",
        "name": "Name",
        "mobile": "Mobile",
        "document_number": "Document No.",
        "match_score": "Similarity (%)",
        "verification_status": "Status",
        "verification_date": "Date",
        "verified_by": "Verified By",
    })
    st.dataframe(df_display, use_container_width=True, hide_index=True)
else:
    st.info("No matching verification records found.")
