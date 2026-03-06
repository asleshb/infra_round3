import streamlit as st
import requests
import pandas as pd
from frontend.components.charts import render_line_chart

def render():
    st.title("Monthly Analysis")
    try:
        data = requests.get("http://127.0.0.1:5000/api/analytics/monthly").json()
        if data:
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            st.subheader("30-Day Utilization Trend")
            render_line_chart(df)
        else:
            st.warning("No data available.")
    except Exception as e:
        st.error("Failed to fetch data.")
