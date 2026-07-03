"""
pages/1_Dashboard.py
Displays KYC statistics and charts.
"""

import streamlit as st
import pandas as pd
from database.database import init_db, get_dashboard_stats

st.set_page_config(page_title="Dashboard", page_icon="🏠", layout="wide")
init_db()

if not st.session_state.get("logged_in"):
    st.warning("Please log in from the main page first.")
    st.stop()

st.title("🏠 Dashboard")
st.markdown("---")

stats = get_dashboard_stats()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Customers", stats["total_customers"])
col2.metric("Pending KYC", stats["pending"])
col3.metric("Approved KYC", stats["approved"])
col4.metric("Rejected KYC", stats["rejected"])

col5, col6 = st.columns(2)
col5.metric("Today's Registrations", stats["today_registrations"])
col6.metric("Today's Verifications", stats["today_verifications"])

st.markdown("---")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📈 Daily KYC Verifications")
    if stats["daily_kyc"]:
        df_daily = pd.DataFrame(stats["daily_kyc"]).sort_values("day")
        df_daily = df_daily.rename(columns={"day": "Date", "cnt": "Verifications"})
        st.bar_chart(df_daily.set_index("Date"))
    else:
        st.info("No verification data yet.")

with chart_col2:
    st.subheader("📅 Monthly KYC Verifications")
    if stats["monthly_kyc"]:
        df_monthly = pd.DataFrame(stats["monthly_kyc"]).sort_values("month")
        df_monthly = df_monthly.rename(columns={"month": "Month", "cnt": "Verifications"})
        st.bar_chart(df_monthly.set_index("Month"))
    else:
        st.info("No verification data yet.")

st.subheader("✅ Approval Rate")
total_processed = stats["approved"] + stats["rejected"]
if total_processed > 0:
    approval_rate = round((stats["approved"] / total_processed) * 100, 1)
    st.progress(approval_rate / 100)
    st.write(f"**{approval_rate}%** of processed verifications were approved "
             f"({stats['approved']} verified / {stats['rejected']} rejected).")
else:
    st.info("No verifications processed yet.")
