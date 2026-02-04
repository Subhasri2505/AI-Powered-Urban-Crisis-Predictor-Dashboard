import streamlit as st
import pandas as pd
import joblib
import time
import plotly.express as px
import folium
from streamlit_folium import st_folium
from streamlit_js_eval import get_geolocation
from utils.weather_api import get_weather_data, get_ip_location
from utils.data_simulator import get_simulated_signals, get_preventive_actions

# --- Page Configuration ---
st.set_page_config(
    page_title="GIS AI Urban Crisis Predictor",
    page_icon="🌍",
    layout="wide"
)

# --- Custom Styling ---
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .risk-box {
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        color: white;
        text-align: center;
        font-weight: bold;
    }
    .risk-HIGH { background-color: #d9534f; }
    .risk-MEDIUM { background-color: #f0ad4e; }
    .risk-LOW { background-color: #5cb85c; }
</style>
""", unsafe_allow_html=True)

# --- Load Models ---
@st.cache_resource
def load_models():
    return joblib.load('model/multi_crisis_models.pkl')

try:
    models = load_models()
except Exception:
    st.error("Models not found. Training simulation models...")
    st.stop()

# --- Initial Header (Generic) ---
title_placeholder = st.empty()
desc_placeholder = st.empty()

title_placeholder.title("🌍 GIS AI-Powered Urban Crisis Predictor – Tamil Nadu")
desc_placeholder.markdown("""
**Technical Innovation:** This system detects your **LIVE location**, fetches environmental data based on local coordinates, 
and uses multi-output AI models to predict specific urban risks in real-time.
""")

# --- Geolocation Logic ---
st.sidebar.header("📍 Location Control")

# 1. Preset Cities Fallback
tn_cities = {
    "Chennai": [13.0827, 80.2707],
    "Coimbatore": [11.0168, 76.9558],
    "Madurai": [9.9252, 78.1198],
    "Trichy": [10.7905, 78.7047],
    "Salem": [11.6643, 78.1460]
}

location_mode = st.sidebar.radio("Select Location Mode:", ["Auto-Detect", "Manual City Select"])

if "detected_lat" not in st.session_state:
    st.session_state.detected_lat, st.session_state.detected_lon = None, None
    st.session_state.detected_city = "Unknown"
    st.session_state.method = "Awaiting Detection"

if location_mode == "Auto-Detect":
    st.sidebar.markdown("---")
    st.sidebar.subheader("📡 Live Scanning")
    
    loc = get_geolocation()
    
    if loc and isinstance(loc, dict) and 'coords' in loc:
        st.session_state.detected_lat = loc['coords']['latitude']
        st.session_state.detected_lon = loc['coords']['longitude']
        st.session_state.method = "🌍 Browser Precision GPS"
        # Temporarily set while we fetch the real name
        if st.session_state.detected_city in ["Unknown", "Detected Location"]:
            st.session_state.detected_city = "Mapping Locality..."
    else:
        st.warning("🏙️ **Location Access Needed.** Please click 'Allow' in the browser prompt.")
        
        if st.sidebar.button("🛰️ Detect via IP (Network)"):
            with st.spinner("Scanning network for local node..."):
                lat_ip, lon_ip, city_ip = get_ip_location()
                st.session_state.detected_lat, st.session_state.detected_lon = lat_ip, lon_ip
                st.session_state.detected_city = city_ip
                st.session_state.method = "Network-based Detection"
else:
    selected_name = st.sidebar.selectbox("Choose Tamil Nadu City:", ["-- Select City --"] + list(tn_cities.keys()))
    if selected_name != "-- Select City --":
        st.session_state.detected_lat = tn_cities[selected_name][0]
        st.session_state.detected_lon = tn_cities[selected_name][1]
        st.session_state.detected_city = selected_name
        st.session_state.method = "Manual Overwrite"

lat, lon = st.session_state.detected_lat, st.session_state.detected_lon

# --- Mandatory Location Check ---
if lat is None or lon is None:
    st.info("👋 **Welcome! Starting GIS Urban Monitor...**")
    st.markdown("Please grant location access or select a city in the sidebar to begin.")
    st.stop()

# SERIOUS ACTION: Locality Override System
locality_override = st.sidebar.text_input("💎 Direct Locality Override (Optional):", 
                                         placeholder="e.g. Vellakulam")

# --- Data Fetching & Real-Time Naming ---
with st.spinner("Syncing with Urban Satellites..."):
    weather = get_weather_data(lat=lat, lon=lon)
    signals = get_simulated_signals()

# CRITICAL: Hyper-Precision Naming Logic
detected_name_from_api = weather.get('city', "Unknown Location")
full_satellite_addr = weather.get('full_address', "")

# Precedence: 1. Manual Override > 2. Manual City Select > 3. API Detected Name
if locality_override:
    st.session_state.detected_city = locality_override
elif location_mode == "Manual City Select":
    # If the user explicitly picked a city, don't let the API overwrite it with "Ward 51"
    pass 
elif detected_name_from_api and detected_name_from_api != "Unknown":
    st.session_state.detected_city = detected_name_from_api

# Update Title and Description with finalized name
title_placeholder.title(f"🌍 Crisis Predictor: {st.session_state.detected_city}")
desc_placeholder.markdown(f"**Live GIS Monitoring Active for {st.session_state.detected_city}.** Sensing environmental signals and projecting urban risks.")

st.sidebar.markdown("---")
st.sidebar.info(f"**Source:** {st.session_state.method}")
st.sidebar.success(f"📍 {st.session_state.detected_city}")
if "full_address" in weather:
    st.sidebar.caption(f"🗺️ **Detected Address:** {weather['full_address'][:50]}...")
st.sidebar.caption(f"**Lat:** {lat} | **Lon:** {lon}")
refresh_rate = st.sidebar.slider("Scanner Frequency (s):", 5, 30, 10)

# Prepare feature vector
feature_data = {
    'temp': weather['temp'],
    'humidity': weather['humidity'],
    'rainfall': weather['rainfall'],
    'complaint_intensity': signals['complaint_intensity'],
    'traffic_index': signals['traffic_index'],
    'electricity_load': signals['electricity_load'],
    'news_intensity': signals['news_intensity'],
    'groundwater_level': signals['groundwater_level'],
    'hospital_occupancy': signals['hospital_occupancy'],
    'air_quality_index': signals['air_quality_index']
}
features = pd.DataFrame([feature_data])

# Predictions
risk_classes = {0: "LOW RISK", 1: "MEDIUM RISK", 2: "HIGH RISK"}
risk_results = {}
for name, model in models.items():
    pred = model.predict(features)[0]
    readable_name = name.replace("_", " ").title()
    risk_results[readable_name] = risk_classes[pred]

# --- Main Dashboard Layout ---
col_map, col_metrics = st.columns([2, 1])

with col_metrics:
    st.subheader("📡 Real-Time Sensor Grid")
    m1, m2 = st.columns(2)
    m1.metric("Local Temp", f"{weather['temp']}°C")
    m2.metric("Humidity", f"{weather['humidity']}%")
    m1.metric("Traffic", f"{signals['traffic_index']}/10")
    m2.metric("Power Load", f"{signals['electricity_load']}%")
    
    st.write("---")
    st.subheader("⚖️ AI Risk Assessment")
    for risk_name, risk_level in risk_results.items():
        st.markdown(f"""
            <div class="risk-box risk-{risk_level.split()[0]}">
                {risk_name}: {risk_level}
            </div>
        """, unsafe_allow_html=True)

with col_map:
    st.subheader(f"🗺️ GIS Live Node: {st.session_state.detected_city}")
    
    # Map Heat Logic
    map_center = [lat, lon]
    m = folium.Map(location=map_center, zoom_start=12)
    
    # Calculate global risk score for marker color
    high_risks = list(risk_results.values()).count("HIGH RISK")
    marker_color = 'red' if high_risks > 1 else ('orange' if high_risks == 1 else 'green')
    
    folium.Marker(
        map_center,
        popup=f"Status: {high_risks} Critical Alarms",
        tooltip=f"Analyzing: {st.session_state.detected_city}",
        icon=folium.Icon(color=marker_color, icon='info-sign')
    ).add_to(m)
    
    # Circular 'heat' area
    folium.Circle(
        radius=2000,
        location=map_center,
        color=marker_color,
        fill=True,
        fill_opacity=0.3
    ).add_to(m)
    
    st_folium(m, width=800, height=500)

# --- Preventive Actions & Trends ---
st.write("---")
trend_col, action_col = st.columns([1, 1])

with trend_col:
    st.subheader("📈 Environmental Load Trends")
    chart_df = pd.DataFrame({
        'Category': ['AQI', 'Hospital Load', 'Water Scarcity'],
        'Value': [signals['air_quality_index'], signals['hospital_occupancy'], signals['groundwater_level'] * 2]
    })
    fig = px.line_polar(chart_df, r='Value', theta='Category', line_close=True, template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

with action_col:
    st.subheader("🛠️ AI Preventive Protocols")
    actions = get_preventive_actions(risk_results)
    for action in actions:
        if "🚨" in action or "💧" in action or "⚡" in action:
            st.error(action)
        else:
            st.info(action)

# --- Auto-Refresh ---
time.sleep(refresh_rate)
st.rerun()
