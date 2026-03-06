import plotly.express as px
import streamlit as st

def render_line_chart(df):
    fig = px.line(
        df, 
        x='timestamp', 
        y='utilization', 
        color='asset_name',
        title="Utilization % Over Time",
        labels={"timestamp": "Time", "utilization": "Utilization (%)", "asset_name": "Asset"}
    )
    # Add horizontal line for overload threshold
    fig.add_hline(y=100, line_dash="dash", line_color="red", annotation_text="Overload Limit")
    st.plotly_chart(fig, use_container_width=True)
