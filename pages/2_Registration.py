"""
pages/2_Registration.py
Register a new customer and auto-generate a Customer ID.
"""

import streamlit as st
from datetime import date
from database.database import init_db, add_customer, generate_customer_id

st.set_page_config(page_title="Customer Registration", page_icon="👤", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("👤 Customer Registration")
st.markdown("---")

new_id = generate_customer_id()
st.info(f"Auto-generated Customer ID: **{new_id}**")

with st.form("registration_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name *")
        dob = st.date_input("Date of Birth *", min_value=date(1900, 1, 1), max_value=date.today())
        gender = st.selectbox("Gender *", ["Male", "Female", "Other"])
    with col2:
        mobile = st.text_input("Mobile Number *", max_chars=10)
        email = st.text_input("Email Address *")
        address = st.text_area("Residential Address *")

    submitted = st.form_submit_button("✅ Register Customer", use_container_width=True)

    if submitted:
        if not name or not mobile or not email or not address:
            st.error("Please fill in all required fields.")
        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Mobile number must be exactly 10 digits.")
        else:
            add_customer(new_id, name, str(dob), gender, mobile, email, address)
            st.success(f"✅ Customer **{name}** registered successfully with ID **{new_id}**.")
            st.info("Next step: go to **📄 Upload Document** to continue KYC onboarding.")
