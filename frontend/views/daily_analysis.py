import streamlit as st
import requests
import pandas as pd
import time
from frontend.components.charts import render_line_chart

def render():
    st.title("Daily Analysis")
    
    auto_refresh = st.sidebar.checkbox("Live Auto-Refresh (every 5s)", value=True)
    
    try:
        data = requests.get("http://127.0.0.1:5000/api/analytics/daily").json()
        if data:
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            st.subheader("🔴 Live 24-Hour Utilization Trend")
            render_line_chart(df)
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("No data available.")
    except Exception as e:
        st.error("Failed to fetch data.")
        
    if auto_refresh:
        time.sleep(5)
        st.rerun()
