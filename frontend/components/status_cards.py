import streamlit as st

def render_cards(latest_df):
    cols = st.columns(len(latest_df))
    for i, col in enumerate(cols):
        row = latest_df.iloc[i]
        with col:
            st.metric(
                label=row['asset_name'],
                value=f"{row['utilization']:.1f}%",
                delta=row['status'],
                delta_color="inverse" if row['status'] in ['Overload', 'High Pressure', 'Congestion', 'Warning'] else "normal"
            )
