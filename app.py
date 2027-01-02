"""Solar Energy Toolkit — preliminary PV system estimator UI."""
import streamlit as st
import plotly.express as px
from solar_calculator import estimate_system
from pv_modules import PV_MODULES

st.set_page_config(page_title="Solar Energy Toolkit", page_icon="☀️", layout="wide")
st.title("☀️ Solar Energy Toolkit")
st.caption("Preliminary engineering estimates for off-grid and hybrid PV systems")

with st.sidebar:
    st.header("System parameters")
    sun_hours = st.number_input("Peak sun hours (h/day)", min_value=0.1, value=5.0, step=0.1)
    voltage = st.selectbox("Battery voltage (V)", [12, 24, 48], index=1)
    autonomy = st.number_input("Battery autonomy (days)", min_value=0.1, value=1.0, step=0.5)
    pv_eff = st.slider("PV system efficiency", 0.10, 1.00, 0.75, 0.01)
    dod = st.slider("Usable battery DoD", 0.10, 1.00, 0.80, 0.01)
    inv_eff = st.slider("Inverter efficiency", 0.10, 1.00, 0.90, 0.01)
    surge = st.number_input("Inverter surge factor", min_value=1.0, value=1.25, step=0.05)
    pf = st.slider("Power factor", 0.10, 1.00, 0.80, 0.01)

st.subheader("PV module catalogue")
module_name = st.selectbox("Select a real PV module model", list(PV_MODULES.keys()))
module = PV_MODULES[module_name]
module_cols = st.columns(4)
module_cols[0].metric("Rated power", f"{module['pmax_w']} W")
module_cols[1].metric("Voc / Vmp", f"{module['voc_v']} / {module['vmp_v']} V")
module_cols[2].metric("Isc / Imp", f"{module['isc_a']} / {module['imp_a']} A")
module_cols[3].metric("Max. series fuse", f"{module['max_series_fuse_a']} A")
st.caption(f"{module['manufacturer']} · {module['model']} · {module['technology']} · STC ratings")
st.markdown(f"[Open manufacturer datasheet]({module['datasheet']})")
st.info("Catalogue values are transcribed from manufacturer datasheets. Confirm the exact model suffix, datasheet revision and module label before design use.")

st.subheader("Daily electrical loads")
default_loads = [
    {"Appliance": "LED lights", "Quantity": 5, "Power (W)": 10, "Hours/day": 5.0},
    {"Appliance": "Laptop", "Quantity": 1, "Power (W)": 65, "Hours/day": 4.0},
    {"Appliance": "Fan", "Quantity": 1, "Power (W)": 50, "Hours/day": 6.0},
]
loads = st.data_editor(default_loads, num_rows="dynamic", use_container_width=True,
                       column_config={
                           "Quantity": st.column_config.NumberColumn(min_value=0, step=1),
                           "Power (W)": st.column_config.NumberColumn(min_value=0),
                           "Hours/day": st.column_config.NumberColumn(min_value=0, max_value=24),
                       })
try:
    appliances = []
    chart_rows = []
    for item in loads:
        name = str(item["Appliance"])
        watts = float(item["Quantity"]) * float(item["Power (W)"])
        hours = float(item["Hours/day"])
        appliances.append((name, watts, hours))
        chart_rows.append({"Appliance": name, "Daily energy (Wh)": watts * hours})
    result = estimate_system(appliances, sun_hours, float(voltage), autonomy,
                             pv_eff, dod, inv_eff, surge, pf)
    st.divider()
    st.subheader("System sizing results")
    cols = st.columns(3)
    cols[0].metric("Daily energy", f"{result.daily_load_wh:,.0f} Wh/day")
    cols[1].metric("Monthly energy", f"{result.monthly_load_kwh:,.1f} kWh")
    cols[2].metric("PV array estimate", f"{result.pv_array_w:,.0f} W")
    cols = st.columns(3)
    cols[0].metric("Battery capacity", f"{result.battery_ah:,.0f} Ah @ {voltage} V")
    cols[1].metric("Inverter estimate", f"{result.inverter_va:,.0f} VA")
    cols[2].metric("MPPT output current", f"{result.controller_output_a:,.1f} A")
    st.subheader("Daily load profile")
    st.plotly_chart(px.bar(chart_rows, x="Appliance", y="Daily energy (Wh)",
                           title="Estimated daily energy by appliance"),
                    use_container_width=True)
except (ValueError, TypeError, KeyError) as exc:
    st.error(f"Please check the load entries and system parameters: {exc}")

with st.expander("Calculation assumptions"):
    st.write("Results use the project's existing calculation functions. They are preliminary estimates and do not verify PV string voltage/current windows, module temperature limits, battery charge limits, cable ampacity, protection, grounding, or local electrical codes.")

st.warning("Engineering notice: This tool is not a certified design. Verify all equipment datasheets, site conditions, protection and wiring requirements before installation.")
