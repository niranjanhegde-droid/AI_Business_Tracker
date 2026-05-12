import streamlit as st
import pandas as pd
import os
from database import init_db, get_sales, get_expenses, add_sale, add_expense
from reports import (monthly_revenue_chart, expense_by_category,
                     top_products, profit_by_category, profit_loss_summary)
from forecasting import forecast_sales
from anomaly import detect_anomalies
from ai_insights import get_insights, chat_with_data

# ── CONFIG ──────────────────────────────────────────────
st.set_page_config(page_title="AI Business Tracker",
                   page_icon="💼", layout="wide")
init_db()
os.environ["ANTHROPIC_API_KEY"] = "AIzaSyAaOXPwap2Tj6QJKH_UsIKAEXfo-d30ftg"  # ← replace

# ── SIDEBAR ─────────────────────────────────────────────
st.sidebar.title("💼 Business Tracker")
menu = st.sidebar.radio("", [
    "📊 Dashboard", "🛒 Sales", "💸 Expenses",
    "🔮 Forecast", "🚨 Anomaly Detection",
    "💡 AI Insights", "🤖 AI Chatbot", "📈 Reports"
])

sales_df  = get_sales()
expense_df = get_expenses()

# ── DASHBOARD ───────────────────────────────────────────
if menu == "📊 Dashboard":
    st.title("📊 Business Dashboard")
    revenue, expenses, profit = profit_loss_summary(sales_df, expense_df)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Revenue",  f"${revenue:,.0f}")
    c2.metric("💸 Expenses", f"${expenses:,.0f}")
    c3.metric("📈 Profit",   f"${profit:,.0f}",
              delta="Profit" if profit >= 0 else "Loss")
    c4.metric("📦 Transactions", len(sales_df))

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        fig = monthly_revenue_chart(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = expense_by_category(expense_df)
        if fig: st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = top_products(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)
    with col4:
        fig = profit_by_category(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)

# ── SALES ───────────────────────────────────────────────
elif menu == "🛒 Sales":
    st.title("🛒 Sales Manager")
    with st.expander("➕ Add Sale", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            date = st.date_input("Date")
            product = st.text_input("Product")
            category = st.selectbox("Category",
                ["Furniture","Office Supplies","Technology"])
        with c2:
            quantity  = st.number_input("Quantity", min_value=1, step=1)
            unit_price = st.number_input("Unit Price ($)", min_value=0.0, step=1.0)
            profit_val = st.number_input("Profit ($)", step=1.0)
        if st.button("Add Sale ✅", use_container_width=True):
            add_sale(str(date), product, category,
                     quantity, unit_price, profit_val)
            st.success("Sale added!")
            st.rerun()

    st.subheader(f"All Sales ({len(sales_df)} records)")
    st.dataframe(sales_df, use_container_width=True)
    if not sales_df.empty:
        csv = sales_df.to_csv(index=False)
        st.download_button("📥 Export CSV", csv, "sales.csv")

# ── EXPENSES ────────────────────────────────────────────
elif menu == "💸 Expenses":
    st.title("💸 Expense Manager")
    with st.expander("➕ Add Expense", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            date = st.date_input("Date")
            category = st.selectbox("Category",
                ["Furniture","Office Supplies","Technology",
                 "Rent","Salaries","Marketing","Utilities"])
        with c2:
            description = st.text_input("Description")
            amount = st.number_input("Amount ($)", min_value=0.0, step=10.0)
        if st.button("Add Expense ✅", use_container_width=True):
            add_expense(str(date), category, description, amount)
            st.success("Expense added!")
            st.rerun()

    st.subheader(f"All Expenses ({len(expense_df)} records)")
    st.dataframe(expense_df, use_container_width=True)
    if not expense_df.empty:
        csv = expense_df.to_csv(index=False)
        st.download_button("📥 Export CSV", csv, "expenses.csv")

# ── FORECAST ────────────────────────────────────────────
elif menu == "🔮 Forecast":
    st.title("🔮 Sales Forecasting")
    days = st.slider("Forecast horizon (days)", 7, 90, 30)
    fig, msg = forecast_sales(sales_df, days)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        st.info(msg)
    else:
        st.warning(msg)

# ── ANOMALY ─────────────────────────────────────────────
elif menu == "🚨 Anomaly Detection":
    st.title("🚨 Anomaly Detection")
    fig, flagged, msg = detect_anomalies(expense_df)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        st.warning(msg)
        if not flagged.empty:
            st.subheader("Flagged Records")
            st.dataframe(flagged, use_container_width=True)
    else:
        st.info(msg)

# ── AI INSIGHTS ─────────────────────────────────────────
elif menu == "💡 AI Insights":
    st.title("💡 AI Business Insights")
    st.caption("Powered by Claude AI")
    if st.button("🤖 Generate Insights", use_container_width=True):
        with st.spinner("Analyzing your business data..."):
            insights = get_insights(sales_df, expense_df)
            st.markdown(insights)

# ── CHATBOT ─────────────────────────────────────────────
elif menu == "🤖 AI Chatbot":
    st.title("🤖 AI Business Assistant")
    st.caption("Ask anything about your business data!")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("e.g. What is my best selling product?"):
        st.session_state.chat_history.append(
            {"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Thinking..."):
            reply = chat_with_data(
                st.session_state.chat_history, sales_df, expense_df)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)

# ── REPORTS ─────────────────────────────────────────────
elif menu == "📈 Reports":
    st.title("📈 Full Reports")
    col1, col2 = st.columns(2)
    with col1:
        fig = monthly_revenue_chart(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)
        fig = expense_by_category(expense_df)
        if fig: st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = top_products(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)
        fig = profit_by_category(sales_df)
        if fig: st.plotly_chart(fig, use_container_width=True)

    st.subheader("📥 Export Data")
    c1, c2 = st.columns(2)
    with c1:
        if not sales_df.empty:
            st.download_button("Download Sales CSV",
                sales_df.to_csv(index=False), "sales.csv")
    with c2:
        if not expense_df.empty:
            st.download_button("Download Expenses CSV",
                expense_df.to_csv(index=False), "expenses.csv")