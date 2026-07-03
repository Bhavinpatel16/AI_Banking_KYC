"""
pages/8_Settings.py
Basic admin settings — change password.
"""

import streamlit as st
from database.database import init_db, get_connection, hash_password, verify_admin

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("⚙️ Settings")
st.markdown("---")

st.subheader("🔑 Change Admin Password")

with st.form("change_password_form"):
    current_password = st.text_input("Current Password", type="password")
    new_password = st.text_input("New Password", type="password")
    confirm_password = st.text_input("Confirm New Password", type="password")
    submitted = st.form_submit_button("Update Password", use_container_width=True)

    if submitted:
        username = st.session_state.get("username", "admin")
        if not verify_admin(username, current_password):
            st.error("Current password is incorrect.")
        elif len(new_password) < 6:
            st.error("New password must be at least 6 characters long.")
        elif new_password != confirm_password:
            st.error("New passwords do not match.")
        else:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "UPDATE admin SET password = ? WHERE username = ?",
                (hash_password(new_password), username),
            )
            conn.commit()
            conn.close()
            st.success("✅ Password updated successfully.")

st.markdown("---")
st.subheader("ℹ️ About")
st.write(
    "AI Banking KYC Verification System — a portfolio/demo project. "
    "It does not connect to UIDAI, Aadhaar, PAN, or any government verification service. "
    "All data is stored locally in an SQLite database."
)
