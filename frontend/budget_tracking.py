import streamlit as st
import requests
import pandas as pd
import altair as alt
from datetime import date

API_URL = "http://localhost:8000"


def budget_tracking_tab():

    st.subheader("💰 Budget Tracking")

    # ==================================================
    # SET BUDGET SECTION
    # ==================================================

    st.write("## Set Monthly Budget")
    categories = ["Rent", "Food", "Shopping", "Entertainment", "Other"]

    col1, col2 = st.columns(2)

    with col1:
        category = st.selectbox(
            "Category",
             options=categories,
        )

    with col2:
        budget_amount = st.number_input(
            "Budget Amount",
            min_value=0.0,
            step=10.0
        )

    budget_month = st.date_input(
        "Budget Month",
        date.today()
    )

    if st.button("Save Budget"):

        payload = {
            "category": category,
            "month": budget_month.strftime("%Y-%m-%d"),
            "budget_amount": budget_amount
        }

        response = requests.post(
            f"{API_URL}/budget",
            json=payload
        )

        if response.status_code == 200:
            st.success("Budget saved successfully")

        else:
            st.write("STATUS:", response.status_code)
            st.write("RESPONSE:", response.text)

    st.divider()

    # ==================================================
    # ANALYSIS SECTION
    # ==================================================

    st.write("## Budget Analysis")

    selected_month = st.date_input(
        "Select Month",
        date.today(),
        key="budget_analysis_month"
    )

    if st.button("Get Budget Analysis"):

        response = requests.get(
            f"{API_URL}/budget/{selected_month.strftime('%Y-%m-%d')}"
        )

        if response.status_code == 200:

            data = response.json()

            df = pd.DataFrame(data)

            if df.empty:
                st.warning("No data found")
                return

            # ------------------------------------------
            # STATUS COLUMN
            # ------------------------------------------

            def get_status(row):

                if pd.isna(row["budget"]):
                    return "❓ No Budget"

                elif row["remaining"] < 0:
                    return "⚠ Over Budget"

                else:
                    return "✅ Within Budget"

            df["status"] = df.apply(get_status, axis=1)

            # ------------------------------------------
            # TABLE
            # ------------------------------------------

            st.write("### 📊 Budget Table")

            st.dataframe(
                df,
                use_container_width=True
            )

            # ------------------------------------------
            # METRICS
            # ------------------------------------------

            total_budget = df["budget"].fillna(0).sum()
            total_spent = df["spent"].sum()

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total Budget",
                    f"${total_budget:.2f}"
                )

            with col2:
                st.metric(
                    "Total Spent",
                    f"${total_spent:.2f}"
                )

            # ------------------------------------------
            # BAR CHART
            # ------------------------------------------

            st.write("### 📈 Budget vs Spending")

            chart_df = df.copy()

            chart_df["budget"] = chart_df["budget"].fillna(0)

            melted_df = chart_df.melt(
                id_vars=["category"],
                value_vars=["budget", "spent"],
                var_name="Type",
                value_name="Amount"
            )

            bar_chart = alt.Chart(melted_df).mark_bar().encode(
                x=alt.X(
                    "category:N",
                    axis=alt.Axis(
                        labelAngle=-45,
                        labelFontSize=12
                    )
                ),

                y="Amount:Q",

                color="Type:N",

                xOffset="Type:N",

                tooltip=[
                    "category",
                    "Type",
                    "Amount"
                ]
            ).properties(
                height=400
            )

            st.altair_chart(
                bar_chart,
                use_container_width=True
            )

            # ------------------------------------------
            # PIE CHART
            # ------------------------------------------

            st.write("### 🥧 Spending Distribution")

            pie_chart = alt.Chart(df).mark_arc(
                innerRadius=50
            ).encode(
                theta="spent:Q",

                color="category:N",

                tooltip=[
                    "category",
                    "spent"
                ]
            )

            st.altair_chart(
                pie_chart,
                use_container_width=True
            )

        else:
            st.error("Failed to retrieve budget analysis")