"""Seed catalogue of PV modules transcribed from manufacturer datasheets.

Electrical values are STC ratings. Always verify the exact regional datasheet
and revision against the physical module label before engineering use.
"""

PV_MODULES = {
    "Canadian Solar CS6W-590T (TOPHiKu6)": {
        "manufacturer": "Canadian Solar",
        "model": "CS6W-590T",
        "technology": "TOPCon monofacial",
        "pmax_w": 590,
        "vmp_v": 43.5,
        "imp_a": 13.57,
        "voc_v": 52.6,
        "isc_a": 14.06,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1500,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/2/2025/01/24183251/CS-Datasheet-TOPHiKu6_CS6W-T_v2.0C2_AU.pdf",
        "temp_coeff_voc_pct_c": -0.25,
        "temp_coeff_pmax_pct_c": -0.29,
        "temp_coeff_isc_pct_c": 0.05,
        "temp_coeff_vmp_pct_c": None,
        "nmot_c": 41.0,
        "thermal_rating_c": 41.0,
        "thermal_rating_type": "NMOT",
        "thermal_rating_tolerance_c": 3.0,
        "source_note": "Manufacturer datasheet, STC, NMOT 41 ± 3 °C and temperature characteristics, 590T column. Vmp coefficient not published.",
    },
    "Canadian Solar CS6W-600T (TOPHiKu6)": {
        "manufacturer": "Canadian Solar",
        "model": "CS6W-600T",
        "technology": "TOPCon monofacial",
        "pmax_w": 600,
        "vmp_v": 43.9,
        "imp_a": 13.68,
        "voc_v": 53.0,
        "isc_a": 14.18,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1500,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/2/2025/01/24183251/CS-Datasheet-TOPHiKu6_CS6W-T_v2.0C2_AU.pdf",
        "temp_coeff_voc_pct_c": -0.25,
        "temp_coeff_pmax_pct_c": -0.29,
        "temp_coeff_isc_pct_c": 0.05,
        "temp_coeff_vmp_pct_c": None,
        "nmot_c": 41.0,
        "source_note": "Manufacturer datasheet, STC, NMOT 41 ± 3 °C and temperature characteristics, 600T column. Vmp coefficient not published.",
    },
    "Canadian Solar CS6.1-54TM-455H": {
        "manufacturer": "Canadian Solar",
        "model": "CS6.1-54TM-455H",
        "technology": "TOPCon",
        "pmax_w": 455,
        "vmp_v": 33.2,
        "imp_a": 13.72,
        "voc_v": 39.1,
        "isc_a": 14.61,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1000,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/3/2025/08/18165947/CS-Datasheet-TOPHiKu6_All-Black_CS6.1-54TM-H_v1.4C25_F23_D2_TX.pdf",
        "temp_coeff_voc_pct_c": -0.25,
        "temp_coeff_pmax_pct_c": -0.29,
        "temp_coeff_isc_pct_c": 0.05,
        "temp_coeff_vmp_pct_c": None,
        "nmot_c": 42.0,
        "thermal_rating_c": 42.0,
        "thermal_rating_type": "NMOT",
        "thermal_rating_tolerance_c": 3.0,
        "source_note": "Manufacturer datasheet, STC, NMOT 42 ± 3 °C and temperature characteristics, 455H column. Vmp coefficient not published.",
    },

    "Jinko Tiger Neo JKM585N-72HL4-BDV": {
        "manufacturer": "Jinko Solar",
        "model": "JKM585N-72HL4-BDV",
        "technology": "N-type TOPCon bifacial dual-glass",
        "pmax_w": 585, "vmp_v": 42.74, "imp_a": 13.69,
        "voc_v": 51.67, "isc_a": 14.43,
        "max_series_fuse_a": 30, "max_system_voltage_v": 1500,
        "datasheet": "https://zncsolar.com/datasheets/Jinko%20Solar.pdf",
        "temp_coeff_voc_pct_c": -0.25, "temp_coeff_pmax_pct_c": -0.29,
        "temp_coeff_isc_pct_c": 0.045, "temp_coeff_vmp_pct_c": None,
        "thermal_rating_c": 45.0, "thermal_rating_type": "NOCT",
        "thermal_rating_tolerance_c": 2.0,
        "source_note": "Jinko Solar datasheet JKM570-590N-72HL4-BDV-F6C1-EN, 585 W STC column; NOCT 45 ± 2 °C. Vmp coefficient not published.",
    },
    "Trina Vertex N TSM-NEG19RC.20 620W": {
        "manufacturer": "Trina Solar",
        "model": "TSM-NEG19RC.20",
        "technology": "N-type i-TOPCon bifacial dual-glass",
        "pmax_w": 620, "vmp_v": 40.24, "imp_a": 15.41,
        "voc_v": 48.50, "isc_a": 16.26,
        "max_series_fuse_a": 35, "max_system_voltage_v": 1500,
        "datasheet": "https://www-cdn.trinasolar.com/wwwstorage/sites/7/DT-M-0045-H-Datasheet_Vertex_NEG19RC.20_EN_2025_A.pdf",
        "temp_coeff_voc_pct_c": -0.24, "temp_coeff_pmax_pct_c": -0.29,
        "temp_coeff_isc_pct_c": 0.04, "temp_coeff_vmp_pct_c": None,
        "thermal_rating_c": 43.0, "thermal_rating_type": "NOCT",
        "thermal_rating_tolerance_c": 2.0,
        "source_note": "Trina Solar manufacturer datasheet DT-M-0045-H, 620 W STC column; NOCT 43 ± 2 °C. Vmp coefficient not published.",
    },
}

def validate_custom_module(module):
    """Validate user-entered module data before it is used in calculations."""
    required_positive = (
        "pmax_w", "vmp_v", "imp_a", "voc_v", "isc_a",
        "max_series_fuse_a", "max_system_voltage_v", "thermal_rating_c",
    )
    for key in required_positive:
        value = module.get(key)
        if value is None or value <= 0:
            raise ValueError(f"{key} must be greater than zero")
    if module["vmp_v"] >= module["voc_v"]:
        raise ValueError("Vmp must be lower than Voc")
    if module["imp_a"] > module["isc_a"]:
        raise ValueError("Imp must not exceed Isc")
    if module["thermal_rating_type"] not in ("NOCT", "NMOT"):
        raise ValueError("Thermal rating type must be NOCT or NMOT")
    if not 20 <= module["thermal_rating_c"] <= 60:
        raise ValueError("NOCT/NMOT rating must be between 20 and 60 °C")
    tolerance = module.get("thermal_rating_tolerance_c", 3.0)
    if not 0 <= tolerance <= 10:
        raise ValueError("Thermal rating tolerance must be between 0 and 10 °C")
    for key in ("temp_coeff_voc_pct_c", "temp_coeff_vmp_pct_c"):
        value = module.get(key)
        if value is not None and not -2.0 <= value <= 1.0:
            raise ValueError(f"{key} is outside the accepted input range")
    return module
