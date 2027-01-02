"""Solar Energy Toolkit — preliminary PV system estimator UI."""
import json
from project_workspace import empty_workspace, add_revision, validate_workspace, merge_workspaces, list_revisions, WORKSPACE_FORMAT, WORKSPACE_VERSION
from pdf_report import build_pdf_report

import streamlit as st
import plotly.express as px
from solar_calculator import estimate_system
from pv_modules import PV_MODULES, validate_custom_module

st.set_page_config(page_title="Solar Energy Toolkit", page_icon="☀️", layout="wide")

# Apply a selected workspace revision before Streamlit creates the input widgets.
if "project_workspace" not in st.session_state:
    st.session_state["project_workspace"] = empty_workspace()
if st.session_state.pop("reset_workspace_revision_selector", False):
    st.session_state.pop("workspace_revision_selector", None)
if "pending_project_restore" in st.session_state:
    _restore = st.session_state.pop("pending_project_restore")
    for _key, _value in _restore.get("widget_state", {}).items():
        if _key in ["sun_hours","voltage","autonomy","pv_eff","dod","inv_eff","surge","pf","pv_module_selector","series_count","parallel_count","mppt_min","mppt_max","max_pv_voltage","max_mppt_current","cold_ambient_temp","cold_irradiance","hot_ambient_temp","hot_irradiance","has_vmp_coefficient","vmp_temp_coeff","project_name","project_id","client_name","project_revision","project_location","designer_name","design_stage","project_notes","battery_unit_voltage","battery_unit_capacity","battery_chemistry","max_charge_c_rate","max_discharge_c_rate","battery_cable_length_m","cable_voltage_drop_limit","derated_cable_ampacity","cable_design_factor","selected_fuse_rating","system_max_dc_voltage","device_voltage_rating","device_current_rating","prospective_fault_current","device_breaking_capacity","poles_in_series","wenner_spacing","wenner_resistance","wenner_depth","earth_rod_length","earth_rod_diameter","earth_target_resistance","pe_installed","pe_required","bonding_measured","bonding_limit","ac_phase","ac_cable_voltage","ac_current","ac_length","ac_area","ac_temp","ac_pf","ac_reactance","ac_drop_limit","ac_ampacity","sc_fault_current","sc_clearing_time","sc_conductor_area","sc_k_factor","sc_breaking_capacity","sc_device_voltage","sc_system_voltage"]:
            st.session_state[_key] = _value
    if isinstance(_restore.get("loads"), list):
        st.session_state["project_loads_override"] = _restore["loads"]
    st.session_state.pop("loads_editor", None)
    if isinstance(_restore.get("custom_pv_modules"), dict):
        for _profile in _restore["custom_pv_modules"].values():
            validate_custom_module(_profile)
        st.session_state["custom_pv_modules"] = _restore["custom_pv_modules"]
    st.session_state["project_restore_notice"] = _restore.get("project", {}).get("project_name", "Saved project")
if "project_restore_notice" in st.session_state:
    st.success(f"Opened saved project: {st.session_state.pop('project_restore_notice')}")

st.title("☀️ Solar Energy Toolkit")
st.caption("Preliminary engineering estimates for off-grid and hybrid PV systems")

with st.expander("📘 User guide — project workflow, reports and common questions"):
    st.markdown("""
    **Recommended workflow**
    1. Enter the project assumptions in the left sidebar.
    2. Choose the PV module from the catalogue and confirm its exact datasheet.
    3. Review the PV string and array information.
    4. Enter the appliances, quantities, power and daily operating hours.
    5. Review the generated system summary, charts and engineering checks.
    6. Complete the project documentation fields and export the PDF report.

    **What the main sections do**
    - **PV module catalogue:** select a listed module or add/import a custom datasheet profile.
    - **Daily electrical loads:** describe the appliances that consume energy.
    - **System results and charts:** review the estimate and the daily load profile.
    - **Engineering checks:** review preliminary battery, cable, protection and grounding screens.
    - **PDF report:** create a shareable record of the project information and current results.

    **Frequently asked questions**
    - *Are custom module profiles permanent?* They remain in the current app session. Export the JSON library to keep a backup.
    - *Does the PDF certify the design?* No. It records preliminary estimates and entered assumptions; a qualified engineer must verify the real installation.
    - *Why is a result marked for checking?* Review the entered data, manufacturer datasheet, site conditions and applicable local requirements.
    - *Can I use the same project later?* Use Project Workspace to save and restore complete project input snapshots as JSON.

    **Before sharing a report:** confirm the project name, client, site, designer, revision, design stage and notes. Never include unverified equipment ratings as confirmed data.
    """)


with st.sidebar:
    st.header("System parameters")
    sun_hours = st.number_input("Peak sun hours (h/day)", min_value=0.1, value=5.0, step=0.1, key="sun_hours")
    voltage = st.selectbox("Battery voltage (V)", [12, 24, 48], index=1, key="voltage")
    autonomy = st.number_input("Battery autonomy (days)", min_value=0.1, value=1.0, step=0.5, key="autonomy")
    pv_eff = st.slider("PV system efficiency", 0.10, 1.00, 0.75, 0.01, key="pv_eff")
    dod = st.slider("Usable battery DoD", 0.10, 1.00, 0.80, 0.01, key="dod")
    inv_eff = st.slider("Inverter efficiency", 0.10, 1.00, 0.90, 0.01, key="inv_eff")
    surge = st.number_input("Inverter surge factor", min_value=1.0, value=1.25, step=0.05, key="surge")
    pf = st.slider("Power factor", 0.10, 1.00, 0.80, 0.01, key="pf")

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
    series_count = st.number_input("Modules in series per string", min_value=1, value=8, step=1, key="series_count")
    parallel_count = st.number_input("Parallel strings", min_value=1, value=2, step=1, key="parallel_count")
with string_cols[1]:
    mppt_min = st.number_input("MPPT minimum voltage (V)", min_value=1.0, value=150.0, step=5.0, key="mppt_min")
    mppt_max = st.number_input("MPPT maximum voltage (V)", min_value=1.0, value=500.0, step=5.0, key="mppt_max")
    max_pv_voltage = st.number_input("Maximum PV open-circuit input voltage (V)", min_value=1.0, value=600.0, step=10.0, key="max_pv_voltage")
    max_mppt_current = st.number_input("Maximum MPPT input current (A)", min_value=0.1, value=30.0, step=1.0, key="max_mppt_current")
    cold_ambient_temp = st.number_input("Minimum design ambient temperature (°C)", min_value=-60.0, max_value=80.0, value=-10.0, step=1.0, key="cold_ambient_temp")
    cold_irradiance = st.number_input("Irradiance for cold-voltage case (W/m²)", min_value=0.0, max_value=1500.0, value=0.0, step=50.0, key="cold_irradiance")
    hot_ambient_temp = st.number_input("Maximum design ambient temperature (°C)", min_value=-60.0, max_value=80.0, value=40.0, step=1.0, key="hot_ambient_temp")
    hot_irradiance = st.number_input("Irradiance for hot-voltage case (W/m²)", min_value=0.0, max_value=1500.0, value=1000.0, step=50.0, key="hot_irradiance")
    has_vmp_coefficient = st.checkbox("I have the Vmp temperature coefficient from this exact module datasheet", key="has_vmp_coefficient")
    vmp_temp_coeff = st.number_input("Vmp temperature coefficient (%/°C)", value=-0.30, step=0.01, format="%.3f", key="vmp_temp_coeff") if has_vmp_coefficient else None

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
st.subheader("Project details for PDF report")
project_cols = st.columns(2)
with project_cols[0]:
    project_name = st.text_input("Project name", value="Solar PV System Design", key="project_name")
    project_id = st.text_input("Project ID / code", value="", key="project_id")
    client_name = st.text_input("Prepared for / client", value="", key="client_name")
    project_revision = st.text_input("Document revision", value="Rev 0", key="project_revision")
with project_cols[1]:
    project_location = st.text_input("Project location", value="", key="project_location")
    designer_name = st.text_input("Prepared by", value="", key="designer_name")
    design_stage = st.selectbox("Project stage", ["Concept", "Preliminary design", "Detailed design review", "As-built documentation"], key="design_stage")
project_notes = st.text_area("Project scope, assumptions and notes", placeholder="Describe the project scope, site conditions, open items or documents still to be verified.", height=100, key="project_notes")
default_loads = st.session_state.get("project_loads_override", [
    {"Appliance": "LED lights", "Quantity": 5, "Power (W)": 10, "Hours/day": 5.0},
    {"Appliance": "Laptop", "Quantity": 1, "Power (W)": 65, "Hours/day": 4.0},
    {"Appliance": "Fan", "Quantity": 1, "Power (W)": 50, "Hours/day": 6.0},
])
loads = st.data_editor(default_loads, num_rows="dynamic", use_container_width=True, key="loads_editor",
                       column_config={
                           "Quantity": st.column_config.NumberColumn(min_value=0, step=1),
                           "Power (W)": st.column_config.NumberColumn(min_value=0),
                           "Hours/day": st.column_config.NumberColumn(min_value=0, max_value=24),
                       })
if hasattr(loads, "to_dict"):
    loads = loads.to_dict(orient="records")
report_payload = None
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
    st.subheader("Battery bank configuration")
    st.caption("Configure identical battery units in series and parallel to meet the estimated bank voltage and Ah capacity.")
    from battery_bank_calculator import calculate_battery_bank
    battery_cols = st.columns(2)
    with battery_cols[0]:
        battery_unit_voltage = st.selectbox("Individual battery voltage (V)", [2, 6, 12, 24, 48], index=2, key="battery_unit_voltage")
    with battery_cols[1]:
        battery_unit_capacity = st.number_input("Individual battery capacity (Ah)", min_value=1.0, value=100.0, step=5.0, key="battery_unit_capacity")
    battery_bank_result = None
    try:
        battery_bank_result = calculate_battery_bank(
            float(voltage), result.battery_ah, float(battery_unit_voltage),
            float(battery_unit_capacity), float(dod)
        )
        bank_metrics = st.columns(3)
        bank_metrics[0].metric("Batteries in series", str(battery_bank_result["series_batteries"]))
        bank_metrics[1].metric("Parallel strings", str(battery_bank_result["parallel_strings"]))
        bank_metrics[2].metric("Total battery units", str(battery_bank_result["total_batteries"]))
        bank_metrics = st.columns(3)
        bank_metrics[0].metric("Installed bank capacity", f'{battery_bank_result["installed_capacity_ah"]:,.0f} Ah')
        bank_metrics[1].metric("Nominal bank energy", f'{battery_bank_result["nominal_energy_kwh"]:,.2f} kWh')
        bank_metrics[2].metric("Usable energy at selected DoD", f'{battery_bank_result["usable_energy_kwh"]:,.2f} kWh')
        st.info(
            f'Configuration: {battery_bank_result["series_batteries"]} in series × {battery_bank_result["parallel_strings"]} parallel string(s). Capacity margin: {battery_bank_result["capacity_margin_ah"]:,.1f} Ah.'
        )
        st.warning("Preliminary configuration only. Confirm battery chemistry, manufacturer-approved series/parallel limits, BMS compatibility, charge/discharge current, balancing, fuses and cable sizing before installation.")
        st.subheader("Battery charge / discharge current limits")
        st.caption("Select chemistry for documentation, then enter maximum C-rates from the exact battery manufacturer datasheet. No generic chemistry limits are assumed.")
        battery_chemistry = st.selectbox("Battery chemistry", ["Lead-acid", "Lithium-ion (LFP)", "Other / manufacturer-specific"], key="battery_chemistry")
        rate_cols = st.columns(2)
        with rate_cols[0]:
            max_charge_c_rate = st.number_input("Maximum charge rate (C, datasheet)", min_value=0.0, value=0.0, step=0.05, format="%.2f", key="max_charge_c_rate")
        with rate_cols[1]:
            max_discharge_c_rate = st.number_input("Maximum continuous discharge rate (C, datasheet)", min_value=0.0, value=0.0, step=0.05, format="%.2f", key="max_discharge_c_rate")
        battery_current_result = None
        peak_ac_load_w = sum(float(item["Quantity"]) * float(item["Power (W)"]) for item in loads)
        if max_charge_c_rate > 0 and max_discharge_c_rate > 0:
            from battery_current_calculator import calculate_battery_current_limits
            try:
                battery_current_result = calculate_battery_current_limits(
                    float(voltage), battery_bank_result["installed_capacity_ah"],
                    peak_ac_load_w, float(inv_eff), max_charge_c_rate, max_discharge_c_rate
                )
                current_cols = st.columns(3)
                current_cols[0].metric("Estimated peak AC load", f"{peak_ac_load_w:,.0f} W")
                current_cols[1].metric("Required battery discharge current", f'{battery_current_result["required_discharge_current_a"]:,.1f} A')
                current_cols[2].metric("Datasheet discharge current limit", f'{battery_current_result["maximum_discharge_current_a"]:,.1f} A')
                st.metric("Datasheet maximum charge current", f'{battery_current_result["maximum_charge_current_a"]:,.1f} A')
                if battery_current_result["discharge_within_limit"]:
                    st.success("Estimated peak-load discharge current is within the entered continuous discharge C-rate.")
                else:
                    st.error("Estimated peak-load discharge current exceeds the entered continuous discharge C-rate. Review battery bank capacity and manufacturer limits.")
                st.caption(f"Chemistry selected: {battery_chemistry}. Charge/discharge C-rates are user-entered manufacturer limits; confirm whether the datasheet specifies continuous, peak, temperature-dependent or BMS-limited values.")
            except ValueError as exc:
                st.error(f"Battery current calculation error: {exc}")
        else:
            st.info("Enter both charge and continuous discharge C-rates from the exact battery datasheet to enable current-limit calculations.")
        st.warning("Current check is a preliminary DC estimate based on the entered peak AC load and inverter efficiency. It does not validate BMS peak limits, temperature derating, charge-source capability, cable ampacity or protection coordination.")
        st.subheader("Battery DC cable and fuse screening")
        from dc_protection_calculator import calculate_dc_cable_and_fuse, STANDARD_FUSE_RATINGS_A
        cable_current_a = (battery_current_result["required_discharge_current_a"] if battery_current_result else peak_ac_load_w / float(inv_eff) / float(voltage))
        st.caption(f"Estimated continuous DC load current used for this preliminary check: {cable_current_a:,.1f} A. Enter one-way cable length and ampacity already derated for installation conditions.")
        cable_cols = st.columns(2)
        with cable_cols[0]:
            battery_cable_length_m = st.number_input("One-way battery cable length (m)", min_value=0.1, value=1.0, step=0.1, key="battery_cable_length_m")
            cable_voltage_drop_limit = st.number_input("Maximum voltage drop (%)", min_value=0.1, max_value=10.0, value=2.0, step=0.5, key="cable_voltage_drop_limit")
        with cable_cols[1]:
            derated_cable_ampacity = st.number_input("Cable ampacity after derating (A)", min_value=1.0, value=100.0, step=5.0, key="derated_cable_ampacity")
            cable_design_factor = st.number_input("Design current factor", min_value=1.0, value=1.25, step=0.05, key="cable_design_factor")
        fuse_options = [0] + list(STANDARD_FUSE_RATINGS_A)
        selected_fuse_rating = st.selectbox("Fuse rating to check (A); 0 = not selected", fuse_options, index=0, key="selected_fuse_rating")
        try:
            cable_result = calculate_dc_cable_and_fuse(
                cable_current_a, battery_cable_length_m, float(voltage),
                cable_voltage_drop_limit, derated_cable_ampacity,
                cable_design_factor, selected_fuse_rating if selected_fuse_rating else None
            )
            cable_metrics = st.columns(3)
            cable_metrics[0].metric("Minimum copper area", f'{cable_result["minimum_area_mm2"]:.2f} mm²')
            cable_metrics[1].metric("Next standard cable size", f'{cable_result["selected_area_mm2"]:g} mm²')
            cable_metrics[2].metric("Calculated voltage drop", f'{cable_result["actual_drop_percent"]:.2f}%')
            if not cable_result["ampacity_screen_pass"]:
                st.error("Cable ampacity is below the estimated load current. Select a cable with adequate derated ampacity.")
            else:
                st.success("Cable ampacity exceeds the estimated load current; confirm the selected cable size also meets ampacity after all installation corrections.")
            if cable_result["suggested_fuse_a"] is not None:
                st.info(f'Candidate standard fuse from the simplified current/ampacity screen: {cable_result["suggested_fuse_a"]} A. Verify fuse DC voltage rating, breaking capacity, time-current curve and manufacturer requirements.')
            else:
                st.warning("No standard fuse rating fits the entered design current and derated cable ampacity. Revisit the cable and protection design.")
            if cable_result["fuse_check"] is not None:
                if cable_result["fuse_check"]["screen_pass"]:
                    st.success("Selected fuse passes the simplified rating-versus-design-current and cable-ampacity screen.")
                else:
                    st.error("Selected fuse fails the simplified coordination screen. It may be too small for the design current or too large for the entered cable ampacity.")
            st.subheader("DC protective device / isolator rating check")
            st.caption("Enter maximum operating voltage and protective-device ratings from the exact datasheets. Prospective battery fault current must be calculated or supplied by the battery manufacturer/system designer.")
            from dc_device_protection import check_dc_protective_device
            protect_cols = st.columns(2)
            with protect_cols[0]:
                system_max_dc_voltage = st.number_input("Maximum DC system voltage (V)", min_value=1.0, value=float(voltage) * 1.2, step=1.0, key="system_max_dc_voltage")
                device_voltage_rating = st.number_input("Device DC voltage rating (V)", min_value=1.0, value=float(voltage) * 1.5, step=1.0, key="device_voltage_rating")
                device_current_rating = st.number_input("Fuse / breaker current rating (A)", min_value=1.0, value=50.0, step=5.0, key="device_current_rating")
            with protect_cols[1]:
                prospective_fault_current = st.number_input("Prospective battery fault current (A)", min_value=0.0, value=0.0, step=100.0, key="prospective_fault_current")
                device_breaking_capacity = st.number_input("Device DC breaking capacity (A)", min_value=0.0, value=0.0, step=500.0, key="device_breaking_capacity")
                poles_in_series = st.number_input("Poles connected in series (per manufacturer)", min_value=1, max_value=4, value=1, step=1, key="poles_in_series")
            try:
                protection_result = check_dc_protective_device(
                    system_max_dc_voltage, device_voltage_rating,
                    cable_result["design_current_a"], device_current_rating,
                    derated_cable_ampacity, prospective_fault_current,
                    device_breaking_capacity, int(poles_in_series)
                )
                protection_checks = [
                    ("DC voltage rating", protection_result["voltage_rating_pass"]),
                    ("Current / cable coordination", protection_result["current_coordination_pass"]),
                    ("Fault interrupting capacity", protection_result["interrupting_capacity_pass"]),
                ]
                for check_name, passed in protection_checks:
                    (st.success if passed else st.error)(f'{check_name}: {"PASS" if passed else "NOT VERIFIED / FAIL"}')
                if protection_result["overall_screen_pass"]:
                    st.success("Protective-device ratings pass these preliminary checks. Confirm device type, DC polarity, wiring diagram and applicable standards.")
                else:
                    st.warning("Do not treat this protective-device selection as acceptable. Correct the ratings or obtain verified fault-current and manufacturer data.")
            except ValueError as exc:
                st.error(f"Protective-device check error: {exc}")
            
        except ValueError as exc:
            st.error(f"DC cable/fuse calculation error: {exc}")
    except ValueError as exc:
        st.error(f"Battery bank configuration error: {exc}")
    st.subheader("Grounding & earthing assessment")
    st.caption("Estimate apparent soil resistivity from a field Wenner four-point test, then use it for a preliminary single-rod estimate. Enter acceptance criteria from the applicable local code / project specification.")
    from wenner_calculator import calculate_wenner_resistivity
    from grounding_calculator import calculate_grounding_screen
    wenner_cols = st.columns(3)
    with wenner_cols[0]:
        wenner_spacing = st.number_input("Wenner probe spacing a (m)", min_value=0.05, value=1.0, step=0.05, key="wenner_spacing")
    with wenner_cols[1]:
        wenner_resistance = st.number_input("Measured resistance R (Ω)", min_value=0.001, value=15.9, step=0.1, key="wenner_resistance")
    with wenner_cols[2]:
        wenner_depth = st.number_input("Probe insertion depth (m)", min_value=0.001, value=0.05, step=0.01, format="%.3f", key="wenner_depth")
    wenner_result = calculate_wenner_resistivity(wenner_spacing, wenner_resistance, wenner_depth)
    soil_resistivity = wenner_result["apparent_resistivity_ohm_m"]
    st.metric("Calculated apparent soil resistivity", f"{soil_resistivity:.1f} Ω·m")
    if not wenner_result["shallow_electrode_assumption_ok"]:
        st.warning("Probe spacing is less than 20 times insertion depth. The simple rho = 2*pi*a*R approximation may be less accurate; use the appropriate depth-corrected method or test procedure.")
    st.caption("Wenner relation used: rho = 2*pi*a*R. This is apparent resistivity for the tested spacing/depth, not a full soil-layer model. Repeat at multiple spacings and directions for site characterization.")
    ground_cols = st.columns(2)
    with ground_cols[0]:
        earth_rod_length = st.number_input("Vertical earth rod length (m)", min_value=0.2, value=3.0, step=0.1, key="earth_rod_length")
        earth_rod_diameter = st.number_input("Earth rod diameter (mm)", min_value=4.0, value=16.0, step=1.0, key="earth_rod_diameter")
        earth_target_resistance = st.number_input("Project / code electrode resistance target (Ω)", min_value=0.1, value=25.0, step=1.0, key="earth_target_resistance")
    with ground_cols[1]:
        pe_installed = st.number_input("Installed PE conductor cross-section (mm²)", min_value=0.5, value=16.0, step=1.0, key="pe_installed")
        pe_required = st.number_input("Required PE cross-section from applicable standard (mm²)", min_value=0.5, value=10.0, step=1.0, key="pe_required")
        bonding_measured = st.number_input("Measured bonding continuity resistance (Ω)", min_value=0.0, value=0.2, step=0.05, format="%.3f", key="bonding_measured")
        bonding_limit = st.number_input("Project / test-standard continuity limit (Ω)", min_value=0.001, value=1.0, step=0.1, format="%.3f", key="bonding_limit")
    grounding_result = None
    try:
        grounding_result = calculate_grounding_screen(soil_resistivity, earth_rod_length, earth_rod_diameter, earth_target_resistance, pe_installed, pe_required, bonding_measured, bonding_limit)
        st.metric("Estimated resistance — one vertical rod", f'{grounding_result["estimated_single_rod_resistance_ohm"]:.2f} Ω')
        ground_checks = [
            ("Estimated electrode resistance vs entered target", grounding_result["checks"]["electrode_resistance_pass"]),
            ("PE conductor size vs entered standard minimum", grounding_result["checks"]["protective_earth_conductor_pass"]),
            ("Measured bonding continuity vs entered limit", grounding_result["checks"]["bonding_continuity_pass"]),
        ]
        for check_name, passed in ground_checks:
            (st.success if passed else st.error)(f'{check_name}: {"PASS" if passed else "FAIL"}')
        st.warning("This simplified single-rod estimate assumes homogeneous soil. It does not design an electrode array/grid or verify touch/step voltage, fault-loop impedance, RCD operation, lightning protection, corrosion, burial depth, conductor thermal withstand or local-code compliance. Soil resistivity should be measured on site; PE sizing and acceptance limits must come from the applicable standard and installation design.")
    except ValueError as exc:
        st.error(f"Grounding calculation error: {exc}")
    
    st.subheader("AC cable voltage-drop screening")
    st.caption("Estimate single- or three-phase AC voltage drop. Enter the actual derated cable ampacity from the applicable cable table; this tool does not determine ampacity.")
    from ac_cable_calculator import calculate_ac_cable_voltage_drop
    ac_cols = st.columns(3)
    with ac_cols[0]:
        ac_phase = st.selectbox("AC circuit", ["single-phase", "three-phase"], key="ac_phase")
        ac_voltage = st.number_input("AC nominal voltage (V)", min_value=1.0, value=230.0 if ac_phase == "single-phase" else 400.0, step=1.0, key="ac_cable_voltage")
        ac_current = st.number_input("AC design current (A)", min_value=0.1, value=20.0, step=1.0, key="ac_current")
    with ac_cols[1]:
        ac_length = st.number_input("AC cable one-way length (m)", min_value=0.1, value=20.0, step=1.0, key="ac_length")
        ac_area = st.selectbox("Conductor cross-section (mm²)", [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240], index=3, key="ac_area")
        ac_temp = st.number_input("Conductor operating temperature (°C)", min_value=-50.0, max_value=250.0, value=70.0, step=5.0, key="ac_temp")
    with ac_cols[2]:
        ac_pf = st.slider("AC power factor", 0.01, 1.0, 0.90, 0.01, key="ac_pf")
        ac_reactance = st.number_input("Cable reactance (Ω/km per conductor; 0 if unknown)", min_value=0.0, value=0.0, step=0.01, format="%.3f", key="ac_reactance")
        ac_drop_limit = st.number_input("Maximum voltage drop (%)", min_value=0.1, max_value=20.0, value=3.0, step=0.5, key="ac_drop_limit")
        ac_ampacity = st.number_input("Derated cable ampacity (A)", min_value=0.1, value=25.0, step=1.0, key="ac_ampacity")
    ac_cable_result = None
    try:
        ac_cable_result = calculate_ac_cable_voltage_drop(
            ac_current, ac_length, ac_voltage, float(ac_area), ac_phase, ac_pf,
            ac_temp, ac_drop_limit, ac_ampacity, reactance_ohm_per_km=ac_reactance)
        ac_metrics = st.columns(3)
        ac_metrics[0].metric("Voltage drop", f'{ac_cable_result["voltage_drop_v"]:.2f} V')
        ac_metrics[1].metric("Voltage drop (%)", f'{ac_cable_result["voltage_drop_percent"]:.2f}%')
        ac_metrics[2].metric("Hot conductor resistance", f'{ac_cable_result["resistance_ohm_per_km"]:.3f} Ω/km')
        (st.success if ac_cable_result["voltage_drop_pass"] else st.error)(
            f'Voltage-drop screen: {"PASS" if ac_cable_result["voltage_drop_pass"] else "EXCEEDS ENTERED LIMIT"}')
        (st.success if ac_cable_result["ampacity_pass"] else st.error)(
            f'Ampacity screen: {"PASS" if ac_cable_result["ampacity_pass"] else "EXCEEDS ENTERED DERATED AMPACITY"}')
        st.warning("Preliminary calculation only. The model uses copper resistance adjusted for conductor temperature and optional entered reactance. It does not determine cable ampacity, installation derating, neutral loading, harmonics, protective-device coordination, short-circuit withstand or compliance with local wiring rules. Confirm conductor material and cable data.")
    except ValueError as exc:
        st.error(f"AC cable calculation error: {exc}")

    st.subheader("AC short-circuit withstand and device rating")
    st.caption("Enter fault current and clearing time from a verified short-circuit study and protective-device time-current curve. The k-factor must match the conductor/insulation and temperature limits.")
    from ac_short_circuit_calculator import check_ac_short_circuit_protection
    sc_cols = st.columns(3)
    with sc_cols[0]:
        sc_fault_current = st.number_input("Prospective AC fault current (A)", min_value=1.0, value=3000.0, step=100.0, key="sc_fault_current")
        sc_clearing_time = st.number_input("Protective device clearing time (s)", min_value=0.001, value=0.1, step=0.01, format="%.3f", key="sc_clearing_time")
        sc_conductor_area = st.number_input("Conductor cross-section (mm²)", min_value=0.5, value=10.0, step=1.0, key="sc_conductor_area")
    with sc_cols[1]:
        sc_k_factor = st.number_input("Adiabatic k-factor (A·√s/mm²)", min_value=1.0, value=115.0, step=1.0, key="sc_k_factor")
        sc_breaking_capacity = st.number_input("Device breaking capacity (kA)", min_value=0.1, value=6.0, step=0.5, key="sc_breaking_capacity")
    with sc_cols[2]:
        sc_device_voltage = st.number_input("Protective device voltage rating (V)", min_value=1.0, value=400.0, step=10.0, key="sc_device_voltage")
        sc_system_voltage = st.number_input("Maximum system voltage (V)", min_value=1.0, value=230.0, step=10.0, key="sc_system_voltage")
    ac_short_circuit_result = None
    try:
        ac_short_circuit_result = check_ac_short_circuit_protection(
            sc_fault_current, sc_clearing_time, sc_conductor_area, sc_k_factor,
            sc_breaking_capacity, sc_device_voltage, sc_system_voltage)
        sc_metrics = st.columns(3)
        sc_metrics[0].metric("Conductor withstand limit", f'{ac_short_circuit_result["allowable_fault_current_a"]:,.0f} A')
        sc_metrics[1].metric("Required fault I²t", f'{ac_short_circuit_result["required_i2t_a2s"]:,.0f} A²s')
        sc_metrics[2].metric("Conductor I²t limit", f'{ac_short_circuit_result["conductor_i2t_limit_a2s"]:,.0f} A²s')
        sc_checks = [
            ("Adiabatic conductor withstand", ac_short_circuit_result["conductor_withstand_pass"]),
            ("Protective-device breaking capacity", ac_short_circuit_result["device_breaking_capacity_pass"]),
            ("Protective-device voltage rating", ac_short_circuit_result["device_voltage_rating_pass"]),
        ]
        for check_name, passed in sc_checks:
            (st.success if passed else st.error)(f'{check_name}: {"PASS" if passed else "FAIL"}')
        st.warning("Preliminary screening only. This uses I²t ≤ k²S² and compares rated breaking capacity with the entered prospective fault current. It does not calculate fault current or clearing time, verify current-limiting let-through energy, peak making capacity, minimum fault current, selectivity, backup protection or code compliance. Obtain k from the exact conductor/insulation standard and use manufacturer curves and a qualified short-circuit study.")
    except ValueError as exc:
        st.error(f"AC short-circuit screening error: {exc}")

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
        "battery_bank": battery_bank_result,
        "battery_chemistry": battery_chemistry if "battery_chemistry" in locals() else None,
        "battery_current": battery_current_result if "battery_current_result" in locals() else None,
        "battery_cable": cable_result if "cable_result" in locals() else None,
        "dc_protection": protection_result if "protection_result" in locals() else None,
        "ac_cable": ac_cable_result,
        "ac_short_circuit": ac_short_circuit_result,
        "grounding": grounding_result,
        "wenner": wenner_result,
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
        "project_name": project_name,
        "client_name": client_name,
        "project_location": project_location,
        "designer_name": designer_name,
        "project_id": project_id,
        "project_revision": project_revision,
        "design_stage": design_stage,
        "project_notes": project_notes,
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


st.divider()
st.subheader("Project Workspace")
st.caption("Save complete design inputs as versioned JSON project files. Projects in the list below remain in this browser session; export the workspace archive for durable backup or transfer.")
workspace = st.session_state["project_workspace"]
with st.expander("Import / export project workspace", expanded=True):
    uploaded_workspace = st.file_uploader("Import workspace archive (.json)", type=["json"], key="project_workspace_upload")
    if uploaded_workspace is not None:
        try:
            imported_workspace = validate_workspace(json.loads(uploaded_workspace.getvalue().decode("utf-8")))
            st.session_state["project_workspace"] = merge_workspaces(workspace, imported_workspace)
            st.session_state.pop("workspace_revision_selector", None)
            st.success("Workspace archive imported and merged.")
            workspace = st.session_state["project_workspace"]
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            st.error(f"Could not import workspace: {exc}")
    st.download_button(
        "Export workspace archive (all projects and revisions)",
        data=json.dumps(workspace, indent=2, ensure_ascii=False),
        file_name="solar_energy_project_workspace.json",
        mime="application/json",
        use_container_width=True,
    )

current_project_data = {
    "project": {
        "project_name": project_name, "project_id": project_id,
        "client_name": client_name, "project_revision": project_revision,
        "project_location": project_location, "designer_name": designer_name,
        "design_stage": design_stage, "project_notes": project_notes,
    },
    "loads": loads,
    "widget_state": {key: st.session_state[key] for key in ["sun_hours","voltage","autonomy","pv_eff","dod","inv_eff","surge","pf","pv_module_selector","series_count","parallel_count","mppt_min","mppt_max","max_pv_voltage","max_mppt_current","cold_ambient_temp","cold_irradiance","hot_ambient_temp","hot_irradiance","has_vmp_coefficient","vmp_temp_coeff","project_name","project_id","client_name","project_revision","project_location","designer_name","design_stage","project_notes","battery_unit_voltage","battery_unit_capacity","battery_chemistry","max_charge_c_rate","max_discharge_c_rate","battery_cable_length_m","cable_voltage_drop_limit","derated_cable_ampacity","cable_design_factor","selected_fuse_rating","system_max_dc_voltage","device_voltage_rating","device_current_rating","prospective_fault_current","device_breaking_capacity","poles_in_series","wenner_spacing","wenner_resistance","wenner_depth","earth_rod_length","earth_rod_diameter","earth_target_resistance","pe_installed","pe_required","bonding_measured","bonding_limit","ac_phase","ac_cable_voltage","ac_current","ac_length","ac_area","ac_temp","ac_pf","ac_reactance","ac_drop_limit","ac_ampacity","sc_fault_current","sc_clearing_time","sc_conductor_area","sc_k_factor","sc_breaking_capacity","sc_device_voltage","sc_system_voltage"] if key in st.session_state},
    "custom_pv_modules": st.session_state.get("custom_pv_modules", {}),
    "report_summary": ({
        "daily_wh": report_payload["daily_wh"], "monthly_kwh": report_payload["monthly_kwh"],
        "pv_w": report_payload["pv_w"], "battery_ah": report_payload["battery_ah"],
        "battery_v": report_payload["battery_v"], "inverter_va": report_payload["inverter_va"],
        "controller_a": report_payload["controller_a"],
    } if report_payload is not None else {}),
}
if st.button("Save current design as a new project revision", type="primary", use_container_width=True, disabled=report_payload is None):
    try:
        updated_workspace, project_key, revision_number = add_revision(workspace, current_project_data)
        st.session_state["project_workspace"] = updated_workspace
        st.session_state.pop("workspace_revision_selector", None)
        st.success(f"Saved {project_name} — revision {revision_number}. Export the workspace archive to keep it permanently.")
        st.rerun()
    except ValueError as exc:
        st.error(f"Could not save project: {exc}")

workspace = st.session_state["project_workspace"]
revision_options = list_revisions(workspace)
if revision_options:
    option_labels = {
        f"{item['project_key']}::{item['revision_index']}":
        f"{item['project_name']} · {item['revision_label']} · {item['saved_at']}"
        for item in revision_options
    }
    selected_revision = st.selectbox(
        "Saved project revision", list(option_labels.keys()),
        format_func=lambda value: option_labels[value], key="workspace_revision_selector"
    )
    selected_info = next(item for item in revision_options if f"{item['project_key']}::{item['revision_index']}" == selected_revision)
    st.caption(f"Project ID: {selected_info['project_id'] or 'Not specified'} · {len(workspace['projects'][selected_info['project_key']]['revisions'])} saved revision(s) in this project.")
    if st.button("Open selected revision and restore its inputs", use_container_width=True):
        st.session_state["pending_project_restore"] = selected_info["data"]
        st.rerun()
else:
    st.info("No saved projects yet. Save the current design to create the first project record.")

with st.expander("Calculation assumptions"):
    st.write("Results use the project's existing calculation functions. They are preliminary estimates and do not verify PV string voltage/current windows, module temperature limits, battery charge limits, cable ampacity, protection, grounding, or local electrical codes.")

st.warning("Engineering notice: This tool is not a certified design. Verify all equipment datasheets, site conditions, protection and wiring requirements before installation.")
