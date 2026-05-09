import streamlit as st
from datetime import date
import requests
import pandas as pd
import altair as alt

API_URL = "http://localhost:8000"

def analytics_by_category_tab():
    st.subheader("Expense Analytics")
    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input("Start Date", date(2024, 8, 1))

    with col2:
        end_date = st.date_input("End Date", date(2024, 8, 31))

    if st.button("Get Analytics"):
        date_range = {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d")
        }

        response = requests.post(f"{API_URL}/analytics/", json=date_range)

        if response.status_code == 200:
            analytics_data = response.json()

            # Convert to DataFrame
            data_list = []
            for category, details in analytics_data.items():
                data_list.append({
                    "Category": category,
                    "Amount": details["amount"],
                    "Percentage": details["percentage"]
                })

            df = pd.DataFrame(data_list)

            # ---- TABLE ----
            st.write("### 📊 Expense Table")
            st.dataframe(df, use_container_width=True)

            # ---- BAR CHART (Styled) ----
            st.write("### 📈 Expense Bar Chart")

            bar_chart = alt.Chart(df).mark_bar().encode(
                x=alt.X("Category:N",
                        sort="-y",
                        axis=alt.Axis(labelAngle=-45, labelFontSize=12, titleFontSize=14)),
                y=alt.Y("Amount:Q"),
                tooltip=["Category", "Amount", "Percentage"]
            ).properties(
                height=400
            )

            st.altair_chart(bar_chart, use_container_width=True)

            # ---- PIE CHART ----
            st.write("### 🥧 Expense Distribution")

            pie_chart = alt.Chart(df).mark_arc().encode(
                theta="Amount:Q",
                color="Category:N",
                tooltip=["Category", "Amount", "Percentage"]
            )

            st.altair_chart(pie_chart, use_container_width=True)

        else:
            st.error("Failed to retrieve analytics")