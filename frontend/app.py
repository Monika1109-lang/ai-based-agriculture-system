import streamlit as st
import requests
import random
import pandas as pd
import altair as alt

# --- Simple page navigation using session_state ---
if "page" not in st.session_state:
    st.session_state.page = "home"  # default page
if "tips_seed" not in st.session_state:
    st.session_state.tips_seed = 0
if "nav" not in st.session_state:
    st.session_state.nav = "Home"

def go_home():
    st.session_state.page = "home"

def go_prediction():
    st.session_state.page = "prediction"


def go_recommendation():
    st.session_state.page = "recommendation"


# Convenience setters for sidebar nav labels
def set_nav(label: str) -> None:
    st.session_state.nav = label


st.set_page_config(
    page_title="Smart Agriculture DSS",
    page_icon="🌱",
    layout="wide",
)

THEME_CSS = """
<style>
.agri-header { color: #1b5e20; background: linear-gradient(90deg,#e8f5e9,#f1f8e9); padding: 14px 18px; border-radius: 10px; border: 1px solid #c8e6c9; }
.agri-subtle { color: #33691e; }
.agri-button > button { background-color: #2e7d32 !important; color: #ffffff !important; border-radius: 8px !important; }
.agri-secondary > button { background-color: #8d6e63 !important; color: #ffffff !important; border-radius: 8px !important; }
</style>
"""
st.markdown(THEME_CSS, unsafe_allow_html=True)

def render_header():
    st.markdown("<div class='agri-header'><h2>🌱 Smart Agriculture Decision Support System</h2><p class='agri-subtle'>Green insights for sustainable yields</p></div>", unsafe_allow_html=True)
    st.divider()

def render_sidebar():
    st.sidebar.header("Navigation")
    st.session_state.nav = st.sidebar.radio("Go to", ["Home", "Prediction Analysis", "Sustainable Recommendations", "Soil Health Dashboard", "Profitability Estimator", "Fertilizer Planner", "Compare Crops"], index=["Home", "Prediction Analysis", "Sustainable Recommendations", "Soil Health Dashboard", "Profitability Estimator", "Fertilizer Planner", "Compare Crops"].index(st.session_state.nav) if st.session_state.nav in ["Home", "Prediction Analysis", "Sustainable Recommendations", "Soil Health Dashboard", "Profitability Estimator", "Fertilizer Planner", "Compare Crops"] else 0)
    st.sidebar.header("Quick Tips")
    tips = [
        "💧 Save Water",
        "🌿 Rotate Crops",
        "☀️ Use Solar Pumps",
        "🪱 Add Organic Matter",
        "🛡️ Integrated Pest Management",
    ]
    random.Random(st.session_state.tips_seed).shuffle(tips)
    for t in tips[:4]:
        st.sidebar.write(t)

def render_home_page():
    render_header()
    render_sidebar()
    st.subheader("🏠 Home")
    st.write("Predict crop yield with a clean, minimal, and sustainable interface.")
    cols = st.columns([1,1,6])
    with cols[0]:
        st.button("Go to Prediction Analysis ➜", on_click=go_prediction)
    st.divider()


def render_prediction_page():
    render_header()
    render_sidebar()
    st.subheader("📈 Prediction Analysis")
    with st.form("prediction_form", clear_on_submit=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            rainfall = st.number_input("🌦️ Rainfall (mm)", min_value=0, max_value=2000, value=500)
            soil_type = st.selectbox("🧪 Soil Type", ["Sandy", "Loamy", "Clay", "Silty"], index=1)
            pesticide_usage = st.number_input("🧴 Pesticide Usage (liters/ha)", min_value=0, max_value=1000, value=10)
        with c2:
            fertilizer_used = st.number_input("🧪 Fertilizer Used (kg/ha)", min_value=0, max_value=2000, value=120)
            crop_type = st.selectbox("🌾 Crop Type", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"], index=0)
            irrigation_frequency = st.number_input("🚿 Irrigation Frequency (times/month)", min_value=0, max_value=60, value=8)
        with c3:
            temperature = st.number_input("🌡️ Temperature (°C)", min_value=0, max_value=60, value=25)

        submitted = st.form_submit_button("Predict Yield")

    cols = st.columns([1, 1])
    if submitted:
        payload = {
            "rainfall": rainfall,
            "fertilizer_used": fertilizer_used,
            "temperature": temperature,
            "soil_type": soil_type,
            "crop_type": crop_type,
            "pesticide_usage": pesticide_usage,
            "irrigation_frequency": irrigation_frequency,
        }
        try:
            resp = requests.post("http://127.0.0.1:5000/predict/", json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            # Expecting backend to return { "predicted_yield": <value> }
            if isinstance(data, dict) and "predicted_yield" in data:
                predicted = data["predicted_yield"]
                st.metric(label="Predicted Yield (tons/ha)", value=str(predicted))
                try:
                    val = float(predicted)
                    pct = max(0, min(100, int((val / 10.0) * 100)))
                except Exception:
                    pct = 50
                st.progress(pct/100)
                # Save context for recommendation page
                st.session_state.last_input = payload
                st.session_state.last_prediction = data.get("predicted_yield")
                st.button("View Sustainable Recommendations", on_click=lambda: set_nav("Sustainable Recommendations"))
            else:
                st.warning("Got an unexpected response from the server.")
        except Exception:
            st.error("Could not get prediction. Ensure backend is running at 127.0.0.1:5000.")

    with cols[1]:
        st.button("Back to Home", on_click=lambda: set_nav("Home"))
        # If user wants to skip ahead
        st.button("Next → Recommendations", on_click=lambda: set_nav("Sustainable Recommendations"))


# --- Recommendation page ---
def go_recommendation():
    st.session_state.page = "recommendation"


def render_recommendation_page():
    render_header()
    render_sidebar()
    st.subheader("🌱 Sustainable Farming Recommendations")
    cols = st.columns([1, 1])

    # Use saved inputs from the prediction page
    input_data = st.session_state.get("last_input", {})

    with cols[0]:
        if not input_data:
            st.warning("No input data found. Please run a prediction first.")
        else:
            try:
                resp = requests.post("http://127.0.0.1:5000/recommend/", json=input_data, timeout=10)
                resp.raise_for_status()
                rec_data = resp.json()
                recs = rec_data.get("recommendations", []) if isinstance(rec_data, dict) else []
                if recs:
                    st.success("Top sustainable recommendations:")
                    icons = ["🌿", "🌾", "💧", "🪱", "🛡️", "🌞", "🧪", "🚿"]
                    for i, rec in enumerate(recs):
                        icon = icons[i % len(icons)]
                        with st.expander(f"{icon} Recommendation #{i+1}", expanded=(i == 0)):
                            st.write(rec)
                else:
                    st.info("No recommendations received from the server.")
            except Exception:
                st.error("Could not fetch recommendations. Ensure backend /recommend/ is running.")

    with cols[1]:
        st.button("← Back to Prediction", on_click=lambda: set_nav("Prediction Analysis"))
        st.button("Next → Soil Dashboard", on_click=lambda: set_nav("Soil Health Dashboard"))
        if st.button("Get New Tips 🔄"):
            st.session_state.tips_seed += 1
            st.rerun()


def render_soil_dashboard():
    render_header()
    render_sidebar()
    st.subheader("🧪 Soil Health Dashboard")
    st.write("Visualize key soil metrics and actionable suggestions.")
    # Use either last input or sample defaults
    data = st.session_state.get("last_input", {}) or {
        "N": 0.25, "P": 0.20, "K": 0.35
    }
    n = float(data.get("N", 0.25))
    p = float(data.get("P", 0.2))
    k = float(data.get("K", 0.35))
    chart_df = pd.DataFrame({
        "Nutrient": ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)"],
        "Level": [n, p, k],
    })
    # Derive a simple status for color-coding
    def status(val: float) -> str:
        if val < 0.2:
            return "Low"
        if val < 0.3:
            return "Moderate"
        return "Optimal"
    chart_df["Status"] = chart_df["Level"].apply(status)

    color_scale = alt.Scale(
        domain=["Low", "Moderate", "Optimal"],
        range=["#e53935", "#fdd835", "#43a047"],  # red, yellow, green
    )
    chart = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=alt.X("Nutrient:N", title="Nutrient"),
            y=alt.Y("Level:Q", title="Level (normalized)"),
            color=alt.Color("Status:N", scale=color_scale, legend=alt.Legend(title="Status")),
            tooltip=["Nutrient", alt.Tooltip("Level:Q", format=".2f"), "Status"],
        )
        .properties(height=280)
    )
    st.altair_chart(chart, use_container_width=True)
    st.divider()
    tips = []
    if n < 0.2:
        tips.append("Increase N via legumes/compost.")
    if p < 0.2:
        tips.append("Add rock phosphate or compost.")
    if k < 0.3:
        tips.append("Apply potash and maintain organic matter.")
    if not tips:
        tips = ["Soil balance looks good. Maintain crop rotation and residue mulch."]
    for t in tips:
        st.success(t)
    st.divider()
    ncols = st.columns([1,1,6])
    with ncols[0]:
        st.button("← Back to Recommendations", on_click=lambda: set_nav("Sustainable Recommendations"))
    with ncols[1]:
        st.button("Back to Prediction", on_click=lambda: set_nav("Prediction Analysis"))


def render_compare_crops():
    render_header()
    render_sidebar()
    st.subheader("🌾 Compare Crops")
    st.write("Compare predicted yield and sustainability indicators for two crops side-by-side.")
    with st.form("compare_form"):
        c1, c2 = st.columns(2)
        with c1:
            crop_a = st.selectbox("Crop A", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"], index=0)
            rain_a = st.number_input("🌦️ Rainfall A (mm)", 0, 2000, 500)
            fert_a = st.number_input("🧪 Fertilizer A (kg/ha)", 0, 2000, 120)
            temp_a = st.number_input("🌡️ Temperature A (°C)", 0, 60, 25)
        with c2:
            crop_b = st.selectbox("Crop B", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"], index=1)
            rain_b = st.number_input("🌦️ Rainfall B (mm)", 0, 2000, 500)
            fert_b = st.number_input("🧪 Fertilizer B (kg/ha)", 0, 2000, 120)
            temp_b = st.number_input("🌡️ Temperature B (°C)", 0, 60, 25)
        submit = st.form_submit_button("Compare")
    if submit:
        def predict(payload):
            try:
                r = requests.post("http://127.0.0.1:5000/predict/", json=payload, timeout=10)
                r.raise_for_status()
                return r.json().get("predicted_yield")
            except Exception:
                return None
        payload_a = {"crop_type": crop_a, "rainfall": rain_a, "fertilizer_used": fert_a, "temperature": temp_a}
        payload_b = {"crop_type": crop_b, "rainfall": rain_b, "fertilizer_used": fert_b, "temperature": temp_b}
        ya = predict(payload_a)
        yb = predict(payload_b)
        col1, col2 = st.columns(2)
        col1.metric("Yield A (tons/ha)", value=str(ya) if ya is not None else "-")
        col2.metric("Yield B (tons/ha)", value=str(yb) if yb is not None else "-")



# --- Router ---
if st.session_state.nav == "Home":
    st.session_state.page = "home"
    render_home_page()
elif st.session_state.nav == "Prediction Analysis":
    st.session_state.page = "prediction"
    render_prediction_page()
elif st.session_state.nav == "Sustainable Recommendations":
    st.session_state.page = "recommendation"
    render_recommendation_page()
elif st.session_state.nav == "Soil Health Dashboard":
    render_soil_dashboard()
elif st.session_state.nav == "Profitability Estimator":
    # Inline small page for profitability
    render_header()
    render_sidebar()
    st.subheader("💰 Profitability Estimator")
    with st.form("profit_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            crop = st.selectbox("🌾 Crop", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"], index=0)
            area = st.number_input("📏 Area (acres)", min_value=0.5, max_value=1000.0, value=1.0, step=0.5)
        with c2:
            rain = st.number_input("🌦️ Rainfall (mm)", 0, 2000, 500)
            fert = st.number_input("🧪 Fertilizer Used (kg/ha)", 0, 2000, 120)
        with c3:
            temp = st.number_input("🌡️ Temperature (°C)", 0, 60, 25)
        submit = st.form_submit_button("Estimate Profit")
    if submit:
        payload = {"crop_type": crop, "area_acres": area, "rainfall": rain, "fertilizer_used": fert, "temperature": temp}
        try:
            r = requests.post("http://127.0.0.1:5000/profitability/", json=payload, timeout=10)
            r.raise_for_status()
            res = r.json()
            c1, c2, c3 = st.columns(3)
            c1.metric("Yield (tons/acre)", value=str(res.get("predicted_yield_per_acre")))
            c2.metric("Price ($/ton)", value=str(res.get("price_per_ton")))
            c3.metric("Profit ($/acre)", value=str(res.get("profit_per_acre")))
            st.progress(min(1.0, max(0.0, float(res.get("profit_per_acre", 0)) / 300.0)))
        except Exception:
            st.error("Could not estimate profitability. Ensure backend endpoint is running.")
elif st.session_state.nav == "Fertilizer Planner":
    render_header()
    render_sidebar()
    st.subheader("🧪 Fertilizer Optimization Planner")
    with st.form("fert_plan_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            soil = st.selectbox("🧪 Soil Type", ["Sandy", "Loamy", "Clay", "Silty"], index=1)
            crop = st.selectbox("🌾 Crop Type", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane"], index=0)
        with c2:
            n = st.number_input("N (normalized 0-1)", min_value=0.0, max_value=1.0, value=0.25)
            p = st.number_input("P (normalized 0-1)", min_value=0.0, max_value=1.0, value=0.20)
        with c3:
            k = st.number_input("K (normalized 0-1)", min_value=0.0, max_value=1.0, value=0.35)
        submit = st.form_submit_button("Generate Plan")
    if submit:
        payload = {"soil_type": soil, "crop_type": crop, "N": n, "P": p, "K": k}
        try:
            r = requests.post("http://127.0.0.1:5000/fertilizer-plan/", json=payload, timeout=10)
            r.raise_for_status()
            res = r.json()
            plan = res.get("npk_kg_per_acre", {})
            actions = res.get("actions", [])
            col1, col2, col3 = st.columns(3)
            col1.metric("N (kg/acre)", value=str(plan.get("N", 0)))
            col2.metric("P (kg/acre)", value=str(plan.get("P", 0)))
            col3.metric("K (kg/acre)", value=str(plan.get("K", 0)))
            st.divider()
            for i, a in enumerate(actions):
                with st.expander(f"🌿 Action {i+1}", expanded=(i == 0)):
                    st.write(a)
        except Exception:
            st.error("Could not generate fertilizer plan. Ensure backend endpoint is running.")
elif st.session_state.nav == "Compare Crops":
    render_compare_crops()
else:
    render_home_page()
