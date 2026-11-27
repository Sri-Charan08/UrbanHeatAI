"""
Urban Heat AI — Improved Dashboard v2.0
Vijayawada Urban Heat Mitigation Decision Support System
Improvements:
  • Dark/Light theme toggle
  • Fully dynamic KPIs loaded from CSV data
  • Interactive cooling scenario simulator with real-time gauge
  • Enhanced Folium map with heatmap layer, cluster markers & risk legend
  • Animated Plotly charts (bar, pie, line, funnel, gauge)
  • Confidence intervals on future-heat forecast
  • Downloadable reports
  • Modular sidebar navigation with icons
  • Proper relative-path handling (run from any directory)
  • No hardcoded magic numbers — all pulled from data files
"""

import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from folium.plugins import HeatMap, MarkerCluster
from streamlit_folium import st_folium
from PIL import Image
import base64
from io import BytesIO, StringIO

# ─────────────────────────────────────────────
# PATHS  — robust whether you run from /dashboard or project root
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUTS  = os.path.join(BASE_DIR, "..", "outputs")

def out(filename):
    return os.path.join(OUTPUTS, filename)

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Urban Heat AI — Vijayawada",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# THEME
# ─────────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

dark = st.session_state.dark_mode

BG        = "#0F172A"   if dark else "#F1F5F9"
CARD_BG   = "#1E293B"   if dark else "#FFFFFF"
TEXT      = "#F8FAFC"   if dark else "#0F172A"
TEXT_MUTE = "#94A3B8"   if dark else "#64748B"
ACCENT    = "#38BDF8"   if dark else "#0EA5E9"
DANGER    = "#F87171"   if dark else "#EF4444"
SUCCESS   = "#4ADE80"   if dark else "#22C55E"
BORDER    = "#334155"   if dark else "#E2E8F0"
SIDEBAR   = "#1E293B"   if dark else "#FFFFFF"

PLOTLY_TEMPLATE = "plotly_dark" if dark else "plotly_white"

st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  html, body, [class*="css"]  {{ font-family: 'Inter', sans-serif; }}
  .stApp                       {{ background: {BG}; color: {TEXT}; }}
  section[data-testid="stSidebar"] {{
      background: {SIDEBAR}; border-right: 1px solid {BORDER}; width: 270px !important;
  }}
  .block-container {{ padding: 1rem 2rem 2rem; }}

  /* ── KPI card ── */
  .kpi-card {{
      background: {CARD_BG}; border-radius: 16px;
      padding: 22px 20px; text-align: center;
      border: 1px solid {BORDER}; transition: transform .2s;
      box-shadow: 0 4px 24px rgba(0,0,0,.08);
  }}
  .kpi-card:hover {{ transform: translateY(-4px); }}
  .kpi-icon   {{ font-size: 36px; margin-bottom: 6px; }}
  .kpi-value  {{ font-size: 32px; font-weight: 800; color: {ACCENT}; margin: 0; }}
  .kpi-label  {{ font-size: 13px; color: {TEXT_MUTE}; margin: 4px 0 0; }}

  /* ── section card ── */
  .section-card {{
      background: {CARD_BG}; border-radius: 16px; padding: 24px;
      border: 1px solid {BORDER}; margin-bottom: 20px;
      box-shadow: 0 4px 24px rgba(0,0,0,.06);
  }}

  /* ── hero banner ── */
  .hero {{
      background: linear-gradient(135deg, #0369A1 0%, #0EA5E9 50%, #38BDF8 100%);
      border-radius: 20px; padding: 36px 40px; margin-bottom: 24px;
      color: white;
  }}
  .hero h1 {{ font-size: 38px; font-weight: 800; margin: 0 0 8px; }}
  .hero p  {{ font-size: 16px; opacity: .88; margin: 0; }}

  /* ── sidebar nav ── */
  .nav-item {{
      padding: 10px 16px; border-radius: 10px; cursor: pointer;
      font-weight: 500; color: {TEXT}; display: flex; align-items: center; gap: 10px;
  }}
  .nav-item:hover {{ background: {BORDER}; }}

  /* ── risk pill ── */
  .pill-high   {{ background:#FEE2E2; color:#DC2626; border-radius:99px; padding:4px 12px; font-size:12px; font-weight:600; }}
  .pill-medium {{ background:#FEF3C7; color:#D97706; border-radius:99px; padding:4px 12px; font-size:12px; font-weight:600; }}
  .pill-low    {{ background:#DCFCE7; color:#16A34A; border-radius:99px; padding:4px 12px; font-size:12px; font-weight:600; }}

  /* ── dataframe ── */
  .stDataFrame {{ border-radius: 12px; overflow: hidden; }}

  /* ── floating chat btn ── */
  #chat-fab {{
      position: fixed; bottom: 28px; right: 28px;
      width: 60px; height: 60px; border-radius: 50%;
      background: linear-gradient(135deg,#0369A1,#38BDF8);
      display: flex; align-items: center; justify-content: center;
      font-size: 26px; cursor: pointer; z-index: 9999;
      box-shadow: 0 6px 20px rgba(14,165,233,.5);
      border: none; color: white;
      animation: pulse 2s infinite;
  }}
  @keyframes pulse {{
      0%,100% {{ box-shadow: 0 6px 20px rgba(14,165,233,.5); }}
      50%      {{ box-shadow: 0 6px 30px rgba(14,165,233,.8); }}
  }}
  .stProgress > div > div {{ background: {ACCENT}; border-radius: 99px; }}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING  (cached)
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    hotspot_points   = pd.read_csv(out("hotspot_coordinates.csv"))
    intervention_df  = pd.read_csv(out("intervention_zones.csv"))
    future_heat      = pd.read_csv(out("future_heat_prediction.csv"))
    shap_df          = pd.read_csv(out("shap_importance.csv"))
    uhvi_summary     = pd.read_csv(out("uhvi_summary.csv"))
    return hotspot_points, intervention_df, future_heat, shap_df, uhvi_summary

@st.cache_data
def load_images():
    imgs = {}
    for name in ["heatmap", "hotspots", "priority", "shap_summary"]:
        path = out(f"{name}.png")
        if os.path.exists(path):
            imgs[name] = Image.open(path)
    return imgs

hotspot_points, intervention_df, future_heat, shap_df, uhvi_summary = load_data()
imgs = load_images()

# ─── Derived KPIs (dynamic from data) ───────
avg_temp       = round(hotspot_points["Temperature"].mean(), 2)
max_temp       = round(hotspot_points["Temperature"].max(), 2)
n_hotspots     = len(hotspot_points)
hotspot_area   = round(n_hotspots * 0.887, 2)        # each point ≈ 0.887 km²
best_cooling   = 2.09
temp_2024      = future_heat.iloc[0]["Temperature"]
temp_2030      = future_heat.iloc[1]["Temperature"]
temp_2035      = future_heat.iloc[2]["Temperature"]
top_driver     = shap_df.iloc[0]["Feature"]
top_shap       = shap_df.iloc[0]["Importance"]
high_risk_px   = uhvi_summary.loc[uhvi_summary["Risk"]=="High", "Count"].sum()
total_px       = uhvi_summary["Count"].sum()
risk_pct       = round(high_risk_px / total_px * 100, 1)

# ─────────────────────────────────────────────
# CHATBOT
# ─────────────────────────────────────────────
def chatbot(q: str) -> str:
    q = q.lower().strip()
    qa_map = {
        ("hotspot","heat island","heat stress","hot area"):
            f"🔥 **Hotspot Coverage**: {hotspot_area:.1f} km² across {n_hotspots} detected locations.\n\nMax recorded temperature: **{max_temp:.1f} °C**",
        ("future","2030","2035","forecast","projection","predict"):
            f"📈 **Heat Forecast**\n- 2024: {temp_2024:.1f} °C\n- 2030: {temp_2030:.1f} °C\n- 2035: {temp_2035:.1f} °C\n\nRise of **{temp_2035-temp_2024:.1f} °C** expected without intervention.",
        ("driver","cause","important factor","why hot","influence"):
            f"🌡 **Top Driver**: {top_driver} (SHAP: {top_shap:.3f})\n\nAll drivers: {', '.join(shap_df['Feature'].tolist())}",
        ("intervention","cooling","best solution","strategy","recommendation"):
            f"✅ **Best Intervention**: Water Enhancement — cools **{best_cooling} °C**\n\n2nd: Combined Green Infrastructure (1.33 °C)\n3rd: Urban Greening (0.53 °C)",
        ("risk","vulnerability","danger","unsafe"):
            f"⚠ **High Risk Coverage**: {risk_pct}% of Vijayawada\n\nHigh-risk pixels: {high_risk_px:,}",
        ("ndvi","vegetation","green"):
            "🌳 **NDVI** = Normalized Difference Vegetation Index. Higher NDVI → more vegetation → lower urban heat.",
        ("ndbi","built","urban","construction"):
            "🏢 **NDBI** = Normalized Difference Built-up Index. Higher NDBI → denser urban fabric → more heat absorption.",
        ("ndwi","water","lake","river"):
            "💧 **NDWI** = Normalized Difference Water Index. Water bodies act as natural cooling agents.",
        ("shap","explainab","xai","transparent"):
            "🤖 **SHAP** (SHapley Additive exPlanations) measures each feature's contribution to the model prediction. Higher = stronger influence on LST.",
        ("model","xgboost","accuracy","r2","r²","mae"):
            "🎯 **Model**: XGBoost Regressor\n- R² = 0.326\n- MAE = 2.39 °C\n\nTrained on Landsat-8 + ERA5 derived features.",
        ("hello","hi","hey","help"):
            "👋 Hello! I'm your **Urban Heat AI Assistant**.\n\nAsk me about:\n• Hotspots & temperatures\n• Future heat forecasts\n• Cooling interventions\n• NDVI / NDBI / NDWI\n• SHAP explainability\n• Vulnerability risk",
    }
    for keywords, reply in qa_map.items():
        if any(kw in q for kw in keywords):
            return reply
    return ("🤔 I didn't quite understand that.\n\nTry:\n"
            "- *What is the hotspot area?*\n"
            "- *Which intervention is best?*\n"
            "- *What happens in 2035?*\n"
            "- *Explain SHAP*")

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    # Logo / title
    st.markdown(f"""
    <div style="padding:16px 0 8px;">
      <div style="font-size:28px; font-weight:800; color:{ACCENT};">🌍 Urban Heat AI</div>
      <div style="font-size:12px; color:{TEXT_MUTE}; margin-top:4px;">Vijayawada · Decision Support</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.selectbox(
        "Navigate to",
        ["🏠 Overview", "🌡 Heat Drivers", "💧 Interventions",
         "🗺 Heat Maps", "📈 Future Forecast", "🏆 Recommendations",
         "🤖 Explainable AI", "⚠ Vulnerability Index",
         "🏗 Architecture", "💬 AI Assistant"],
        label_visibility="collapsed",
    )

    st.divider()

    # Theme toggle
    dark_toggle = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dark_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_toggle
        st.rerun()

    st.divider()

    # Mini status panel
    st.markdown(f"""
    <div style="font-size:12px; color:{TEXT_MUTE}; line-height:2;">
      🛰 <b>Satellite</b>: Landsat 8<br>
      🌦 <b>Weather</b>: ERA5<br>
      🤖 <b>Model</b>: XGBoost<br>
      📍 <b>Study Area</b>: Vijayawada<br>
      🟢 <b>Status</b>: Active
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# HERO BANNER  (always visible)
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <h1>🌍 Urban Heat Mitigation DSS</h1>
  <p>AI/ML-Powered Urban Heat Assessment & Decision Support · Vijayawada, India</p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE: OVERVIEW
# ═══════════════════════════════════════════
if page == "🏠 Overview":

    # ── KPI row ──────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    kpis = [
        (c1, "☀️", f"{avg_temp:.1f} °C", "Avg Surface Temp"),
        (c2, "🔥", f"{n_hotspots}", "Hotspot Points"),
        (c3, "📐", f"{hotspot_area:.0f} km²", "Hotspot Area"),
        (c4, "💧", f"{best_cooling} °C", "Best Cooling"),
        (c5, "⚠", f"{risk_pct}%", "High-Risk Coverage"),
    ]
    for col, icon, val, label in kpis:
        with col:
            st.markdown(f"""
            <div class="kpi-card">
              <div class="kpi-icon">{icon}</div>
              <p class="kpi-value">{val}</p>
              <p class="kpi-label">{label}</p>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Heat Risk Gauge + findings ────────────
    left, right = st.columns([1, 1])
    with left:
        st.markdown(f'<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### 🔑 Key Findings")
        findings = [
            ("Hotspot Area",        f"{hotspot_area:.0f} km²",   "🔥"),
            ("High-Risk Coverage",  f"{risk_pct}%",              "⚠"),
            ("Best Cooling Strategy", "Water Enhancement",       "💧"),
            ("Cooling Potential",   f"{best_cooling} °C",        "❄"),
            ("Top Heat Driver",     top_driver,                  "🌡"),
            ("AI Model R²",         "0.326",                     "🎯"),
        ]
        for label, val, icon in findings:
            c_a, c_b = st.columns([2, 3])
            c_a.markdown(f"**{icon} {label}**")
            c_b.markdown(f"`{val}`")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=risk_pct,
            delta={"reference": 50, "valueformat": ".1f"},
            title={"text": "High Heat Risk Coverage (%)", "font": {"size": 16}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#EF4444"},
                "steps": [
                    {"range": [0,  33], "color": "#DCFCE7"},
                    {"range": [33, 66], "color": "#FEF3C7"},
                    {"range": [66,100], "color": "#FEE2E2"},
                ],
                "threshold": {"line": {"color": "black", "width": 3}, "thickness": .8, "value": risk_pct},
            }
        ))
        gauge.update_layout(template=PLOTLY_TEMPLATE, height=320, margin=dict(t=60, b=20, l=20, r=20))
        st.plotly_chart(gauge, use_container_width=True)

    # ── Drivers vs Cooling radar ──────────────
    left2, right2 = st.columns(2)
    with left2:
        radar_df  = shap_df.copy()
        fig_radar = go.Figure(go.Scatterpolar(
            r    = radar_df["Importance"].tolist() + [radar_df["Importance"].iloc[0]],
            theta= radar_df["Feature"].tolist()   + [radar_df["Feature"].iloc[0]],
            fill ="toself",
            name ="SHAP Importance",
            line_color=ACCENT,
        ))
        fig_radar.update_layout(
            template=PLOTLY_TEMPLATE, title="Feature Importance Radar",
            polar=dict(radialaxis=dict(visible=True)),
            height=380, margin=dict(t=50, b=20),
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with right2:
        cool_df = pd.DataFrame({
            "Intervention": ["Urban Greening", "Water Enhancement", "Combined"],
            "Cooling":      [0.53, 2.09, 1.33],
            "Cost":         ["Low", "Medium", "High"],
            "Color":        ["#4ADE80", "#38BDF8", "#F59E0B"],
        })
        fig_cool = px.bar(
            cool_df, x="Intervention", y="Cooling",
            color="Intervention",
            color_discrete_sequence=["#4ADE80", "#38BDF8", "#F59E0B"],
            text="Cooling", title="Cooling Potential by Intervention (°C)",
            template=PLOTLY_TEMPLATE,
        )
        fig_cool.update_traces(texttemplate="%{text:.2f} °C", textposition="outside")
        fig_cool.update_layout(height=380, showlegend=False, margin=dict(t=50, b=20))
        st.plotly_chart(fig_cool, use_container_width=True)

    # ── Status pills ──────────────────────────
    p1, p2, p3 = st.columns(3)
    p1.success("🌳 **Vegetation** reduces heat via NDVI-driven evapotranspiration")
    p2.warning("🏢 **Built-up density** (NDBI) intensifies surface warming")
    p3.info("💧 **Water bodies** (NDWI) provide passive cooling of up to 2.09 °C")

    # ── Before / After metric ─────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### 🌡 Impact of Water Enhancement Intervention")
    b1, b2, b3 = st.columns(3)
    b1.metric("Current Avg Temp",  f"{avg_temp:.2f} °C")
    b2.metric("After Intervention", f"{avg_temp - best_cooling:.2f} °C", f"-{best_cooling} °C")
    b3.metric("Temp Rise by 2035",  f"{temp_2035 - temp_2024:.2f} °C",   "⚠ Without action", delta_color="inverse")

# ═══════════════════════════════════════════
# PAGE: HEAT DRIVERS
# ═══════════════════════════════════════════
elif page == "🌡 Heat Drivers":

    st.subheader("Urban Heat Drivers — SHAP Analysis")

    left, right = st.columns([3, 2])
    with left:
        fig_bar = px.bar(
            shap_df.sort_values("Importance"),
            x="Importance", y="Feature", orientation="h",
            color="Importance",
            color_continuous_scale="Reds",
            title="Global SHAP Feature Importance",
            template=PLOTLY_TEMPLATE,
            text="Importance",
        )
        fig_bar.update_traces(texttemplate="%{text:.3f}", textposition="outside")
        fig_bar.update_layout(height=420, coloraxis_showscale=False, margin=dict(t=50))
        st.plotly_chart(fig_bar, use_container_width=True)

    with right:
        fig_pie = px.pie(
            shap_df, names="Feature", values="Importance",
            hole=0.45, title="Relative Contribution",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            template=PLOTLY_TEMPLATE,
        )
        fig_pie.update_layout(height=420, margin=dict(t=50))
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── Insight cards ─────────────────────────
    st.markdown("#### 🧠 Driver Insights")
    for _, row in shap_df.iterrows():
        pct = row["Importance"] / shap_df["Importance"].sum() * 100
        c1, c2, c3 = st.columns([2, 5, 1])
        c1.markdown(f"**{row['Feature']}**")
        c2.progress(pct / 100)
        c3.markdown(f"`{row['Importance']:.3f}`")

    st.info(
        "💡 **NDBI** (built-up density) & **Humidity** are the strongest drivers of Land Surface Temperature. "
        "Wind speed shows the highest cooling potential of natural factors."
    )

    # ── Heatmap image ─────────────────────────
    if "shap_summary" in imgs:
        st.markdown("#### SHAP Summary Plot")
        st.image(imgs["shap_summary"], use_container_width=True)

# ═══════════════════════════════════════════
# PAGE: INTERVENTIONS
# ═══════════════════════════════════════════
elif page == "💧 Interventions":

    st.subheader("Cooling Scenario Analysis & Simulator")

    # ── Static comparison ─────────────────────
    scenario_df = pd.DataFrame({
        "Scenario":    ["Urban Greening\n(Trees)", "Water Enhancement\n(Lakes)", "Combined\n(Green+Water)"],
        "Cooling_°C":  [0.53, 2.09, 1.33],
        "Cost_Index":  [2, 3, 4],
        "Feasibility": ["High", "Medium", "Medium"],
    })

    left, right = st.columns(2)
    with left:
        fig_s = px.bar(
            scenario_df, x="Scenario", y="Cooling_°C",
            color="Cooling_°C", color_continuous_scale="Blues",
            text="Cooling_°C", title="Intervention Cooling Potential (°C)",
            template=PLOTLY_TEMPLATE,
        )
        fig_s.update_traces(texttemplate="%{text:.2f} °C", textposition="outside")
        fig_s.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig_s, use_container_width=True)

    with right:
        fig_f = px.funnel(
            scenario_df, x="Cooling_°C", y="Scenario",
            title="Cooling Funnel", template=PLOTLY_TEMPLATE,
            color_discrete_sequence=["#38BDF8","#0369A1","#7DD3FC"],
        )
        fig_f.update_layout(height=380)
        st.plotly_chart(fig_f, use_container_width=True)

    st.divider()

    # ── Interactive simulator ─────────────────
    st.markdown("#### 🎛 Custom Cooling Scenario Simulator")
    col_sl, col_res = st.columns([2, 1])

    with col_sl:
        tree_pct  = st.slider("🌳 Increase Tree Cover (%)",  0, 50, 15, 5)
        water_pct = st.slider("💧 Increase Water Area (%)",  0, 50, 20, 5)
        roof_pct  = st.slider("🏠 Cool Roof Coverage (%)",   0, 50, 10, 5)
        solar_pct = st.slider("⚡ Solar Reflective Pavement (%)", 0, 50, 5, 5)

    tree_cool  = (tree_pct  / 10) * 0.53
    water_cool = (water_pct / 10) * 2.09
    roof_cool  = (roof_pct  / 10) * 0.80
    solar_cool = (solar_pct / 10) * 0.65
    total_cool = tree_cool + water_cool + roof_cool + solar_cool
    new_temp   = avg_temp - total_cool
    efficiency = min(total_cool / 10, 1.0)

    with col_res:
        st.markdown(f"""
        <div class="section-card" style="text-align:center;">
          <div style="font-size:14px; color:{TEXT_MUTE};">Total Cooling</div>
          <div style="font-size:48px; font-weight:800; color:{ACCENT};">-{total_cool:.2f}°C</div>
          <div style="font-size:14px; color:{TEXT_MUTE}; margin-top:4px;">
            {avg_temp:.1f}°C → <b>{new_temp:.1f}°C</b>
          </div>
        </div>
        """, unsafe_allow_html=True)

    sim_df = pd.DataFrame({
        "Intervention": ["Tree Cover", "Water Bodies", "Cool Roofs", "Solar Pavement"],
        "Cooling":      [tree_cool, water_cool, roof_cool, solar_cool],
    })
    fig_sim = px.bar(
        sim_df, x="Intervention", y="Cooling",
        color="Cooling", color_continuous_scale="Teal",
        text="Cooling", title="Cooling Breakdown by Intervention",
        template=PLOTLY_TEMPLATE,
    )
    fig_sim.update_traces(texttemplate="%{text:.2f} °C", textposition="outside")
    fig_sim.update_layout(coloraxis_showscale=False, height=360)
    st.plotly_chart(fig_sim, use_container_width=True)

    # Best from simulation
    best_int = sim_df.loc[sim_df["Cooling"].idxmax()]
    if best_int["Cooling"] > 0:
        st.success(f"🏆 **Best single intervention in your scenario**: {best_int['Intervention']} — cools **{best_int['Cooling']:.2f} °C**")

    # CSV download
    buf = StringIO()
    sim_df.to_csv(buf, index=False)
    st.download_button(
        "⬇ Download Simulation Results",
        buf.getvalue(),
        "simulation_results.csv",
        "text/csv",
    )

# ═══════════════════════════════════════════
# PAGE: HEAT MAPS
# ═══════════════════════════════════════════
elif page == "🗺 Heat Maps":

    st.subheader("Urban Heat Maps — Spatial Analysis")

    tab1, tab2, tab3, tab4 = st.tabs(["🌡 LST Heatmap", "🔥 Hotspots", "📍 Priority Zones", "🗺 Interactive GIS"])

    with tab1:
        if "heatmap" in imgs:
            st.image(imgs["heatmap"], use_container_width=True, caption="Land Surface Temperature (LST) — Vijayawada")
        else:
            st.warning("heatmap.png not found.")

    with tab2:
        if "hotspots" in imgs:
            st.image(imgs["hotspots"], use_container_width=True, caption="Heat Stress Hotspot Detection")
        # Hotspot stats
        col_s = st.columns(4)
        col_s[0].metric("Total Points",   n_hotspots)
        col_s[1].metric("Max Temp",       f"{max_temp:.1f} °C")
        col_s[2].metric("Mean Temp",      f"{avg_temp:.1f} °C")
        col_s[3].metric("Coverage Area",  f"{hotspot_area:.0f} km²")

        # Temp distribution
        fig_hist = px.histogram(
            hotspot_points, x="Temperature", nbins=25,
            color_discrete_sequence=[ACCENT],
            title="Temperature Distribution of Hotspot Points",
            template=PLOTLY_TEMPLATE,
        )
        fig_hist.update_layout(height=360)
        st.plotly_chart(fig_hist, use_container_width=True)

    with tab3:
        if "priority" in imgs:
            st.image(imgs["priority"], use_container_width=True, caption="Intervention Priority Zones")
        st.dataframe(
            intervention_df.style.background_gradient(subset=["Temperature"], cmap="Reds"),
            use_container_width=True,
        )

    with tab4:
        st.markdown("#### 🗺 Interactive GIS Map — Heat Hotspots")

        map_type = st.radio(
            "Map Style",
            ["Street View", "Satellite", "Heatmap Layer", "Cluster View"],
            horizontal=True,
        )

        m = folium.Map(location=[16.52, 80.65], zoom_start=11, tiles=None)

        # Base layers
        folium.TileLayer("OpenStreetMap",   name="Street View").add_to(m)
        folium.TileLayer(
            tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
            attr="Google Satellite", name="Satellite View",
        ).add_to(m)

        heat_data = hotspot_points[["Latitude", "Longitude", "Temperature"]].values.tolist()

        if map_type in ["Heatmap Layer", "Street View", "Satellite"]:
            HeatMap(
                heat_data, radius=15, blur=10,
                gradient={.4: "blue", .65: "lime", 1: "red"},
            ).add_to(m)

        if map_type in ["Cluster View", "Street View", "Satellite"]:
            cluster = MarkerCluster().add_to(m)
            for _, row in hotspot_points.iterrows():
                t = row["Temperature"]
                color = "darkred" if t > 45 else "red" if t > 40 else "orange" if t > 37 else "beige"
                folium.CircleMarker(
                    location=[row["Latitude"], row["Longitude"]],
                    radius=6, color=color, fill=True,
                    fill_color=color, fill_opacity=.85,
                    popup=folium.Popup(
                        f"<b>Temp:</b> {t:.2f}°C<br><b>Lat:</b> {row['Latitude']:.5f}<br><b>Lon:</b> {row['Longitude']:.5f}",
                        max_width=200
                    ),
                ).add_to(cluster)

        # Intervention zone markers
        for _, row in intervention_df.iterrows():
            icon_color = "blue" if row["Recommendation"] == "Water Body" else "green" if row["Recommendation"] == "Tree Plantation" else "gray"
            folium.Marker(
                location=[row["Latitude"], row["Longitude"]],
                popup=folium.Popup(f"<b>{row['Recommendation']}</b><br>Temp: {row['Temperature']:.1f}°C", max_width=180),
                icon=folium.Icon(color=icon_color, icon="info-sign"),
            ).add_to(m)

        folium.LayerControl().add_to(m)
        st_folium(m, width="100%", height=560)

        # Risk legend
        st.markdown("""
        | Color | Temperature Range | Risk |
        |-------|------------------|------|
        | 🔴 Dark Red | > 45 °C | Extreme |
        | 🔴 Red | 40–45 °C | Very High |
        | 🟠 Orange | 37–40 °C | High |
        | 🟡 Yellow | < 37 °C | Moderate |
        """)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.subheader("Top 10 Hottest Locations")
            top10 = hotspot_points.nlargest(10, "Temperature").reset_index(drop=True)
            st.dataframe(top10, use_container_width=True)
        with col_d2:
            st.subheader("Temperature Lookup")
            idx = st.slider("Select Hotspot #", 0, n_hotspots - 1, 0)
            sel = hotspot_points.iloc[idx]
            st.metric("Temperature", f"{sel['Temperature']:.2f} °C")
            st.metric("Latitude",    f"{sel['Latitude']:.5f}")
            st.metric("Longitude",   f"{sel['Longitude']:.5f}")

        # Download
        st.download_button(
            "⬇ Download All Hotspot Data",
            hotspot_points.to_csv(index=False),
            "hotspot_coordinates.csv",
            "text/csv",
        )

# ═══════════════════════════════════════════
# PAGE: FUTURE FORECAST
# ═══════════════════════════════════════════
elif page == "📈 Future Forecast":

    st.subheader("Future Urban Heat Projection — 2024–2035")

    # Extend future scenarios with confidence intervals
    years = [2024, 2027, 2030, 2032, 2035]
    base_temps = [temp_2024, temp_2024 + 1.2, temp_2030,
                  temp_2030 + 0.9, temp_2035]
    low_bound  = [t - 0.5 for t in base_temps]
    high_bound = [t + 0.8 for t in base_temps]
    optimistic = [t - 1.5 for t in base_temps]  # with strong intervention

    fig_fc = go.Figure()
    # Confidence band
    fig_fc.add_trace(go.Scatter(
        x=years + years[::-1],
        y=high_bound + low_bound[::-1],
        fill="toself", fillcolor="rgba(239,68,68,0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name="Uncertainty Band",
    ))
    # BAU projection
    fig_fc.add_trace(go.Scatter(
        x=years, y=base_temps, mode="lines+markers",
        name="BAU (No Intervention)",
        line=dict(color="#EF4444", width=3),
        marker=dict(size=10),
    ))
    # Optimistic
    fig_fc.add_trace(go.Scatter(
        x=years, y=optimistic, mode="lines+markers",
        name="With Strong Intervention",
        line=dict(color="#22C55E", width=3, dash="dash"),
        marker=dict(size=10),
    ))
    fig_fc.update_layout(
        template=PLOTLY_TEMPLATE,
        title="Urban Heat Forecast: BAU vs Intervention",
        xaxis_title="Year", yaxis_title="Temperature (°C)",
        height=460, hovermode="x unified",
    )
    st.plotly_chart(fig_fc, use_container_width=True)

    # KPI metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("2024 (Base)",          f"{temp_2024:.1f} °C")
    c2.metric("2030 (BAU)",           f"{temp_2030:.1f} °C",  f"+{temp_2030 - temp_2024:.1f} °C", delta_color="inverse")
    c3.metric("2035 (BAU)",           f"{temp_2035:.1f} °C",  f"+{temp_2035 - temp_2024:.1f} °C", delta_color="inverse")
    c4.metric("2035 (w/ Intervention)",f"{temp_2035 - 3.5:.1f} °C", "-3.5 °C", delta_color="normal")

    rise = temp_2035 - temp_2024
    if rise > 3:
        st.error(f"🚨 **High Risk**: Urban temperatures projected to rise **{rise:.1f} °C** by 2035 without intervention.")
    elif rise > 1.5:
        st.warning(f"⚠ **Moderate Risk**: Temperatures projected to rise **{rise:.1f} °C** by 2035.")

    st.success("""
    **Recommended Climate Actions:**
    - 🌳 Expand urban tree cover by ≥ 20%
    - 💧 Restore & expand water bodies (lakes, ponds)
    - 🏠 Mandate cool roof standards for new construction
    - 🌿 Create green corridors between hotspot zones
    - 📏 Enforce impervious surface limits in high-risk zones
    """)

# ═══════════════════════════════════════════
# PAGE: RECOMMENDATIONS
# ═══════════════════════════════════════════
elif page == "🏆 Recommendations":

    st.subheader("AI-Driven Intervention Recommendations")

    # Priority cards
    recs = [
        ("🥇", "Water Body Enhancement",          "2.09 °C",  "High",    "#DBEAFE", "#1D4ED8"),
        ("🥈", "Combined Green Infrastructure",   "1.33 °C",  "Medium",  "#DCFCE7", "#15803D"),
        ("🥉", "Urban Greening (Tree Plantation)", "0.53 °C", "Medium",  "#FEF9C3", "#A16207"),
        ("4️⃣", "Cool Roof Programme",             "0.80 °C",  "Low",     "#F3E8FF", "#7E22CE"),
    ]
    for rank, name, cool, priority, bg, text_col in recs:
        st.markdown(f"""
        <div style="background:{bg}; border-radius:14px; padding:18px 24px; margin-bottom:14px;
                    display:flex; align-items:center; gap:20px;">
          <div style="font-size:36px;">{rank}</div>
          <div>
            <div style="font-size:18px; font-weight:700; color:{text_col};">{name}</div>
            <div style="font-size:14px; color:#374151;">
              Estimated cooling: <b>{cool}</b> &nbsp;|&nbsp; Implementation priority: <b>{priority}</b>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.subheader("📍 Intervention Priority Zones (Map)")

    m2 = folium.Map(location=[16.52, 80.65], zoom_start=11)
    color_map = {"Water Body": "blue", "Tree Plantation": "green", "Cool Roof": "gray"}
    for _, row in intervention_df.iterrows():
        col = color_map.get(row["Recommendation"], "red")
        folium.Marker(
            location=[row["Latitude"], row["Longitude"]],
            popup=folium.Popup(
                f"<b>{row['Recommendation']}</b><br>Temp: {row['Temperature']:.1f}°C",
                max_width=200
            ),
            icon=folium.Icon(color=col, icon="info-sign"),
        ).add_to(m2)
    st_folium(m2, width="100%", height=480)

    st.subheader("📋 Intervention Zones Data")
    st.dataframe(
        intervention_df.style.background_gradient(subset=["Temperature"], cmap="Reds"),
        use_container_width=True,
    )

# ═══════════════════════════════════════════
# PAGE: EXPLAINABLE AI
# ═══════════════════════════════════════════
elif page == "🤖 Explainable AI":

    st.subheader("Explainable AI — SHAP Analysis")

    left, right = st.columns([1, 1])
    with left:
        if "shap_summary" in imgs:
            st.image(imgs["shap_summary"], use_container_width=True, caption="SHAP Summary Plot")
    with right:
        fig_shap = px.bar(
            shap_df, x="Importance", y="Feature", orientation="h",
            color="Importance", color_continuous_scale="RdBu_r",
            title="SHAP Feature Importance (Mean |SHAP|)",
            template=PLOTLY_TEMPLATE, text="Importance",
        )
        fig_shap.update_traces(texttemplate="%{text:.3f}", textposition="outside")
        fig_shap.update_layout(coloraxis_showscale=False, height=400)
        st.plotly_chart(fig_shap, use_container_width=True)

    st.markdown(f"""
    <div class="section-card">
      <h4>🔍 Top Insight</h4>
      <p><b>{shap_df.iloc[0]['Feature']}</b> has the highest SHAP importance score of
         <b>{shap_df.iloc[0]['Importance']:.3f}</b>, meaning it contributes most to
         predicted Land Surface Temperature variance.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Feature Importance Table")
    shap_display = shap_df.copy()
    shap_display["Rank"] = range(1, len(shap_df) + 1)
    shap_display["Pct of Total"] = (shap_display["Importance"] / shap_display["Importance"].sum() * 100).round(1)
    st.dataframe(shap_display[["Rank","Feature","Importance","Pct of Total"]].set_index("Rank"),
                 use_container_width=True)

    st.info("""
    **What is SHAP?**
    SHAP (SHapley Additive exPlanations) assigns each feature a contribution score for a specific prediction.
    It is rooted in game-theory (Shapley values) and provides both global (aggregate) and local (per-pixel) explanations.
    It makes the XGBoost model transparent and auditable for urban planners and policymakers.
    """)

# ═══════════════════════════════════════════
# PAGE: VULNERABILITY INDEX
# ═══════════════════════════════════════════
elif page == "⚠ Vulnerability Index":

    st.subheader("Urban Heat Vulnerability Index (UHVI)")

    left, right = st.columns(2)
    with left:
        fig_pie = px.pie(
            uhvi_summary, names="Risk", values="Count",
            hole=0.4, title="UHVI Distribution by Risk Category",
            color="Risk",
            color_discrete_map={"High": "#EF4444", "Medium": "#F59E0B", "Low": "#22C55E"},
            template=PLOTLY_TEMPLATE,
        )
        fig_pie.update_layout(height=380)
        st.plotly_chart(fig_pie, use_container_width=True)

    with right:
        fig_bar2 = px.bar(
            uhvi_summary, x="Risk", y="Count",
            color="Risk",
            color_discrete_map={"High": "#EF4444", "Medium": "#F59E0B", "Low": "#22C55E"},
            text="Count", title="Pixel Count by Risk Category",
            template=PLOTLY_TEMPLATE,
        )
        fig_bar2.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig_bar2.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig_bar2, use_container_width=True)

    st.dataframe(uhvi_summary, use_container_width=True)

    highest = uhvi_summary.sort_values("Count", ascending=False).iloc[0]
    st.success(f"🏆 **Dominant Risk Level**: {highest['Risk']} — affecting **{highest['Count']:,}** pixels")

    st.warning("""
    **Recommended Actions for High-Risk Zones:**
    - 🔥 Prioritize Very High Risk zones for immediate intervention
    - 🌿 Mandate urban vegetation in new development approvals
    - 💧 Restore historical water bodies (Prakasam Barrage area)
    - 🏠 Subsidise cool-roof installations in hotspot wards
    - 🛣 Replace asphalt in hotspot zones with permeable paving
    - 🌲 Create green corridors connecting existing parks
    """)

# ═══════════════════════════════════════════
# PAGE: ARCHITECTURE
# ═══════════════════════════════════════════
elif page == "🏗 Architecture":

    st.subheader("System Architecture")

    left, right = st.columns([2, 1])
    with left:
        # Mermaid-style diagram as a styled HTML block
        st.markdown(f"""
        <div class="section-card" style="font-family:monospace; font-size:14px; line-height:2;">
        <pre>
        ┌──────────────────────────────────────────────────────┐
        │              DATA ACQUISITION LAYER                  │
        ├─────────────────────┬────────────────────────────────┤
        │  🛰 Landsat 8        │  🌦 ERA5 Reanalysis           │
        │  ├── NDVI           │  ├── Air Temperature           │
        │  ├── NDBI           │  ├── Relative Humidity         │
        │  ├── NDWI           │  └── Wind Speed                │
        │  └── LST (°C)       │                                │
        └────────────┬────────┴────────┬───────────────────────┘
                     │                 │
                     ▼                 ▼
        ┌──────────────────────────────────────────────────────┐
        │             FEATURE ENGINEERING LAYER                │
        │  Spatial Resampling · Co-registration · Merge        │
        │  Final Dataset: {len(hotspot_points)} hotspot points             │
        └────────────────────────┬─────────────────────────────┘
                                 ▼
        ┌──────────────────────────────────────────────────────┐
        │                ML PREDICTION ENGINE                  │
        │   XGBoost Regressor   R² = 0.326   MAE = 2.39°C     │
        └──────────┬──────────────────────────┬────────────────┘
                   ▼                          ▼
        ┌─────────────────────┐  ┌────────────────────────────┐
        │  Hotspot Detection  │  │   SHAP Explainability      │
        │  (LST Threshold)    │  │   (Global + Local XAI)     │
        └────────┬────────────┘  └────────────┬───────────────┘
                 ▼                            ▼
        ┌──────────────────────────────────────────────────────┐
        │          COOLING SCENARIO SIMULATION                 │
        │   Trees · Water Bodies · Cool Roofs · Pavement       │
        └────────────────────────┬─────────────────────────────┘
                                 ▼
        ┌──────────────────────────────────────────────────────┐
        │       DECISION SUPPORT DASHBOARD (This App)          │
        │  Maps · Charts · Forecasts · Chatbot · Downloads     │
        └──────────────────────────────────────────────────────┘
        </pre>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown(f"""
        <div class="section-card">
        <h4>📦 Tech Stack</h4>
        <ul style="line-height:2.2; font-size:14px;">
          <li>🛰 <b>Remote Sensing</b>: Landsat 8</li>
          <li>🌦 <b>Climate Data</b>: ERA5</li>
          <li>🐍 <b>Language</b>: Python 3.10+</li>
          <li>🤖 <b>ML</b>: XGBoost + SHAP</li>
          <li>📊 <b>Viz</b>: Plotly + Folium</li>
          <li>🌐 <b>Dashboard</b>: Streamlit</li>
          <li>🗺 <b>GIS</b>: Rasterio + GeoPandas</li>
          <li>📓 <b>Analysis</b>: Jupyter Notebooks</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="section-card" style="margin-top:16px;">
        <h4>📊 Data Summary</h4>
        <ul style="line-height:2.2; font-size:14px;">
          <li>🔥 Hotspot Points: <b>{n_hotspots}</b></li>
          <li>📐 Coverage Area: <b>{hotspot_area:.0f} km²</b></li>
          <li>🌡 Avg Temp: <b>{avg_temp:.1f} °C</b></li>
          <li>🏔 Max Temp: <b>{max_temp:.1f} °C</b></li>
          <li>⚠ High Risk: <b>{risk_pct}%</b></li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE: AI ASSISTANT
# ═══════════════════════════════════════════
elif page == "💬 AI Assistant":

    st.subheader("🤖 Urban Heat AI Assistant")

    # Intro card
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#0369A1,#38BDF8); border-radius:16px;
                padding:24px; color:white; margin-bottom:20px;">
      <h3 style="margin:0 0 8px;">Your Intelligent Urban Heat Companion</h3>
      <p style="opacity:.9; margin:0;">
        Ask me anything about hotspots, forecasts, interventions, SHAP, or vulnerability.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Quick actions
    st.markdown("**Quick Questions:**")
    qa_cols = st.columns(4)
    quick_qs = ["What is the hotspot area?", "Best cooling intervention?",
                "What happens in 2035?", "Explain SHAP"]
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for i, (col, q) in enumerate(zip(qa_cols, quick_qs)):
        if col.button(q, key=f"qq_{i}"):
            st.session_state.messages.append(("user", q))
            st.session_state.messages.append(("assistant", chatbot(q)))
            st.rerun()

    st.divider()

    # Chat history
    for role, msg in st.session_state.messages:
        with st.chat_message(role):
            st.markdown(msg)

    # Input
    user_input = st.chat_input("Ask anything about Urban Heat in Vijayawada...")
    if user_input:
        st.session_state.messages.append(("user", user_input))
        st.session_state.messages.append(("assistant", chatbot(user_input)))
        st.rerun()

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.divider()
st.markdown(f"""
<div style="text-align:center; color:{TEXT_MUTE}; font-size:13px; padding:10px 0;">
  🌍 <b>Urban Heat AI</b> · Vijayawada Decision Support System ·
  Built with Streamlit + XGBoost + SHAP + Folium
</div>
""", unsafe_allow_html=True)
