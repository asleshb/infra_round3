import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="Smart Infrastructure Monitor", layout="wide")

# Custom CSS matching the warm yellow/cream mockup UI
st.markdown("""
<style>
/* App background color */
.stApp {
    background-color: #FCF8F2;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #E8CC81;
    border-right: none;
    box-shadow: 4px 0px 15px rgba(0, 0, 0, 0.05);
}

/* Rounded Cards for Metrics, Expanders, and Containers */
div[data-testid="stMetric"], div[data-testid="stExpander"], .stDataFrame {
    background-color: #ffffff !important;
    border-radius: 20px !important;
    padding: 15px !important;
    box-shadow: 0px 8px 24px rgba(0, 0, 0, 0.05) !important;
    border: none !important;
}

/* Dark mode looking card override for visual flair */
div[data-testid="stMetric"] {
    background-color: #1A1612 !important;
    color: #FFFFFF !important;
    box-shadow: 0px 10px 30px rgba(0,0,0,0.15) !important;
}
div[data-testid="stMetric"] label {
    color: #E8CC81 !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

/* Buttons */
div.stButton > button {
    background-color: #FDE293 !important;
    color: #241F14 !important;
    border-radius: 25px !important;
    border: none !important;
    font-weight: 700 !important;
    box-shadow: 0px 6px 15px rgba(247, 206, 101, 0.4) !important;
    transition: all 0.3s ease !important;
    padding: 10px 24px !important;
}
div.stButton > button:hover {
    background-color: #E6A817 !important;
    transform: translateY(-2px) !important;
    color: white !important;
}

/* Headers matching the dark text from mockup */
h1, h2, h3, h4, h5 {
    color: #241F14 !important;
    font-weight: 800 !important;
}

/* Streamlit Tabs */
.stTabs [data-baseweb="tab"] {
    background-color: transparent;
    border-radius: 25px;
    padding: 10px 20px;
}
.stTabs [aria-selected="true"] {
    background-color: #E8CC81 !important;
    color: #241F14 !important;
    border-bottom-color: transparent !important;
    border-radius: 25px !important;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("City Administration")
page = st.sidebar.radio("Navigation", ["Admin Portal", "Overview", "Asset Monitor", "Daily Analysis", "Monthly Analysis", "Future Analysis", "Recommendations"])

if page == "Admin Portal":
    from frontend.views.admin_portal import render
    render()
elif page == "Overview":
    from frontend.views.overview import render
    render()
elif page == "Asset Monitor":
    from frontend.views.asset_monitor import render
    render()
elif page == "Daily Analysis":
    from frontend.views.daily_analysis import render
    render()
elif page == "Monthly Analysis":
    from frontend.views.monthly_analysis import render
    render()
elif page == "Future Analysis":
    from frontend.views.future_analysis import render
    render()
elif page == "Recommendations":
    from frontend.views.recommendations import render
    render()
