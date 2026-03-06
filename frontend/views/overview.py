import streamlit as st
import requests
import pandas as pd
import time
from frontend.components.status_cards import render_cards

def render():
    st.title("City Infrastructure Dashboard")
    st.markdown("Real-time insight into the utilization of city assets.")
    
    # Auto-refresh toggle
    auto_refresh = st.sidebar.checkbox("Live Auto-Refresh (every 5s)", value=True)
    
    try:
        daily_data = requests.get("http://127.0.0.1:5000/api/analytics/daily").json()
        if daily_data:
            df = pd.DataFrame(daily_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Get latest status for each asset
            latest = df.sort_values('timestamp').groupby('asset_name').last().reset_index()
            
            # Key Metrics
            total_assets = len(latest)
            congested = len(latest[latest['status'].isin(['Congestion', 'Warning', 'High Pressure'])])
            overloaded = len(latest[latest['status'] == 'Overload'])
            underused = len(latest[latest['status'] == 'Underuse'])
            normal = len(latest[latest['status'] == 'Normal'])
            
            st.subheader("📊 Live System Summary")
            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("Total Monitored", total_assets)
            col2.metric("Normal Track", normal)
            col3.metric("Congested Assets ⚠️", congested)
            col4.metric("Overloaded Assets 🚨", overloaded)
            col5.metric("Underused Assets 💤", underused)
            
            st.divider()
            
            st.subheader("Individual Asset Live Status")
            render_cards(latest)
            
            st.subheader("Recent Alerts")
            # Show all instances where it was overloaded
            alerts = df[df['status'] == 'Overload'].sort_values('timestamp', ascending=False).head(5)
            if not alerts.empty:
                for _, row in alerts.iterrows():
                    st.error(f"🚨 {row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')} - {row['asset_name']} is OVERLOADED ({row['utilization']:.1f}%)")
            else:
                st.success("No recent system overloads detected.")
                
        else:
            st.warning("No data available.")
    except Exception as e:
        st.error(f"Cannot connect to backend API. Ensure Flask is running. {e}")

    if auto_refresh:
        time.sleep(5)
        st.rerun()
