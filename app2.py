import streamlit as st
from streamlit_float import *
import re
from difflib import get_close_matches
from PIL import Image
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium

# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="Urban Heat Dashboard",
    layout="wide"
)

float_init()

# ==================================================
# PROFESSIONAL THEME
# ==================================================

st.markdown("""
<style>

.main {
    background-color: #F5F7FA;
}

section[data-testid="stSidebar"]{
    background-color:#FFFFFF;
    border-right:1px solid #E5E7EB;
    width:320px !important;
}

.block-container{
    padding-top:1rem;
    padding-bottom:1rem;
}

.dashboard-title{
    font-size:38px;
    font-weight:700;
    color:#111827;
}

.dashboard-subtitle{
    font-size:18px;
    color:#6B7280;
}

.metric-card{
    background:white;
    padding:20px;
    border-radius:20px;
    box-shadow:0 4px 20px rgba(0,0,0,0.08);
    text-align:center;
}

.section-card{
    background:white;
    padding:20px;
    border-radius:20px;
    box-shadow:0 4px 20px rgba(0,0,0,0.08);
    margin-bottom:20px;
}

.ai-card{
    background:#16A34A;
    color:white;
    padding:15px;
    border-radius:15px;
}

</style>
""",
unsafe_allow_html=True)

# ==================================================
# SIMPLE PROJECT CHATBOT
# ==================================================

def project_chatbot(question):

    q = question.lower().strip()

    # ==========================
    # CURRENT PAGE
    # ==========================

    if "this page" in q or \
        "current page" in q or \
        "explain this page" in q:

        return f"""
    📄 Current Page

    You are viewing:

    {current_page}

Ask me anything related
to this page.
"""

    # ==========================
    # HOTSPOTS
    # ==========================

    hotspot_words = [
        "hotspot",
        "hotspots",
        "hot area",
        "heat stress",
        "heat island"
    ]

    if any(word in q for word in hotspot_words):

        return f"""
🔥 Hotspot Area

118.36 km²

These are the regions experiencing
the highest urban heat stress.
"""

    # ==========================
    # FUTURE
    # ==========================

    future_words = [
        "future",
        "2030",
        "2035",
        "forecast",
        "prediction"
    ]

    if any(word in q for word in future_words):

        future_2030 = future_heat.iloc[1]["Temperature"]
        future_2035 = future_heat.iloc[2]["Temperature"]

        return f"""
📈 Future Heat Forecast

2030 : {future_2030:.2f} °C

2035 : {future_2035:.2f} °C

Urban temperatures are projected
to increase without mitigation.
"""

    # ==========================
    # DRIVER ANALYSIS
    # ==========================

    driver_words = [
        "driver",
        "cause",
        "important factor",
        "heat factor",
        "why hot"
    ]

    if any(word in q for word in driver_words):

        top = shap_importance.iloc[0]

        return f"""
🌡 Main Heat Driver

{top['Feature']}

Importance Score:

{top['Importance']:.3f}

This factor contributes the most
to temperature variation.
"""

    # ==========================
    # INTERVENTION
    # ==========================

    intervention_words = [
        "intervention",
        "cooling",
        "best solution",
        "best strategy",
        "recommendation"
    ]

    if any(word in q for word in intervention_words):

        return """
✅ Best Intervention

Water Enhancement

Estimated Cooling:

2.09°C

Secondary Option:

Combined Green Infrastructure
"""

    # ==========================
    # RISK
    # ==========================

    risk_words = [
        "risk",
        "vulnerability",
        "danger",
        "unsafe",
        "heat risk"
    ]

    if any(word in q for word in risk_words):

        highest = (
            uhvi_summary
            .sort_values(
                by="Count",
                ascending=False
            )
            .iloc[0]
        )

        return f"""
⚠ Vulnerability Analysis

Dominant Risk Category:

{highest['Risk']}

Affected Pixels:

{highest['Count']}
"""
    # ==========================
    # NDVI
    # ==========================

    if "ndvi" in q:

        return """
🌳 NDVI

Normalized Difference Vegetation Index

Higher NDVI = More Vegetation

Vegetation reduces urban heat.
"""

    # ==========================
    # NDBI
    # ==========================

    if "ndbi" in q:

        return """
🏢 NDBI

Normalized Difference Built-up Index

Higher NDBI indicates dense
urban construction.

Usually increases heat.
"""

    # ==========================
    # NDWI
    # ==========================

    if "ndwi" in q:

        return """
💧 NDWI

Normalized Difference Water Index

Higher NDWI indicates water
availability.

Water provides cooling.
"""

    # ==========================
    # SHAP
    # ==========================

    if "shap" in q:

        return """
🤖 Explainable AI

SHAP explains how each feature
affects AI predictions.

It improves transparency.
"""

    # ==========================
    # MODEL
    # ==========================

    if "model" in q:

        return """
🤖 AIML Model

Model:

XGBoost Regressor

Performance:

R² = 0.326

MAE = 2.39°C
"""

    # ==========================
    # GREETING
    # ==========================

    if q in ["hi","hello","hey"]:

        return """
👋 Hello

I am your Urban Heat AI Assistant.

Ask me about:

• Heat Maps
• Hotspots
• Vulnerability
• Future Prediction
• SHAP
• Interventions
• Cooling Scenarios
"""

    # ==========================
    # DEFAULT
    # ==========================

    return """
I couldn't understand that.

Try asking:

• What is NDVI?
• What is the hotspot area?
• Which intervention is best?
• What happens in 2035?
• What is the main heat driver?
• Explain SHAP
"""

# ==================================================
# LOAD DATA
# ==================================================

heatmap = Image.open("../outputs/heatmap.png")
hotspots = Image.open("../outputs/hotspots.png")
priority = Image.open("../outputs/priority.png")
shap_image = Image.open("../outputs/shap_summary.png")


hotspot_points = pd.read_csv(
    "../outputs/hotspot_coordinates.csv"
)

intervention_zones = pd.read_csv(
    "../outputs/intervention_zones.csv"
)

future_heat = pd.read_csv(
    "../outputs/future_heat_prediction.csv"
)

shap_importance = pd.read_csv(
    "../outputs/shap_importance.csv"
)

uhvi_summary = pd.read_csv(
    "../outputs/uhvi_summary.csv"
)

# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.markdown("""
# 🌍 Urban Heat AI

### Decision Support System
""")


page = st.sidebar.selectbox(
    "Navigation",
    [
        "Overview",
        "Drivers",
        "Interventions",
        "Heat Maps",
        "Future Prediction",
        "Recommendations",
        "Explainable AI",
        "Vulnerability Index",
        "Architecture"
    ]
)


# ==================================
# CHATBOT STATE
# ==================================

current_page = page

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_open" not in st.session_state:
    st.session_state.chat_open = False

if st.button("🤖", key="ai_chat_btn"):
    st.session_state.chat_open = True
    st.rerun()

# ==================================
# FLOATING BUTTON CSS
# ==================================

st.markdown("""
<style>

/* Floating AI Button */

div.stButton > button:first-child {
    position: fixed;
    bottom: 25px;
    right: 25px;
    width: 85px;
    height: 85px;
    border-radius: 50%;
    background-color: #1565C0;
    color: white;
    font-size: 28px;
    font-weight: bold;
    border: none;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.35);
    z-index: 999999;
}

div.stButton > button:first-child:hover {
    background-color: #0D47A2;
    transform: scale(1.08);
    transition: 0.3s;
}

</style>
""", unsafe_allow_html=True)


# ==================================
# CHAT POPUP
# ==================================

@st.dialog("🌎 Urban Heat AI Assistant", width="medium")

def chatbot_popup():

    st.caption(f"Current Page: {current_page}")

    st.markdown("""
<style>
.ai-card {
    background: linear-gradient(135deg, #1E3A8A, #2563EB);
    border-radius: 18px;
    padding: 20px;
    color: white;
    box-shadow: 0 8px 25px rgba(0,0,0,0.25);
    border-left: 5px solid #FBBF24;
}

.ai-subtitle {
    font-size: 14px;
    opacity: 0.95;
    margin-bottom: 15px;
    line-height: 1.6;
}

.ai-feature {
    padding: 6px 0;
    font-size: 15px;
}
</style>

<div class="ai-card">

<div class="ai-subtitle">
Your intelligent companion for analyzing, predicting, and mitigating urban heat challenges.
</div>

<div class="ai-feature">🔥 Detect Heat Hotspots</div>
<div class="ai-feature">📈 Forecast Future Heat Trends</div>
<div class="ai-feature">🌡 Understand Temperature Drivers</div>
<div class="ai-feature">⚠ Assess Vulnerability & Risk Zones</div>
<div class="ai-feature">🧠 Explore SHAP-Based Insights</div>
<div class="ai-feature">💡 Receive AI-Powered Recommendations</div>

</div>
""", unsafe_allow_html=True)

    # ------------------------------
    # QUICK ACTIONS
    # ------------------------------

    c1, c2 = st.columns(2)

    if c1.button("🔥 Hotspots"):
        st.session_state.messages.append(
            (
                "Assistant",
                project_chatbot("hotspots")
            )
        )
        st.rerun()

    if c2.button("📈 Future"):
        st.session_state.messages.append(
            (
                "Assistant",
                project_chatbot("future")
            )
        )
        st.rerun()

    c3, c4 = st.columns(2)

    if c3.button("🌡 Drivers"):
        st.session_state.messages.append(
            (
                "Assistant",
                project_chatbot("driver")
            )
        )
        st.rerun()

    if c4.button("⚠ Risk"):
        st.session_state.messages.append(
            (
                "Assistant",
                project_chatbot("risk")
            )
        )
        st.rerun()

    st.divider()

    # ------------------------------
    # CHAT HISTORY
    # ------------------------------

    for role, message in st.session_state.messages:

        if role == "You":

            with st.chat_message("user"):
                st.write(message)

        else:

            with st.chat_message("assistant"):
                st.write(message)

    # ------------------------------
    # CHAT INPUT
    # ------------------------------

    question = st.chat_input(
        "Ask anything about Urban Heat..."
    )

    if question:

        st.session_state.messages.append(
            (
                "You",
                question
            )
        )

        response = project_chatbot(question)

        st.session_state.messages.append(
            (
                "Assistant",
                response
            )
        )

        st.rerun()

    # ------------------------------
    # CLEAR CHAT
    # ------------------------------

    if st.button("🗑 Clear Chat"):

        st.session_state.messages = []
        st.rerun()


# ==================================
# OPEN CHAT POPUP
# ==================================

if st.session_state.chat_open:
    chatbot_popup()


# ==================================================
# HEADER
# ==================================================

st.markdown("""
    <div style="
background:white;
padding:25px;
border-radius:20px;
box-shadow:0 4px 20px rgba(0,0,0,0.08);
margin-bottom:20px;
">

<h1 style="
margin:0;
font-size:42px;
color:#111827;
">
🌍 Urban Heat Mitigation Decision Support System
</h1>

<p style="
font-size:18px;
color:#6B7280;
margin-top:10px;
">
AI/ML Powered Urban Heat Assessment for Vijayawada
</p>

</div>
""",
unsafe_allow_html=True)


# ==================================================
# OVERVIEW PAGE
# ==================================================

if page == "Overview":

    left_col, right_col = st.columns(
    [3,1]
    )
    with left_col:

        st.markdown("""
        <div style="
        background:#E8F5E9;
        padding:25px;
        border-radius:15px;
        ">
        <h2 style='color:#2E7D32'>
        Key Findings
        </h2>

        <ul style='font-size:18px;'>

        <li>Hotspot Area: 118.36 km²</li>

        <li>Heat Risk Coverage: 76%</li>

        <li>Best Cooling Strategy:
        Water Enhancement</li>

        <li>Estimated Cooling:
        2.09°C</li>

        <li>AI Model Accuracy (R²):
        0.326</li>

        </ul>
        </div>
        """,
        unsafe_allow_html=True
        )

    with right_col:

        st.markdown("""
        <div style="
        background:white;
        padding:28px;
        border-radius:20px;
        text-align:center;
        box-shadow:
        0px 0px 15px rgba(0,0,0,0.1);
        ">

        <h2>☀️</h2>

        <h1>30.15°C</h1>
        <p>Average Surface Temp</p>
        
        <p><b>Vijayawada</b></p>
        </div>
        <br>
        """,
        unsafe_allow_html=True
        )

    k1,k2,k3,k4 = st.columns(4)

    st.markdown("<br>", unsafe_allow_html=True)

    with k1:
        st.markdown("""
        <div style="
        background:white;
        padding:20px;
        border-radius:15px;
        text-align:center;
        box-shadow:0px 2px 10px rgba(0,0,0,0.08);
        ">

        <h3>🎯</h3>

        <h1>0.326</h1>

        <p>R² Accuracy</p>

        </div>
        """, unsafe_allow_html=True)
    
    with k2:
        st.markdown("""
        <div style="
        background:white;
        padding:20px;
        border-radius:15px;
        text-align:center;
        box-shadow:0px 2px 10px rgba(0,0,0,0.08);
        ">

        <h3>📉</h3>

        <h1>2.39°C</h1>

        <p>MAE Error</p>

        </div>
        """, unsafe_allow_html=True)

    with k3:
        st.markdown("""
        <div style="
        background:white;
        padding:20px;
        border-radius:15px;
        text-align:center;
        box-shadow:0px 2px 10px rgba(0,0,0,0.08);
        ">

        <h3>🔥</h3>

        <h1>118.36</h1>

        <p>Hotspot Area (km²)</p>

        </div>
        """, unsafe_allow_html=True)

    with k4:
        st.markdown("""
        <div style="
        background:white;
        padding:20px;
        border-radius:15px;
        text-align:center;
        box-shadow:0px 2px 10px rgba(0,0,0,0.08);
        ">

        <h3>💧</h3>

        <h1>2.09°C</h1>

        <p>Best Cooling Effect</p>

        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.info("""
    🟢 System Status : Active

    🛰 Satellite Data : Landsat 8

    🌦 Weather Data : ERA5

    🤖 AI Model : XGBoost

    📍 Study Area : Vijayawada
    """)

    

    st.markdown("""
    <hr style="
    height:2px;
    border:none;
    background:#E0E0E0;
    ">
    """,

    unsafe_allow_html=True)

    st.subheader("Heat Risk Indicator")

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=76,
            title={"text": "Heat Risk (%)"},
            gauge={
                "axis": {"range": [0, 100]}
            }
        )
    )

    st.plotly_chart(
        gauge,
        width="stretch"
    )

    st.divider()

    c1,c2,c3 = st.columns(3)

    c1.success("""
    🌳 Vegetation Cooling

    NDVI reduces heat
    across green regions.
    """)

    c2.warning("""
    🏢 Built-up Impact

    NDBI contributes
    to heat stress.
    """)

    c3.info("""
    💧 Water Cooling

    Water bodies provide
    significant cooling.
    """)

    st.divider()

    st.subheader(
        "Impact of Recommended Intervention"
    )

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

# ==================================================
# DRIVERS PAGE
# ==================================================

elif page == "Drivers":

    st.subheader(
        "Urban Heat Drivers"
    )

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

• Humidity is the strongest urban heat driver.

• Wind speed significantly affects cooling.

• Built-up regions increase temperatures.

• Vegetation helps reduce heat stress.

• Water bodies contribute to cooling.
""")

# ==================================================
# INTERVENTIONS PAGE
# ==================================================

elif page == "Interventions":

    st.subheader(
        "Cooling Scenario Analysis"
    )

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

    st.subheader(
        "Interactive Scenario Evaluation"
    )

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

    st.divider()

    st.subheader(
    "Interactive Cooling Scenario Simulator"
    )

    tree_cover = st.slider(
    "Increase Tree Cover (%)",
    0,
    50,
    10
    )

    water_area = st.slider(
    "Increase Water Body Area (%)",
    0,
    50,
    10
    )

    cool_roof = st.slider(
    "Cool Roof Coverage (%)",
    0,
    50,
    10
    )

    tree_cooling = (
    tree_cover / 10
    ) * 0.53

    water_cooling = (
    water_area / 10
    ) * 2.09

    roof_cooling = (
    cool_roof / 10
    ) * 0.80

    total_cooling = (
    tree_cooling
    + water_cooling
    + roof_cooling
    )

    current_temp = 30.15

    new_temp = (
    current_temp
    - total_cooling
    )

    st.divider()

    st.subheader(
    "Simulation Results"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
    "Current Temp",
    f"{current_temp:.2f} °C"
    )

    c2.metric(
    "Cooling Achieved",
    f"{total_cooling:.2f} °C"
    )

    c3.metric(
    "Predicted Temp",
    f"{new_temp:.2f} °C"
    )

    sim_df = pd.DataFrame({
    "Intervention":[
        "Trees",
        "Water",
        "Cool Roof"
    ],
    "Cooling":[
        tree_cooling,
        water_cooling,
        roof_cooling
    ]
    })

    fig = px.bar(
    sim_df,
    x="Intervention",
    y="Cooling",
    title="Cooling Contribution"
    )

    st.plotly_chart(
    fig,
    width="stretch"
    )

    st.subheader(
    "AI Recommendation"
    )

    best = sim_df.loc[
    sim_df["Cooling"].idxmax()
    ]

    st.success(
    f"""
    Best Intervention:

    {best['Intervention']}

    Expected Cooling:

    {best['Cooling']:.2f} °C
    """
    )


# ==================================================
# HEAT MAPS PAGE
# ==================================================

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

    st.divider()

    st.subheader(
        "Interactive GIS Heat Map"
    )

    m = folium.Map(
        location=[16.52, 80.65],
        zoom_start=11,
        tiles=None
    )

    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
        attr="Google Satellite",
        name="Satellite View",
        overlay=False,
        control=True
    ).add_to(m)

    folium.TileLayer(
        "OpenStreetMap",
        name="Street View"
    ).add_to(m)

    for idx, row in hotspot_points.iterrows():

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
            radius=5,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=f"""
            Heat Hotspot #{idx+1}

            Temperature: {temp:.2f} °C

            Latitude: {row['Latitude']:.5f}

            Longitude: {row['Longitude']:.5f}
            """
        ).add_to(m)

    folium.LayerControl().add_to(m)

    st.info("""
🔥 Heat Risk Levels

Dark Red : >45°C

Red : 40–45°C

Orange : 37–40°C

Yellow : 35–37°C
""")

    st_folium(
        m,
        width=1000,
        height=600
    )

    st.divider()

    st.subheader(
        "Hotspot Statistics"
    )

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

    st.subheader(
        "Highest Temperature Hotspot"
    )

    hottest = hotspot_points.loc[
        hotspot_points["Temperature"].idxmax()
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Temperature",
        f"{hottest['Temperature']:.2f} °C"
    )

    c2.metric(
        "Latitude",
        f"{hottest['Latitude']:.5f}"
    )

    c3.metric(
        "Longitude",
        f"{hottest['Longitude']:.5f}"
    )

    st.divider()

    st.subheader(
        "Top 10 Hottest Locations"
    )

    top10 = hotspot_points.nlargest(
        10,
        "Temperature"
    )

    st.dataframe(
        top10,
        width="stretch"
    )

    st.divider()

    st.subheader(
        "Temperature Lookup Tool"
    )

    selected_index = st.slider(
        "Select Hotspot",
        0,
        len(hotspot_points) - 1,
        0
    )

    selected = hotspot_points.iloc[
        selected_index
    ]

    l1, l2, l3 = st.columns(3)

    l1.metric(
        "Temperature",
        f"{selected['Temperature']:.2f} °C"
    )

    l2.metric(
        "Latitude",
        f"{selected['Latitude']:.5f}"
    )

    l3.metric(
        "Longitude",
        f"{selected['Longitude']:.5f}"
    )

    csv = hotspot_points.to_csv(
        index=False
    )

    st.download_button(
        label="Download Hotspot Dataset",
        data=csv,
        file_name="UrbanHeat_Hotspots.csv",
        mime="text/csv"
    )

elif page == "Future Prediction":
    
    st.subheader(
    "Future Heat Forecast"
    )

    st.dataframe(
    future_heat,
    width="stretch"
    )

    fig = px.line(
    future_heat,
    x="Year",
    y="Temperature",
    markers=True,
    title="Future Urban Heat Projection"
    )

    st.plotly_chart(
    fig,
    width="stretch"
    )

    increase = (
    future_heat.iloc[-1]["Temperature"]
    -
    future_heat.iloc[0]["Temperature"]
    )

    c1,c2,c3 = st.columns(3)

    c1.metric(
    "2024",
    f"{future_heat.iloc[0]['Temperature']:.2f}°C"
    )

    c2.metric(
    "2030",
    f"{future_heat.iloc[1]['Temperature']:.2f}°C"
    )

    c3.metric(
    "2035",
    f"{future_heat.iloc[2]['Temperature']:.2f}°C"
    )

    if increase > 3:

        st.error("""
        High Future Heat Risk
        Urban temperatures may rise significantly
        without intervention.
        """)
    st.success("""
Recommended Actions

• Increase urban tree cover

• Restore lakes

• Expand water bodies

• Implement cool roofs

• Reduce built-up heat islands
""")



# ==================================================
# RECOMMENDATIONS PAGE
# ==================================================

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
    
    st.divider()

    st.subheader(
    "Top Intervention Zones"
    )

    st.dataframe(
    intervention_zones,
    width="stretch"
    )
    
    st.divider()

    st.subheader(
    "Priority Intervention Map"
    )

    m2 = folium.Map(
    location=[16.52, 80.65],
    zoom_start=11
    )

    for _, row in intervention_zones.iterrows():

        folium.Marker(
            [
            row["Latitude"],
            row["Longitude"]
            ],
            popup=f"""
            Recommendation:
            {row['Recommendation']}

            Temperature:
            {row['Temperature']:.2f} °C
            """
        ).add_to(m2)
    
    st_folium(
        m2,
        width=1000,
        height=500
        )


elif page == "Explainable AI":

    st.subheader(
    "Explainable AI Analysis"
    )

    st.image(
    shap_image,
    width="stretch"
    ) 

    st.dataframe(
    shap_importance,
    width="stretch"
    )

    fig = px.bar(
    shap_importance,
    x="Feature",
    y="Importance",
    title="Global Feature Importance"
    )

    st.plotly_chart(
    fig,
    width="stretch"
    )

    top = shap_importance.iloc[0]

    st.success(
    f"""
    Most Influential Driver

    {top['Feature']}

    Impact Score:

    {top['Importance']:.3f}
    """
    )

    st.info("""
    Explanation

    SHAP explains how each feature
    contributes to urban heat.

    Higher SHAP values indicate
    stronger influence on temperature.

    This improves transparency
    and trust in AI predictions.
    """)   
   
elif page == "Vulnerability Index":

    st.subheader(
    "Urban Heat Vulnerability Index"
    )

    st.dataframe(
    uhvi_summary,
    width="stretch"
    )

    fig = px.pie(
    uhvi_summary,
    names="Risk",
    values="Count",
    title="Heat Vulnerability Distribution"
    )

    st.plotly_chart(
    fig,
    width="stretch"
    )

    fig2 = px.bar(
    uhvi_summary,
    x="Risk",
    y="Count",
    title="Risk Category Count"
    )

    st.plotly_chart(
    fig2,
    width="stretch"
    )

    highest = (
    uhvi_summary
    .sort_values(
        by="Count",
        ascending=False
    )
    .iloc[0]
    )

    st.success(
    f"""
    Dominant Risk Level:

    {highest['Risk']}

    Affected Locations:

    {highest['Count']}
    """
    )

    st.info("""
    Recommended Actions

    • Prioritize Very High Risk Zones

    • Increase Urban Vegetation

    • Expand Water Bodies

    • Promote Cool Roof Programs

    • Reduce Impervious Surfaces

    • Create Urban Cooling Corridors
    """)

# ==================================================
# ARCHITECTURE PAGE
# ==================================================

elif page == "Architecture":

    st.subheader(
        "System Architecture"
    )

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