import streamlit as st
from PIL import Image
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Urban Heat Dashboard",
    layout="wide"
)
heatmap = Image.open(
    "../outputs/heatmap.png"
)

hotspots = Image.open(
    "../outputs/hotspots.png"
)

priority = Image.open(
    "../outputs/priority.png"
)

st.title(
    "Urban Heat Mitigation System"
)

st.write(
"""
AI/ML-based Urban Heat Analysis
for Vijayawada
"""
)

col1,col2,col3,col4 = st.columns(4)

col1.metric(
    "R² Score",
    "0.326",
    "+165%"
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


st.subheader(
    "Urban Heat Drivers"
)


drivers = {
    "Humidity":29.1,
    "WindSpeed":23.9,
    "AirTemp":16.6,
    "NDBI":13.1,
    "NDWI":9.0,
    "NDVI":8.2
}

st.bar_chart(drivers)


st.subheader(
    "Cooling Scenarios"
)

scenario = {
    "Trees":0.53,
    "Water":2.09,
    "Combined":1.33
}

st.bar_chart(scenario)


st.subheader(
    "Recommended Strategy"
)

st.success(
"""
Primary Intervention:
Water Enhancement

Estimated Cooling:
2.09°C

Secondary Strategy:
Combined Green Infrastructure
"""
)



st.subheader(
    "Urban Heat Map"
)

st.image(
    heatmap,
    width="stretch"
)


st.subheader(
    "Heat Stress Hotspots"
)

st.image(
    hotspots,
    width="stretch"
)


st.subheader(
    "Intervention Priority Zones"
)

st.image(
    priority,
    width="stretch"
)


st.subheader(
    "Study Area Map"
)

m = folium.Map(
    location=[16.52,80.65],
    zoom_start=11
)

folium.Marker(
    [16.52,80.65],
    popup="Vijayawada"
).add_to(m)

st_folium(
    m,
    width=1000,
    height=500
)







