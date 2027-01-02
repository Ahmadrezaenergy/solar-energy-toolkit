"""Solar Energy Toolkit — preliminary PV system estimator UI."""
import json

from io import BytesIO
from html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def build_pdf_report(report_data):
    """Create a concise preliminary PV design report as a PDF in memory."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
        topMargin=16*mm, bottomMargin=16*mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER, textColor=colors.HexColor("#17365D")))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=colors.HexColor("#17365D"), spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11))
    story = [
        Paragraph("Solar Energy Toolkit", styles["ReportTitle"]),
        Paragraph("Preliminary PV System Design Report", styles["Heading2"]),
        Paragraph("Generated from user-entered loads, system assumptions and selected module data.", styles["SmallNote"]),
        Spacer(1, 8),
        Paragraph("1. System sizing summary", styles["Section"]),
    ]
    summary_rows = [["Parameter", "Estimated value"]] + [
        ["Daily energy consumption", f"{report_data['daily_wh']:,.1f} Wh/day"],
        ["Monthly energy consumption", f"{report_data['monthly_kwh']:,.2f} kWh/month"],
        ["PV array estimate", f"{report_data['pv_w']:,.1f} W"],
        ["Battery capacity estimate", f"{report_data['battery_ah']:,.1f} Ah at {report_data['battery_v']} V"],
        ["Inverter estimate", f"{report_data['inverter_va']:,.1f} VA"],
        ["MPPT output current estimate", f"{report_data['controller_a']:,.2f} A"],
    ]
    story.append(Table(summary_rows, colWidths=[85*mm, 85*mm], style=TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#B7C9D6")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("PADDING", (0,0), (-1,-1), 6),
    ])))
    story += [Paragraph("2. Electrical loads", styles["Section"])]
    load_rows = [["Appliance", "Quantity", "Unit power (W)", "Hours/day", "Energy (Wh/day)"]]
    for item in report_data["loads"]:
        load_rows.append([
            Paragraph(escape(str(item["Appliance"])), styles["BodyText"]),
            str(item["Quantity"]), f"{float(item['Power (W)']):,.1f}",
            f"{float(item['Hours/day']):,.1f}",
            f"{float(item['Quantity'])*float(item['Power (W)'])*float(item['Hours/day']):,.1f}",
        ])
    story.append(Table(load_rows, repeatRows=1, colWidths=[47*mm, 20*mm, 30*mm, 25*mm, 48*mm], style=TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#B7C9D6")),
        ("FONTSIZE", (0,0), (-1,-1), 8), ("PADDING", (0,0), (-1,-1), 5),
    ])))
    module = report_data["module"]
    story += [Paragraph("3. Selected PV module", styles["Section"])]
    module_rows = [["Manufacturer / model", f"{module.get('manufacturer','')} {module.get('model','')}"],
        ["Rated power", f"{module['pmax_w']} W"], ["Vmp / Imp", f"{module['vmp_v']} V / {module['imp_a']} A"],
        ["Voc / Isc", f"{module['voc_v']} V / {module['isc_a']} A"],
        ["Maximum system voltage", f"{module['max_system_voltage_v']} V"],
        ["Thermal rating", f"{module.get('thermal_rating_type','')} {module.get('thermal_rating_c','')} ± {module.get('thermal_rating_tolerance_c','')} °C"]]
    story.append(Table(module_rows, colWidths=[65*mm, 105*mm], style=TableStyle([
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#B7C9D6")),
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#F1F5F9")),
        ("PADDING", (0,0), (-1,-1), 5), ("FONTSIZE", (0,0), (-1,-1), 8),
    ])))
    pv = report_data.get("string_result")
    if pv:
        story += [Paragraph("4. PV string and array calculation", styles["Section"])]
        pv_rows = [["Parameter", "Calculated value"],
            ["Modules in series × parallel strings", f"{pv['series_modules']} × {pv['parallel_strings']}"],
            ["Total modules / array power", f"{pv['total_modules']} / {pv['array_power_w']:,.1f} W"],
            ["String Vmp / STC Voc", f"{pv['string_vmp_v']:,.2f} V / {pv['string_voc_stc_v']:,.2f} V"],
            ["Array Imp / Isc", f"{pv['array_imp_a']:,.2f} A / {pv['array_isc_a']:,.2f} A"],
            ["Cold-corrected string Voc", f"{pv['voc_cold_v']:,.2f} V"]]
        if pv["vmp_temp_check_available"]:
            pv_rows.append(["Hot-corrected string Vmp", f"{pv['vmp_hot_v']:,.2f} V"])
        story.append(Table(pv_rows, colWidths=[85*mm, 85*mm], style=TableStyle([
            ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#B7C9D6")),
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("PADDING", (0,0), (-1,-1), 5),
        ])))
    story += [
        Paragraph("Design assumptions", styles["Section"]),
        Paragraph(
            f"Peak sun hours: {report_data['sun_hours']} h/day; PV system efficiency: {report_data['pv_eff']}; "
            f"battery autonomy: {report_data['autonomy']} day(s); usable battery DoD: {report_data['dod']}; "
            f"inverter efficiency: {report_data['inv_eff']}.",
            styles["SmallNote"]
        ),
        Spacer(1, 8),
        Paragraph(
            "<b>Important engineering notice:</b> This document contains preliminary estimates only. "
            "It is not a certified electrical design or safety approval. Verify exact manufacturer datasheets, "
            "site conditions, temperature extremes, MPPT operating limits, cable ampacity and voltage drop, "
            "protective devices, battery charge limits, grounding, installation method and applicable local codes "
            "before procurement or installation.",
            styles["SmallNote"]
        ),
    ]
    doc.build(story)
    return buffer.getvalue()

import streamlit as st
import plotly.express as px
from solar_calculator import estimate_system
from pv_modules import PV_MODULES, validate_custom_module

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
CUSTOM_OPTION = "➕ Add a custom module"

# Keep user-defined profiles in the current Streamlit session.
if "custom_pv_modules" not in st.session_state:
    st.session_state["custom_pv_modules"] = {}
    if "custom_pv_module" in st.session_state:
        legacy = st.session_state["custom_pv_module"]
        legacy_key = f"{legacy.get('manufacturer', 'Custom')} — {legacy.get('model', 'User module')}"
        st.session_state["custom_pv_modules"][legacy_key] = legacy

def add_module_profile(profile):
    validate_custom_module(profile)
    label = f"{profile.get('manufacturer', 'Custom')} — {profile.get('model', 'User module')}"
    base_label = label
    suffix = 2
    while label in st.session_state["custom_pv_modules"] and st.session_state["custom_pv_modules"][label] != profile:
        label = f"{base_label} ({suffix})"
        suffix += 1
    st.session_state["custom_pv_modules"][label] = profile
    return label

with st.expander("Custom module library — import / export"):
    st.caption("Build a reusable library of module profiles. Profiles stay in this app session; export the library to keep a backup.")
    uploaded_profile = st.file_uploader("Import module profile or library (.json)", type=["json"], key="custom_module_json_upload")
    if uploaded_profile is not None:
        try:
            imported_data = json.loads(uploaded_profile.getvalue().decode("utf-8"))
            if isinstance(imported_data, dict) and "modules" in imported_data:
                imported_profiles = imported_data["modules"]
            elif isinstance(imported_data, list):
                imported_profiles = imported_data
            elif isinstance(imported_data, dict):
                imported_profiles = [imported_data]
            else:
                raise ValueError("JSON must contain a module object, a list of modules, or a 'modules' list.")
            if not isinstance(imported_profiles, list) or not imported_profiles:
                raise ValueError("The JSON library contains no module profiles.")
            imported_count = 0
            for profile in imported_profiles:
                if not isinstance(profile, dict):
                    raise ValueError("Every module profile must be a JSON object.")
                add_module_profile(profile)
                imported_count += 1
            st.success(f"Imported and validated {imported_count} module profile(s).")
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            st.error(f"Could not import module library: {exc}")
    if st.session_state["custom_pv_modules"]:
        export_data = {
            "format": "solar-energy-toolkit-module-library",
            "version": 1,
            "modules": list(st.session_state["custom_pv_modules"].values()),
        }
        st.download_button(
            "Export all custom modules as JSON",
            data=json.dumps(export_data, indent=2, ensure_ascii=False),
            file_name="solar_pv_module_library.json",
            mime="application/json",
        )
        st.caption(f"{len(st.session_state['custom_pv_modules'])} custom module profile(s) in this session.")
    else:
        st.info("No custom profiles yet. Add a module below or import a JSON library.")

module_options = [*PV_MODULES.keys(), *st.session_state["custom_pv_modules"].keys(), CUSTOM_OPTION]
module_name = st.selectbox("Select a PV module model", module_options, key="pv_module_selector")

if module_name == CUSTOM_OPTION:
    st.markdown("**Enter the electrical ratings exactly as printed on the manufacturer datasheet.**")
    with st.form("custom_pv_module_form"):
        left, right = st.columns(2)
        with left:
            custom_manufacturer = st.text_input("Manufacturer", value="Custom")
            custom_model = st.text_input("Model name / number")
            custom_technology = st.text_input("Cell technology", value="Not specified")
            custom_pmax = st.number_input("Rated power Pmax (W)", min_value=1.0, value=500.0)
            custom_vmp = st.number_input("Vmp (V)", min_value=0.1, value=40.0)
            custom_imp = st.number_input("Imp (A)", min_value=0.1, value=12.5)
            custom_voc = st.number_input("Voc (V)", min_value=0.1, value=49.0)
        with right:
            custom_isc = st.number_input("Isc (A)", min_value=0.1, value=13.2)
            custom_fuse = st.number_input("Maximum series fuse (A)", min_value=0.1, value=25.0)
            custom_system_voltage = st.number_input("Maximum system voltage (V)", min_value=1.0, value=1500.0)
            custom_thermal_type = st.selectbox("Thermal rating type", ["NOCT", "NMOT"])
            custom_thermal = st.number_input("NOCT / NMOT (°C)", min_value=20.0, max_value=60.0, value=45.0)
            custom_tolerance = st.number_input("Thermal rating tolerance (°C)", min_value=0.0, max_value=10.0, value=2.0)
            custom_voc_coeff = st.number_input("Voc temperature coefficient (%/°C)", min_value=-2.0, max_value=1.0, value=-0.25, step=0.01)
        custom_vmp_known = st.checkbox("Datasheet publishes Vmp temperature coefficient")
        custom_vmp_coeff = st.number_input("Vmp temperature coefficient (%/°C)", min_value=-2.0, max_value=1.0, value=-0.30, step=0.01) if custom_vmp_known else None
        custom_datasheet = st.text_input("Datasheet URL (optional)")
        submitted = st.form_submit_button("Save module to my library")
    if submitted:
        try:
            custom_module = {
                "manufacturer": custom_manufacturer.strip() or "Custom",
                "model": custom_model.strip() or "User-defined module",
                "technology": custom_technology.strip() or "Not specified",
                "pmax_w": custom_pmax, "vmp_v": custom_vmp, "imp_a": custom_imp,
                "voc_v": custom_voc, "isc_a": custom_isc,
                "max_series_fuse_a": custom_fuse, "max_system_voltage_v": custom_system_voltage,
                "temp_coeff_voc_pct_c": custom_voc_coeff, "temp_coeff_pmax_pct_c": None,
                "temp_coeff_isc_pct_c": None, "temp_coeff_vmp_pct_c": custom_vmp_coeff,
                "thermal_rating_c": custom_thermal, "thermal_rating_type": custom_thermal_type,
                "thermal_rating_tolerance_c": custom_tolerance,
                "datasheet": custom_datasheet.strip() or None,
                "source_note": "User-entered values; verify against the exact manufacturer datasheet.",
            }
            saved_label = add_module_profile(custom_module)
            st.session_state["custom_pv_module"] = custom_module
            st.success(f"Saved: {saved_label}. Select it from the module list to use it.")
        except ValueError as exc:
            st.error(f"Invalid module data: {exc}")
    st.info("After saving, select the new profile from the module list above.")
    st.stop()
elif module_name in st.session_state["custom_pv_modules"]:
    module = st.session_state["custom_pv_modules"][module_name]
    st.caption("Using a user-defined module profile from the current session library.")
else:
    module = PV_MODULES[module_name]
module_cols = st.columns(4)
module_cols[0].metric("Rated power", f"{module['pmax_w']} W")
module_cols[1].metric("Voc / Vmp", f"{module['voc_v']} / {module['vmp_v']} V")
module_cols[2].metric("Isc / Imp", f"{module['isc_a']} / {module['imp_a']} A")
module_cols[3].metric("Max. series fuse", f"{module['max_series_fuse_a']} A")
st.caption(f"{module['manufacturer']} · {module['model']} · {module['technology']} · STC ratings")
thermal_type = module.get("thermal_rating_type", "NMOT")
thermal_rating = module.get("thermal_rating_c", module.get("nmot_c"))
thermal_tolerance = module.get("thermal_rating_tolerance_c", 3.0)
st.caption(f"Thermal rating: {thermal_type} {thermal_rating:.1f} ± {thermal_tolerance:.1f} °C")
if module.get("datasheet"):
    st.markdown(f"[Open manufacturer datasheet]({module['datasheet']})")
else:
    st.caption("No datasheet URL supplied for this custom module.")
st.info("Catalogue values are transcribed from manufacturer datasheets. Confirm the exact model suffix, datasheet revision and module label before design use.")


st.divider()
st.subheader("PV string & array calculator")
st.caption("Enter site ambient temperatures and solar irradiance. The app estimates PV cell temperature using the selected module's NOCT or NMOT rating.")
from pv_string_calculator import calculate_pv_strings, estimate_cell_temperature_range

string_cols = st.columns(2)
with string_cols[0]:
    series_count = st.number_input("Modules in series per string", min_value=1, value=8, step=1)
    parallel_count = st.number_input("Parallel strings", min_value=1, value=2, step=1)
with string_cols[1]:
    mppt_min = st.number_input("MPPT minimum voltage (V)", min_value=1.0, value=150.0, step=5.0)
    mppt_max = st.number_input("MPPT maximum voltage (V)", min_value=1.0, value=500.0, step=5.0)
    max_pv_voltage = st.number_input("Maximum PV open-circuit input voltage (V)", min_value=1.0, value=600.0, step=10.0)
    max_mppt_current = st.number_input("Maximum MPPT input current (A)", min_value=0.1, value=30.0, step=1.0)
    cold_ambient_temp = st.number_input("Minimum design ambient temperature (°C)", min_value=-60.0, max_value=80.0, value=-10.0, step=1.0)
    cold_irradiance = st.number_input("Irradiance for cold-voltage case (W/m²)", min_value=0.0, max_value=1500.0, value=0.0, step=50.0)
    hot_ambient_temp = st.number_input("Maximum design ambient temperature (°C)", min_value=-60.0, max_value=80.0, value=40.0, step=1.0)
    hot_irradiance = st.number_input("Irradiance for hot-voltage case (W/m²)", min_value=0.0, max_value=1500.0, value=1000.0, step=50.0)
    has_vmp_coefficient = st.checkbox("I have the Vmp temperature coefficient from this exact module datasheet")
    vmp_temp_coeff = st.number_input("Vmp temperature coefficient (%/°C)", value=-0.30, step=0.01, format="%.3f") if has_vmp_coefficient else None

string_result = None  # Used by the PDF report
try:
    cold_temp_low, cold_temp_high = estimate_cell_temperature_range(
        cold_ambient_temp, cold_irradiance, thermal_rating, thermal_tolerance
    )
    hot_temp_low, hot_temp_high = estimate_cell_temperature_range(
        hot_ambient_temp, hot_irradiance, thermal_rating, thermal_tolerance
    )
    # Lowest cold-case temperature maximizes Voc; highest hot-case temperature
    # is the conservative end for the hot Vmp estimate.
    cold_cell_temp = cold_temp_low
    hot_cell_temp = hot_temp_high
    st.info(
        f"Estimated cell-temperature ranges ({thermal_type} {thermal_rating:.1f} ± {thermal_tolerance:.1f} °C): "
        f"cold case {cold_temp_low:.1f}–{cold_temp_high:.1f} °C · "
        f"hot case {hot_temp_low:.1f}–{hot_temp_high:.1f} °C. "
        "Calculations use the conservative end of each range."
    )
    string_result = calculate_pv_strings(
        module, int(series_count), int(parallel_count),
        mppt_min, mppt_max, max_pv_voltage, max_mppt_current,
        cold_cell_temp, hot_cell_temp, vmp_temp_coeff
    )
    st.markdown("**Calculated array values (STC)**")
    string_metrics = st.columns(4)
    string_metrics[0].metric("Total modules", str(string_result["total_modules"]))
    string_metrics[1].metric("Array power", f'{string_result["array_power_w"]:,.0f} W')
    string_metrics[2].metric("String Vmp", f'{string_result["string_vmp_v"]:,.1f} V')
    string_metrics[3].metric("String Voc", f'{string_result["string_voc_stc_v"]:,.1f} V')
    current_metrics = st.columns(2)
    current_metrics[0].metric("Array Imp", f'{string_result["array_imp_a"]:,.2f} A')
    current_metrics[1].metric("Array Isc (STC)", f'{string_result["array_isc_a"]:,.2f} A')
    checks = [
        ("String Vmp within MPPT window at STC", string_result["mppt_vmp_in_range_stc"]),
        ("Cold-corrected Voc below controller maximum", string_result["voc_below_controller_limit_cold"]),
        ("Cold-corrected Voc below module system-voltage rating", string_result["voc_below_module_limit_cold"]),
        ("Array Imp below entered MPPT input-current limit", string_result["imp_below_controller_limit"]),
    ]
    st.metric("Cold-corrected string Voc", "{:,.1f} V".format(string_result["voc_cold_v"]))
    if string_result["vmp_temp_check_available"]:
        st.metric("Hot-corrected string Vmp", "{:,.1f} V".format(string_result["vmp_hot_v"]))
        checks.extend([
            ("Hot-corrected Vmp above MPPT minimum", string_result["mppt_vmp_hot_above_min"]),
            ("Cold-corrected Vmp below MPPT maximum", string_result["mppt_vmp_cold_below_max"]),
        ])
    else:
        st.warning("The current manufacturer datasheets do not publish a Vmp temperature coefficient. Hot-weather Vmp cannot be verified until the exact coefficient is entered from the matching datasheet. Do not use an assumed value.")
    for label, passed in checks:
        if passed:
            st.success(f"PASS — {label}")
        else:
            st.error(f"CHECK REQUIRED — {label}")
    st.warning("Cell temperature is estimated with a simplified NOCT/NMOT method (reference: 800 W/m², 20 °C ambient, 1 m/s wind). NOCT and NMOT are distinct ratings; this calculation uses the selected module's published rating and tolerance. Actual temperature also depends on mounting, wind and rear ventilation. This is not a safety approval.")
except ValueError as exc:
    st.error(f"PV string input error: {exc}")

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

    report_payload = {
        "daily_wh": result.daily_load_wh,
        "monthly_kwh": result.monthly_load_kwh,
        "pv_w": result.pv_array_w,
        "battery_ah": result.battery_ah,
        "battery_v": voltage,
        "inverter_va": result.inverter_va,
        "controller_a": result.controller_output_a,
        "loads": loads,
        "module": module,
        "string_result": string_result,
        "sun_hours": sun_hours,
        "pv_eff": pv_eff,
        "autonomy": autonomy,
        "dod": dod,
        "inv_eff": inv_eff,
    }
    pdf_bytes = build_pdf_report(report_payload)
    st.download_button(
        "📄 Download preliminary design report (PDF)",
        data=pdf_bytes,
        file_name="solar_energy_system_report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
except (ValueError, TypeError, KeyError) as exc:
    st.error(f"Please check the load entries and system parameters: {exc}")

with st.expander("Calculation assumptions"):
    st.write("Results use the project's existing calculation functions. They are preliminary estimates and do not verify PV string voltage/current windows, module temperature limits, battery charge limits, cable ampacity, protection, grounding, or local electrical codes.")

st.warning("Engineering notice: This tool is not a certified design. Verify all equipment datasheets, site conditions, protection and wiring requirements before installation.")
