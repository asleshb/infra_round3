import streamlit as st
import requests
import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.services.recommendation_service import generate_recommendations

def render():
    st.title("Incident Response & Recommendations")
    st.markdown("Actionable insights and resource allocation strategies to assist city administrators. *The system does not automate decisions.*")
    
    auto_refresh = st.sidebar.checkbox("Live Auto-Refresh (every 5s)", value=True, key="rec_refresh")
    
    try:
        daily_data = requests.get("http://127.0.0.1:5000/api/analytics/daily").json()
        if daily_data:
            df = pd.DataFrame(daily_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            latest = df.sort_values('timestamp').groupby('asset_name').last().reset_index()
            
            # Enrich data with recommendations and priority
            records = []
            priority_map = {"Critical": 1, "High Priority": 2, "Medium Priority": 3, "Low Priority": 4}
            
            for _, row in latest.iterrows():
                rec = generate_recommendations(row['status'], row['asset_type'])
                records.append({
                    "asset_name": row['asset_name'],
                    "status": row['status'],
                    "utilization": row['utilization'],
                    "priority": rec['priority'],
                    "priority_val": priority_map.get(rec['priority'], 5),
                    "actions": rec['actions'],
                    "resources": rec['resources']
                })
                
            # Sort by highest priority
            records.sort(key=lambda x: x['priority_val'])
            
            # Count badges
            critical_count = sum(1 for r in records if r['priority'] == 'Critical')
            high_count = sum(1 for r in records if r['priority'] == 'High Priority')
            
            if critical_count > 0:
                st.error(f"🚨 {critical_count} Critical Incidents Require Immediate Attention")
            elif high_count > 0:
                st.warning(f"⚠️ {high_count} High Priority Incidents Detected")
            else:
                st.success("✅ Main infrastructure operating within acceptable parameters.")
                
            st.divider()

            for r in records:
                prio = r['priority']
                color = "red" if prio == "Critical" else "orange" if prio == "High Priority" else "green" if prio == "Medium Priority" else "blue"
                icon = "🚨" if prio == "Critical" else "⚠️" if prio == "High Priority" else "✅" if prio == "Medium Priority" else "💤"
                
                with st.container():
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.markdown(f"### {r['asset_name']}")
                        st.markdown(f"**Status:** {r['status']} ({r['utilization']:.1f}%)")
                        st.markdown(f"**Priority:** <span style='color:{color}; font-weight:bold'>{icon} {prio}</span>", unsafe_allow_html=True)
                        
                    with col2:
                        st.markdown("**Suggested Response Actions:**")
                        for act in r['actions']:
                            st.markdown(f"- {act}")
                            
                        st.markdown("**Resource Allocation Recommendations:**")
                        for res in r['resources']:
                            st.markdown(f"- {res}")
                            
                    st.markdown("<hr style='border: 1px dashed #ccc; margin-top: 15px; margin-bottom: 25px;'/>", unsafe_allow_html=True)

        else:
            st.warning("No data available to generate recommendations.")
    except Exception as e:
        st.error(f"Failed to connect to backend API: {e}")
        
    if auto_refresh:
        import time
        time.sleep(5)
        st.rerun()
