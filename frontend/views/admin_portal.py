import streamlit as st
import requests
import pandas as pd
import time
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from backend.services.recommendation_service import generate_recommendations

# Static coordinates for the assets to render on the map
ASSET_COORDINATES = {
    "Road A": {"lat": 40.7128, "lon": -74.0060},       # NYC Area
    "Bridge B": {"lat": 40.7061, "lon": -73.9969},     # Brooklyn Bridge
    "Pipeline C": {"lat": 40.7589, "lon": -73.9851},   # Midtown Pipeline
    "EV Station D": {"lat": 40.7306, "lon": -73.9866}  # East Village
}

def render():
    st.title("Admin Portal: City Infrastructure Decision-Support")
    st.markdown("Centralized dashboard for monitoring incidents, prioritizing issues, and coordinating resources.")
    
    auto_refresh = st.sidebar.checkbox("Admin Live Sync (5s)", value=True, key="admin_refresh")
    refresh_rate = "5s" if auto_refresh else None
    
    if 'resource_allocations' not in st.session_state:
        st.session_state.resource_allocations = []
        
    # Admin TABS layout defined OUTSIDE of fragments so they don't jump around
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📡 Live Map & Status", 
        "🚨 Incident Management", 
        "👥 Resource Allocation", 
        "🔮 Future Risk & AI", 
        "⚙️ Asset Control"
    ])
    
    # ---------------- TAB 1: Live Map Fragment ----------------
    @st.fragment(run_every=refresh_rate)
    def render_tab1():
        try:
            daily_res = requests.get("http://127.0.0.1:5000/api/analytics/daily")
            if not daily_res.ok: return
            df_daily = pd.DataFrame(daily_res.json())
            if df_daily.empty: return
            
            df_daily['timestamp'] = pd.to_datetime(df_daily['timestamp'])
            latest = df_daily.sort_values('timestamp').groupby('asset_name').last().reset_index()
            
            incidents = []
            priority_map = {"Critical": 1, "High Priority": 2, "Medium Priority": 3, "Low Priority": 4}
            for _, row in latest.iterrows():
                rec = generate_recommendations(row['status'], row['asset_type'])
                coord = ASSET_COORDINATES.get(row['asset_name'], {"lat": 40.7, "lon": -74.0})
                incidents.append({
                    "Asset": row['asset_name'], "Status": row['status'],
                    "Utilization": round(row['utilization'], 1), "Priority": rec['priority'],
                    "lat": coord["lat"], "lon": coord["lon"]
                })
            df_incidents = pd.DataFrame(incidents)
            
            st.subheader("Live Infrastructure Monitoring")
            cols = st.columns(4)
            for i, row in latest.iterrows():
                with cols[i % 4]:
                    st.metric(label=row['asset_name'], value=f"{row['utilization']:.1f}%", delta=row['status'], delta_color="inverse" if row['status'] in ['Overload', 'Congestion'] else "normal")
            
            st.markdown("---")
            st.subheader("Infrastructure Map Visualization")
            
            def get_color(status):
                if status == "Overload": return "red"
                elif status in ["Congestion", "Warning", "High Pressure"]: return "orange"
                elif status == "Normal": return "green"
                else: return "blue"
            
            df_incidents['color'] = df_incidents['Status'].apply(get_color)
            df_incidents['size'] = 15
            
            fig_map = px.scatter_mapbox(
                df_incidents, lat="lat", lon="lon", hover_name="Asset", hover_data=["Status", "Utilization", "Priority"],
                color="color", size="size", zoom=12, height=400, color_discrete_map="identity"
            )
            fig_map.update_layout(mapbox_style="carto-positron")
            st.plotly_chart(fig_map, use_container_width=True)
        except:
            pass

    # ---------------- TAB 2: Incident Management Fragment ----------------
    @st.fragment(run_every=refresh_rate)
    def render_tab2():
        try:
            daily_res = requests.get("http://127.0.0.1:5000/api/analytics/daily")
            if not daily_res.ok: return
            df_daily = pd.DataFrame(daily_res.json())
            if df_daily.empty: return
            
            df_daily['timestamp'] = pd.to_datetime(df_daily['timestamp'])
            latest = df_daily.sort_values('timestamp').groupby('asset_name').last().reset_index()
            
            incidents = []
            priority_map = {"Critical": 1, "High Priority": 2, "Medium Priority": 3, "Low Priority": 4}
            for _, row in latest.iterrows():
                rec = generate_recommendations(row['status'], row['asset_type'])
                incidents.append({
                    "Asset": row['asset_name'], "Status": row['status'],
                    "Utilization": round(row['utilization'], 1), "Priority": rec['priority'],
                    "Priority_Val": priority_map.get(rec['priority'], 5),
                    "Actions": rec['actions'], "Resources": rec['resources']
                })
            incidents.sort(key=lambda x: x['Priority_Val'])
            df_incidents = pd.DataFrame(incidents)
            
            st.subheader("Incident Monitoring Panel")
            st.markdown("Assess all incidents, grouped and ranked automatically by priority severity.")
            
            df_disp = df_incidents[["Priority", "Asset", "Status", "Utilization"]].copy()
            df_disp["Utilization"] = df_disp["Utilization"].astype(str) + "%"
            
            def color_priority(val):
                if val == 'Critical': return 'color: red; font-weight: bold'
                elif val == 'High Priority': return 'color: orange; font-weight: bold'
                elif val == 'Medium Priority': return 'color: green'
                else: return 'color: blue'
                
            st.dataframe(df_disp.style.map(color_priority, subset=['Priority']), use_container_width=True, hide_index=True)
            
            st.subheader("Automated Recommendation Engine")
            for _, r in df_incidents.iterrows():
                if r['Priority'] in ["Critical", "High Priority"]:
                    with st.expander(f"⚠️ {r['Priority']}: {r['Asset']} ({r['Status']})", expanded=True):
                        st.markdown("**Suggested Actions:**")
                        for a in r['Actions']: st.markdown(f"- {a}")
                        st.markdown("**Suggested Deployments:**")
                        for res in r['Resources']: st.markdown(f"- {res}")
        except:
            pass

    # ---------------- TAB 3: Resource Allocation (STATIC - NO FRAGMENT REFRESH) ----------------
    def render_tab3():
        st.subheader("Resource Allocation & Manual Override")
        st.markdown("Administrators can manually deploy physical resources, sidestepping or augmenting the AI recommendations.")
        
        # We fetch assets once purely to populate the dropdown
        assets = []
        try:
            res = requests.get("http://127.0.0.1:5000/api/assets")
            if res.ok: assets = [a['name'] for a in res.json()]
        except:
            assets = ["Road A", "Bridge B", "Pipeline C", "EV Station D"]
            
        with st.form("deploy_form"):
            col1, col2 = st.columns(2)
            with col1: target_asset = st.selectbox("Target Incident/Asset", assets)
            with col2: resource_type = st.selectbox("Resource Type", ["Traffic Police", "Structural Inspection Team", "Emergency Maintenance", "Mobile EV Chargers", "Ambulance", "Fire Department"])
            
            override_notes = st.text_input("Override Notes / Custom Directive (Optional)")
            submitted = st.form_submit_button("Deploy Resource")
            
            if submitted:
                st.session_state.resource_allocations.append({
                    "id": len(st.session_state.resource_allocations) + 1,
                    "time": time.strftime("%H:%M:%S"),
                    "incident": target_asset,
                    "resource": resource_type,
                    "status": "In Progress",
                    "notes": override_notes
                })
                st.success(f"Resource '{resource_type}' deployed to {target_asset}")
                
        if st.session_state.resource_allocations:
            st.markdown("### Active Deployments")
            st.dataframe(pd.DataFrame(st.session_state.resource_allocations), use_container_width=True, hide_index=True)

    # ---------------- TAB 4: Future Risk Fragment ----------------
    @st.fragment(run_every=refresh_rate)
    def render_tab4():
        try:
            future_res = requests.get("http://127.0.0.1:5000/api/analytics/future")
            if not future_res.ok: return
            future_data = future_res.json()
            
            st.subheader("Future Risk Prediction & Alerts")
            alerts_generated = False
            for asset_id_str, asset_data in future_data.items():
                if asset_data['status'] == 'ready':
                    fut_df = pd.DataFrame(asset_data['future'])
                    overloads = fut_df[fut_df['predicted'] >= 100]
                    warnings = fut_df[(fut_df['predicted'] >= 70) & (fut_df['predicted'] < 100)]
                    
                    if not overloads.empty:
                        alerts_generated = True
                        first = overloads.iloc[0]
                        st.error(f"🚨 **PREDICTIVE ALERT:** {asset_data['asset_name']} will likely hit OVERLOAD condition at {first['hour']} ({first['predicted']}%)")
                    elif not warnings.empty:
                        alerts_generated = True
                        first = warnings.iloc[0]
                        st.warning(f"⚠️ **PREDICTIVE ALERT:** {asset_data['asset_name']} will likely experience CONGESTION at {first['hour']} ({first['predicted']}%)")
                        
            if not alerts_generated:
                st.success("No critical preventive alerts triggered. Future span looks stable.")
            st.markdown("For deeper metric analysis, please refer to the dedicated **Future Analysis** or **Daily Analysis** tabs.")
        except:
            pass

    # ---------------- TAB 5: Asset Control (STATIC - NO FRAGMENT REFRESH) ----------------
    def render_tab5():
        st.subheader("Asset Management & Configuration")
        st.markdown("Modify, add, or override asset parameters and thresholds dynamically.")
        try:
            assets_res = requests.get("http://127.0.0.1:5000/api/assets")
            if assets_res.ok:
                df_assets = pd.DataFrame(assets_res.json())
                st.dataframe(df_assets, use_container_width=True, hide_index=True)
        except:
            pass
            
        with st.expander("➕ Register New Asset (Hackathon Prototype)"):
            with st.form("add_asset"):
                a_name = st.text_input("Asset Name")
                a_type = st.selectbox("Asset Type", ["road", "bridge", "pipeline", "ev_station"])
                a_cap = st.number_input("Base Capacity", min_value=1)
                if st.form_submit_button("Submit Provisioning Request"):
                    st.success(f"Provisioning request sent for {a_name}.")
                    
    # Render everything into the tabs
    with tab1: render_tab1()
    with tab2: render_tab2()
    with tab3: render_tab3()
    with tab4: render_tab4()
    with tab5: render_tab5()
