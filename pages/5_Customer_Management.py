"""
pages/5_Customer_Management.py
Search, view, edit, and delete customers. View their uploaded documents.
"""

import os
import streamlit as st
from database.database import (
    init_db, get_all_customers, search_customers, update_customer,
    delete_customer, get_documents_by_customer, get_latest_verification,
)

st.set_page_config(page_title="Customer Management", page_icon="📋", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("📋 Customer Management")
st.markdown("---")

keyword = st.text_input("🔎 Search by Name / Mobile / Customer ID / Email")
customers = search_customers(keyword) if keyword else get_all_customers()

if not customers:
    st.info("No customers found.")
    st.stop()

st.write(f"Showing **{len(customers)}** customer(s)")

for c in customers:
    verification = get_latest_verification(c["customer_id"])
    status_badge = "⚪ Pending"
    if verification:
        status_badge = "✅ Verified" if verification["verification_status"] == "VERIFIED" else "❌ Rejected"

    with st.expander(f"{c['name']} — {c['customer_id']} — {status_badge}"):
        tab1, tab2, tab3 = st.tabs(["👁️ View / ✏️ Edit", "📄 Documents", "⚠️ Delete"])

        with tab1:
            with st.form(f"edit_form_{c['customer_id']}"):
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input("Full Name", value=c["name"], key=f"name_{c['customer_id']}")
                    dob = st.text_input("Date of Birth", value=c["dob"], key=f"dob_{c['customer_id']}")
                    gender = st.selectbox(
                        "Gender", ["Male", "Female", "Other"],
                        index=["Male", "Female", "Other"].index(c["gender"]) if c["gender"] in ["Male", "Female", "Other"] else 0,
                        key=f"gender_{c['customer_id']}",
                    )
                with col2:
                    mobile = st.text_input("Mobile", value=c["mobile"], key=f"mobile_{c['customer_id']}")
                    email = st.text_input("Email", value=c["email"], key=f"email_{c['customer_id']}")
                    address = st.text_area("Address", value=c["address"], key=f"address_{c['customer_id']}")

                if st.form_submit_button("💾 Save Changes"):
                    update_customer(c["customer_id"], name, dob, gender, mobile, email, address)
                    st.success("Customer updated successfully.")
                    st.rerun()

        with tab2:
            docs = get_documents_by_customer(c["customer_id"])
            if not docs:
                st.info("No documents uploaded yet.")
            for d in docs:
                st.write(f"**{d['document_type']}** — {d['document_number']}")
                dcol1, dcol2 = st.columns(2)
                if d["front_image_path"] and os.path.exists(d["front_image_path"]):
                    with dcol1:
                        st.image(d["front_image_path"], caption="Front", width=250)
                if d["back_image_path"] and os.path.exists(d["back_image_path"]):
                    with dcol2:
                        st.image(d["back_image_path"], caption="Back", width=250)

        with tab3:
            st.warning("This will permanently delete the customer and all related records.")
            if st.button("🗑️ Delete Customer", key=f"delete_{c['customer_id']}"):
                delete_customer(c["customer_id"])
                st.success("Customer deleted.")
                st.rerun()
