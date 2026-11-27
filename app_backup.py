from typing import Any

import streamlit as st
from PIL import Image
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium

hotspot_points = pd.read_csv(
    "../outputs/hotspot_coordinates.csv"
)
hotspot_points = pd.read_csv(
    "../outputs/hotspot_coordinates.csv"
    )
# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Urban Heat Dashboard",
    layout="wide"
)

# --------------------------------------------------
# LOAD IMAGES
# --------------------------------------------------

heatmap = Image.open("../outputs/heatmap.png")
hotspots = Image.open("../outputs/hotspots.png")
priority = Image.open("../outputs/priority.png")

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Urban Heat AI")

page = st.sidebar.selectbox(
    "Navigation",
    [
        "Overview",
        "Heat Maps",
        "Drivers",
        "Interventions",
        "Recommendations",
        "Architecture"
    ]
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
# 🌍 Urban Heat Mitigation Decision Support System

### AI/ML Powered Urban Heat Assessment for Vijayawada
""")

# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.success("""
### Key Findings

• Hotspot Area: 118.36 km²

• Heat Risk Coverage: 76%

• Best Cooling Strategy: Water Enhancement

• Estimated Cooling: 2.09°C

• AI Model Accuracy (R²): 0.326
""")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "R² Score",
        "0.326"
    )

    col2.metric(
        "MAE",
        "2.39°C"
    )

    col3.metric(
        "Hotspot Area",
        "118.36 km²"
    )

    col4.metric(
        "Best Cooling",
        "2.09°C"
    )

    st.divider()

    # Heat Risk Gauge

    st.subheader("Heat Risk Indicator")

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=76,
            title={'text': "Heat Risk (%)"},
            gauge={
                'axis': {'range': [0, 100]}
            }
        )
    )

    st.plotly_chart(
        gauge,
        width="stretch"
    )

    st.divider()

    # Before After

    st.subheader("Impact of Recommended Intervention")

    c1, c2 = st.columns(2)

    c1.metric(
        "Current Average Temperature",
        "30.15°C"
    )

    c2.metric(
        "After Water Enhancement",
        "28.06°C",
        "-2.09°C"
    )

# --------------------------------------------------
# DRIVERS PAGE
# --------------------------------------------------

elif page == "Drivers":

    st.subheader("Urban Heat Drivers")

    driver_df = pd.DataFrame({
        "Driver": [
            "Humidity",
            "WindSpeed",
            "AirTemp",
            "NDBI",
            "NDWI",
            "NDVI"
        ],
        "Importance": [
            29.1,
            23.9,
            16.6,
            13.1,
            9.0,
            8.2
        ]
    })

    fig = px.pie(
        driver_df,
        names="Driver",
        values="Importance",
        title="Contribution of Urban Heat Drivers"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.info("""
AI Insights

• Humidity is the strongest driver.

• Wind speed strongly affects cooling.

• Built-up regions increase temperatures.

• Vegetation helps reduce heat stress.
""")

# --------------------------------------------------
# INTERVENTIONS PAGE
# --------------------------------------------------

elif page == "Interventions":

    st.subheader("Cooling Scenario Analysis")

    scenario_df = pd.DataFrame({
        "Scenario": [
            "Trees",
            "Water",
            "Combined"
        ],
        "Cooling": [
            0.53,
            2.09,
            1.33
        ]
    })

    fig = px.bar(
        scenario_df,
        x="Scenario",
        y="Cooling",
        title="Cooling Potential (°C)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.divider()

    st.subheader("Interactive Scenario Evaluation")

    option = st.selectbox(
        "Select Intervention",
        [
            "Trees",
            "Water",
            "Combined"
        ]
    )

    if option == "Trees":

        st.success("""
Urban Greening Strategy

Expected Cooling:
0.53°C
""")

    elif option == "Water":

        st.success("""
Water Enhancement Strategy

Expected Cooling:
2.09°C
""")

    elif option == "Combined":

        st.success("""
Combined Intervention

Expected Cooling:
1.33°C
""")

# --------------------------------------------------
# HEAT MAPS PAGE
# --------------------------------------------------

elif page == "Heat Maps":

    st.subheader("Urban Heat Map")

    st.image(
        heatmap,
        width="stretch"
    )

    st.subheader("Heat Stress Hotspots")

    st.image(
        hotspots,
        width="stretch"
    )

    st.subheader("Intervention Priority Zones")

    st.image(
        priority,
        width="stretch"
    )

    st.subheader("Interactive Study Area Map")

    # Create Map

    m = folium.Map(
    location=[16.52, 80.65],
    zoom_start=11,
    tiles=None
    )

    # Satellite Layer

    folium.TileLayer(
    tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
    attr="Google Satellite",
    name="Satellite View",
    overlay=False,
    control=True
    ).add_to(m)

    # OpenStreetMap Layer

    folium.TileLayer(
    "OpenStreetMap",
    name="Street View"
    ).add_to(m)

    # Hotspot Markers

    for _, row in hotspot_points.iterrows():
        temp = row["Temperature"]

        if temp > 45:
            color = "darkred"
        elif temp > 40:
            color = "red"
        elif temp > 37:
            color = "orange"
        else:
            color = "yellow"

        folium.CircleMarker(
        location=[
            row["Latitude"],
            row["Longitude"]
        ],
        radius=4,
        color=color,
        fill=True,
        fill_opacity=0.8,
        popup=f"{temp:.2f} °C"
        ).add_to(m)


    st_folium(
        m,
        width=1000,
        height=500
    )
    
    st.subheader(
    "Temperature Lookup"
    )

    selected_index = st.slider(
        "Select Hotspot Point",
        0,
        len(hotspot_points)-1,
        0
    )

    selected = hotspot_points.iloc[
        selected_index
    ]

    st.write(
        f"Latitude: {selected['Latitude']:.5f}"
    )

    st.write(
        f"Longitude: {selected['Longitude']:.5f}"
    )

    st.metric(
        "Temperature",
        f"{selected['Temperature']:.2f} °C"
    )

    # Layer Control

    folium.LayerControl().add_to(m)

    # Display Map

    st_folium(
    m,
    width=1000,
    height=600
    )

    st.divider()

    st.subheader("Hotspot Statistics")

    col1, col2 = st.columns(2)

    col1.metric(
    "Total Hotspot Points",
    len(hotspot_points)
    )

    col2.metric(
    "Hotspot Area",
    "118.36 km²"
    )

    st.divider()

    st.subheader("Hotspot Coordinate Lookup")

    selected_index = st.slider(
    "Select Hotspot Point",
    0,
    len(hotspot_points)-1,
    0
    )

    selected = hotspot_points.iloc[selected_index]

    st.write(
    f"Latitude: {selected['Latitude']:.5f}"
    )

    st.write(
    f"Longitude: {selected['Longitude']:.5f}"
    )


# --------------------------------------------------
# RECOMMENDATIONS PAGE
# --------------------------------------------------

elif page == "Recommendations":

    st.success("""
### Recommended Intervention Strategy

1. Water Enhancement

Estimated Cooling:
2.09°C

2. Combined Green Infrastructure

Estimated Cooling:
1.33°C

3. Urban Greening

Estimated Cooling:
0.53°C
""")

    st.info("""
Implementation Priority

• Water body restoration

• Urban lakes development

• Green corridors

• Tree plantation near hotspots

• Cool roof implementation
""")

# --------------------------------------------------
# ARCHITECTURE PAGE
# --------------------------------------------------

elif page == "Architecture":

    st.subheader("System Architecture")

    st.code("""
Landsat 8
    │
    ├── NDVI
    ├── NDBI
    └── NDWI
            │
ERA5 Weather Data
    │
    ├── Air Temperature
    ├── Humidity
    └── Wind Speed
            │
            ▼
Feature Engineering
            ▼
XGBoost Model
            ▼
Heat Prediction
            ▼
Hotspot Detection
            ▼
Cooling Scenario Simulation
            ▼
Optimal Intervention Strategy
""")

    st.info("""
Framework Components

• Remote Sensing Data

• Weather Data

• AI/ML Prediction Engine

• Hotspot Detection Module

• Cooling Optimization Module

• Decision Support Dashboard
""")