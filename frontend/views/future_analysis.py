import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

def render():
    st.title("Future Analysis & Predictive Insights")
    st.markdown("Predict future utilization using a sliding window simple time-series prediction.")
    
    auto_refresh = st.sidebar.checkbox("Live Auto-Refresh (every 5s)", value=True, key="fa_refresh")
    
    try:
        data = requests.get("http://127.0.0.1:5000/api/analytics/future").json()
        
        for asset_id_str, asset_data in data.items():
            st.subheader(f"🔮 {asset_data['asset_name']} ({asset_data['asset_type'].upper()})")
            
            if asset_data['status'] == 'waiting':
                st.info(asset_data['message'])
                continue
                
            hist_df = pd.DataFrame(asset_data['historical'])
            fut_df = pd.DataFrame(asset_data['future'])
            
            hist_df['timestamp'] = pd.to_datetime(hist_df['timestamp'])
            fut_df['timestamp'] = pd.to_datetime(fut_df['timestamp'])
            
            # Plot
            fig = go.Figure()
            
            # Add historical line
            fig.add_trace(go.Scatter(
                x=hist_df['timestamp'], y=hist_df['utilization'],
                mode='lines+markers', name='Recent History', line=dict(color='black', width=3)
            ))
            
            # Add predicted line
            fig.add_trace(go.Scatter(
                x=fut_df['timestamp'], y=fut_df['predicted'],
                mode='lines+markers', name='Predicted Future', line=dict(color='purple', dash='dot', width=4)
            ))
            
            # Color Zones Setup (Background Shading)
            max_y = max(120, fut_df['predicted'].max() + 10, hist_df['utilization'].max() + 10)
            
            fig.add_hrect(y0=0, y1=30, fillcolor="blue", opacity=0.1, line_width=0, annotation_text="Underuse (<30%)")
            fig.add_hrect(y0=30, y1=70, fillcolor="green", opacity=0.1, line_width=0, annotation_text="Normal (30-70%)")
            fig.add_hrect(y0=70, y1=100, fillcolor="orange", opacity=0.1, line_width=0, annotation_text="Congestion (70-100%)")
            fig.add_hrect(y0=100, y1=max_y, fillcolor="red", opacity=0.1, line_width=0, annotation_text="Overload (>100%)")
            
            fig.add_hline(y=100, line_dash="solid", line_color="red")
            
            fig.update_layout(
                title=f"{asset_data['asset_name']} - Utilization Forecast (Next 6 Hours)",
                xaxis_title="Time", 
                yaxis_title="Utilization %", 
                yaxis_range=[0, max_y],
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Alerts & Tables
            col1, col2 = st.columns([1, 1])
            with col1:
                st.markdown("**Hourly Prediction Table**")
                table_df = fut_df[['hour', 'predicted']].copy()
                table_df.columns = ["Time", "Predicted Utilization (%)"]
                
                # Style the table
                def map_color(val):
                    if val >= 100:
                        return 'color: red; font-weight: bold'
                    elif val >= 70:
                        return 'color: orange; font-weight: bold'
                    elif val >= 30:
                        return 'color: green; font-weight: bold'
                    else:
                        return 'color: blue; font-weight: bold'
                        
                st.dataframe(table_df.style.map(map_color, subset=['Predicted Utilization (%)']), use_container_width=True)
                
            with col2:
                st.markdown("**Predictive Alerts**")
                
                overloads = table_df[table_df['Predicted Utilization (%)'] >= 100]
                warning = table_df[(table_df['Predicted Utilization (%)'] >= 70) & (table_df['Predicted Utilization (%)'] < 100)]
                
                if not overloads.empty:
                    for _, row in overloads.iterrows():
                        st.error(f"⚠ **{asset_data['asset_name']} will likely be OVERLOADED at {row['Time']}** ({row['Predicted Utilization (%)']}%)")
                elif not warning.empty:
                    for _, row in warning.iterrows():
                        st.warning(f"⚠ {asset_data['asset_name']} will likely experience CONGESTION at {row['Time']} ({row['Predicted Utilization (%)']}%)")
                else:
                    st.success("✅ No predicted overloads or congestion in the next 6 hours. System is stable.")
            
            # Darker, thicker partition between assets
            st.markdown("<hr style='border: 4px solid #333; margin-top: 50px; margin-bottom: 50px; border-radius: 5px;'/>", unsafe_allow_html=True)
            
    except Exception as e:
        st.error(f"Failed to fetch future analysis: {e}")
        
    if auto_refresh:
        time.sleep(5)
        st.rerun()
