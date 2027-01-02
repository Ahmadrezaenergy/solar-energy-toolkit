"""Preliminary PV string and array calculations using STC module ratings."""


def calculate_pv_strings(module: dict, series_modules: int, parallel_strings: int,
                         mppt_min_v: float, mppt_max_v: float,
                         max_pv_input_v: float, max_mppt_input_a: float) -> dict:
    """Calculate nominal STC array values and compare with entered controller limits.

    Voltage checks are screening checks only: cold-weather Voc rise and hot-module
    Vmp reduction are not modelled. Current checks do not replace code-required
    design factors, Isc allowances, or manufacturer instructions.
    """
    for name, value in (
        ("Series modules", series_modules),
        ("Parallel strings", parallel_strings),
        ("MPPT minimum voltage", mppt_min_v),
        ("MPPT maximum voltage", mppt_max_v),
        ("Maximum PV input voltage", max_pv_input_v),
        ("Maximum MPPT input current", max_mppt_input_a),
    ):
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")
    if int(series_modules) != series_modules or int(parallel_strings) != parallel_strings:
        raise ValueError("Series modules and parallel strings must be whole numbers")
    if mppt_min_v >= mppt_max_v:
        raise ValueError("MPPT maximum voltage must be greater than minimum voltage")

    series_modules = int(series_modules)
    parallel_strings = int(parallel_strings)
    vmp = series_modules * module["vmp_v"]
    voc = series_modules * module["voc_v"]
    imp = parallel_strings * module["imp_a"]
    isc = parallel_strings * module["isc_a"]
    power = series_modules * parallel_strings * module["pmax_w"]
    return {
        "series_modules": series_modules,
        "parallel_strings": parallel_strings,
        "total_modules": series_modules * parallel_strings,
        "array_power_w": power,
        "string_vmp_v": vmp,
        "string_voc_stc_v": voc,
        "array_imp_a": imp,
        "array_isc_a": isc,
        "module_voltage_limit_v": module["max_system_voltage_v"],
        "mppt_vmp_in_range_stc": mppt_min_v <= vmp <= mppt_max_v,
        "voc_below_controller_limit_stc": voc <= max_pv_input_v,
        "voc_below_module_limit_stc": voc <= module["max_system_voltage_v"],
        "imp_below_controller_limit": imp <= max_mppt_input_a,
    }
