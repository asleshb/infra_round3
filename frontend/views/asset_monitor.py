import streamlit as st
import requests
import pandas as pd

def render():
    st.title("Asset Monitor")
    
    try:
        assets = requests.get("http://127.0.0.1:5000/api/assets").json()
        if not assets:
            st.info("No assets found.")
            return
            
        df = pd.DataFrame(assets)
        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error("Failed to fetch assets.")
