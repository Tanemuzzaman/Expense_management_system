import streamlit as st
import requests
import pandas as pd
import altair as alt
from datetime import date

API_URL = "http://localhost:8000"

def analytics_by_months_tab():
    st.subheader("📅 Monthly Expense Analytics")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input("Start Date", date(2024, 1, 1))

    with col2:
        end_date = st.date_input("End Date", date(2024, 12, 31))

    if st.button("Get Monthly Analytics"):

        date_range = {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d")
        }

        response = requests.post(f"{API_URL}/analytics/monthly", json=date_range)

        if response.status_code == 200:
            data = response.json()

            # ---- Convert to DataFrame ----
            data_list = []
            for month, details in data.items():
                data_list.append({
                    "Month": month,
                    "Amount": details["amount"]
                })

            df = pd.DataFrame(data_list)
            if df.empty:
                st.warning("No expense data found for selected date range.")
                return
            

            # Optional: sort months (if names like Jan, Feb...)
            month_order = ["Jan","Feb","Mar","Apr","May","Jun",
                           "Jul","Aug","Sep","Oct","Nov","Dec"]

            df["Month"] = pd.Categorical(df["Month"], categories=month_order, ordered=True)
            df = df.sort_values("Month")

            # ---- TABLE ----
            st.write("### 📊 Monthly Table")
            st.dataframe(df, use_container_width=True)

            # ---- BAR CHART ----
            st.write("### 📈 Monthly Bar Chart")

            bar_chart = alt.Chart(df).mark_bar().encode(
                x=alt.X("Month:N",
                        axis=alt.Axis(labelAngle=-45, labelFontSize=12)),
                y="Amount:Q",
                tooltip=["Month", "Amount"]
            ).properties(height=400)

            # Add labels on bars
            text = bar_chart.mark_text(
                align='center',
                baseline='bottom',
                dy=-5
            ).encode(text='Amount:Q')

            st.altair_chart(bar_chart + text, use_container_width=True)

            # ---- PIE CHART ----
            st.write("### 🥧 Monthly Distribution")

            pie_chart = alt.Chart(df).mark_arc(innerRadius=50).encode(
                theta="Amount:Q",
                color="Month:N",
                tooltip=["Month", "Amount"]
            )

            st.altair_chart(pie_chart, use_container_width=True)

        else:
            st.error("Failed to retrieve monthly analytics")