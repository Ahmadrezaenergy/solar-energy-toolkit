"""PV string calculations with first-order module-temperature correction."""

def estimate_cell_temperature(ambient_temp_c, irradiance_w_m2, nmot_c):
    """Estimate PV cell temperature using the simplified NMOT method.

    Tcell = Tambient + ((NMOT - 20) / 800) * irradiance.
    Reference conditions: 800 W/m², 20 °C ambient, wind speed 1 m/s.
    This is an engineering estimate, not a site-specific thermal simulation.
    """
    if not -60 <= ambient_temp_c <= 80:
        raise ValueError("Ambient temperature must be between -60 and 80 °C")
    if not 0 <= irradiance_w_m2 <= 1500:
        raise ValueError("Irradiance must be between 0 and 1500 W/m²")
    if not 20 <= nmot_c <= 60:
        raise ValueError("NMOT must be between 20 and 60 °C")
    return ambient_temp_c + ((nmot_c - 20.0) / 800.0) * irradiance_w_m2



def estimate_cell_temperature_range(ambient_temp_c, irradiance_w_m2, nmot_c, nmot_tolerance_c=3.0):
    """Return the estimated cell-temperature range from NMOT tolerance."""
    if nmot_tolerance_c < 0 or nmot_tolerance_c > 10:
        raise ValueError("NMOT tolerance must be between 0 and 10 °C")
    low = estimate_cell_temperature(ambient_temp_c, irradiance_w_m2, nmot_c - nmot_tolerance_c)
    high = estimate_cell_temperature(ambient_temp_c, irradiance_w_m2, nmot_c + nmot_tolerance_c)
    return low, high


def _correct_voltage(stc_voltage, temperature_c, coefficient_pct_c):
    return stc_voltage * (1 + (coefficient_pct_c / 100) * (temperature_c - 25.0))


def calculate_pv_strings(module, series_modules, parallel_strings, mppt_min_v, mppt_max_v,
                         max_pv_input_v, max_mppt_input_a, cold_cell_temp_c=-10.0,
                         hot_cell_temp_c=70.0, vmp_temp_coeff_pct_c=None):
    """Calculate string values; temperatures are PV cell temperatures, not ambient."""
    for name, value in (
        ("Series modules", series_modules), ("Parallel strings", parallel_strings),
        ("MPPT minimum voltage", mppt_min_v), ("MPPT maximum voltage", mppt_max_v),
        ("Maximum PV input voltage", max_pv_input_v),
        ("Maximum MPPT input current", max_mppt_input_a),
    ):
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")
    if int(series_modules) != series_modules or int(parallel_strings) != parallel_strings:
        raise ValueError("Series modules and parallel strings must be whole numbers")
    if mppt_min_v >= mppt_max_v:
        raise ValueError("MPPT maximum voltage must be greater than minimum voltage")
    if cold_cell_temp_c >= 25 or hot_cell_temp_c <= 25 or cold_cell_temp_c >= hot_cell_temp_c:
        raise ValueError("Require cold cell temperature < 25 C < hot cell temperature")

    ns, np = int(series_modules), int(parallel_strings)
    vmp_stc, voc_stc = ns * module["vmp_v"], ns * module["voc_v"]
    voc_coeff = module.get("temp_coeff_voc_pct_c")
    if voc_coeff is None:
        raise ValueError("Missing verified module Voc temperature coefficient")
    voc_cold = _correct_voltage(voc_stc, cold_cell_temp_c, voc_coeff)
    voc_hot = _correct_voltage(voc_stc, hot_cell_temp_c, voc_coeff)
    vmp_coeff = vmp_temp_coeff_pct_c
    if vmp_coeff is None:
        vmp_coeff = module.get("temp_coeff_vmp_pct_c")
    vmp_cold = _correct_voltage(vmp_stc, cold_cell_temp_c, vmp_coeff) if vmp_coeff is not None else None
    vmp_hot = _correct_voltage(vmp_stc, hot_cell_temp_c, vmp_coeff) if vmp_coeff is not None else None
    imp, isc = np * module["imp_a"], np * module["isc_a"]
    return {
        "series_modules": ns, "parallel_strings": np, "total_modules": ns * np,
        "array_power_w": ns * np * module["pmax_w"], "string_vmp_v": vmp_stc,
        "string_voc_stc_v": voc_stc, "array_imp_a": imp, "array_isc_a": isc,
        "voc_cold_v": voc_cold, "voc_hot_v": voc_hot,
        "vmp_cold_v": vmp_cold, "vmp_hot_v": vmp_hot,
        "vmp_temp_check_available": vmp_hot is not None,
        "module_voltage_limit_v": module["max_system_voltage_v"],
        "mppt_vmp_in_range_stc": mppt_min_v <= vmp_stc <= mppt_max_v,
        "mppt_vmp_hot_above_min": vmp_hot >= mppt_min_v if vmp_hot is not None else None,
        "mppt_vmp_cold_below_max": vmp_cold <= mppt_max_v if vmp_cold is not None else None,
        "voc_below_controller_limit_cold": voc_cold <= max_pv_input_v,
        "voc_below_module_limit_cold": voc_cold <= module["max_system_voltage_v"],
        "imp_below_controller_limit": imp <= max_mppt_input_a,
    }
