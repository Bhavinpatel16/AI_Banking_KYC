"""
app.py
Entry point for the AI Banking KYC Verification System.
Handles Admin Login and session management. Once logged in, use the
sidebar to navigate to Dashboard, Registration, Document Upload,
Face Verification, Customer Management, Verification History, and Reports.
"""

import streamlit as st
from database.database import init_db, verify_admin

st.set_page_config(
    page_title="AI Banking KYC Verification System",
    page_icon="🏦",
    layout="wide",
)

# Initialize the database (creates tables + default admin on first run)
init_db()

# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""


def login_screen():
    st.markdown(
        "<h1 style='text-align:center;'>🏦 AI Banking KYC Verification System</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center; color:gray;'>Portfolio Demo Project — "
        "not connected to UIDAI / Aadhaar / PAN / any government service.</p>",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.subheader("🔐 Admin Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if verify_admin(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid username or password.")


def main_app():
    st.sidebar.markdown(f"### 👋 Welcome, {st.session_state.username}")
    st.sidebar.markdown("---")

    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    st.markdown(
        "<h1 style='text-align:center;'>🏦 AI Banking KYC Verification System</h1>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        """
        ### Welcome to the KYC Verification Platform

        Use the **sidebar navigation (Pages)** to access:

        - 🏠 **Dashboard** — overview of KYC stats and charts
        - 👤 **Customer Registration** — onboard a new customer
        - 📄 **Document Upload** — upload identity documents + OCR extraction
        - 📷 **Face Verification** — live selfie capture + AI face match
        - 📋 **Customer Management** — search, view, edit, delete customers
        - 📝 **Verification History** — search past verification records
        - 📄 **PDF Reports** — generate and download verification reports

        > This is a portfolio/demo project. All data is stored locally in SQLite —
        > no real banking or government systems are involved.
        """
    )


if st.session_state.logged_in:
    main_app()
else:
    login_screen()
