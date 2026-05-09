import streamlit as st
from add_update_ui import add_update_tab
from analytics_by_months import analytics_by_months_tab
from analytics_by_category import analytics_by_category_tab
from budget_tracking import budget_tracking_tab




st.title("Expense Tracking System")

tab1, tab2, tab3, tab4 = st.tabs(["Add/Update", "Analytics by Months", "Analytics by Category", "Budget Tracking"])


with tab1:
    add_update_tab()

with tab2:
    analytics_by_months_tab()    

with tab3:
    analytics_by_category_tab()

with tab4:
    budget_tracking_tab()   