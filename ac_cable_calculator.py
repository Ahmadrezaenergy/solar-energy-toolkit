"""Preliminary AC cable voltage-drop and ampacity screening."""
import math

STANDARD_AC_CABLE_SIZES_MM2 = (1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240)
COPPER_RESISTIVITY_20C_OHM_MM2_M = 0.0175
COPPER_TEMP_COEFFICIENT_PER_C = 0.00393


def calculate_ac_cable_voltage_drop(current_a: float, one_way_length_m: float,
                                    voltage_v: float, conductor_area_mm2: float,
                                    phase: str = "single-phase", power_factor: float = 1.0,
                                    conductor_temperature_c: float = 70.0,
                                    max_drop_percent: float = 3.0,
                                    derated_ampacity_a: float | None = None,
                                    resistivity_20c_ohm_mm2_m: float = COPPER_RESISTIVITY_20C_OHM_MM2_M,
                                    reactance_ohm_per_km: float = 0.0) -> dict:
    """Estimate AC voltage drop; ampacity is supplied after installation derating.

    Single phase: dV = 2 L I (R cos(phi) + X sin(phi)).
    Three phase: dV = sqrt(3) L I (R cos(phi) + X sin(phi)).
    R and X are per-conductor ohms per metre.
    """
    numeric = {
        "current": current_a, "one-way length": one_way_length_m, "voltage": voltage_v,
        "conductor area": conductor_area_mm2, "power factor": power_factor,
        "conductor temperature": conductor_temperature_c, "voltage-drop limit": max_drop_percent,
        "copper resistivity": resistivity_20c_ohm_mm2_m, "cable reactance": reactance_ohm_per_km,
    }
    for name, value in numeric.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
    for name in ("current", "one-way length", "voltage", "conductor area", "copper resistivity"):
        if numeric[name] <= 0:
            raise ValueError(f"{name} must be greater than zero")
    if not 0 < power_factor <= 1:
        raise ValueError("Power factor must be greater than zero and at most one")
    if not 0 < max_drop_percent < 100:
        raise ValueError("Voltage-drop limit must be greater than zero and less than 100%")
    if not -50 <= conductor_temperature_c <= 250:
        raise ValueError("Conductor temperature must be between -50 and 250 °C")
    if reactance_ohm_per_km < 0:
        raise ValueError("Cable reactance cannot be negative")
    if derated_ampacity_a is not None and (
        not isinstance(derated_ampacity_a, (int, float))
        or not math.isfinite(derated_ampacity_a) or derated_ampacity_a <= 0
    ):
        raise ValueError("Derated ampacity must be a finite number greater than zero")
    if phase not in ("single-phase", "three-phase"):
        raise ValueError("Phase must be single-phase or three-phase")

    resistance_20c = resistivity_20c_ohm_mm2_m / conductor_area_mm2
    resistance = resistance_20c * (1 + COPPER_TEMP_COEFFICIENT_PER_C * (conductor_temperature_c - 20))
    reactance = reactance_ohm_per_km / 1000
    sin_phi = math.sqrt(max(0.0, 1 - power_factor ** 2))
    impedance_component = resistance * power_factor + reactance * sin_phi
    phase_factor = 2.0 if phase == "single-phase" else math.sqrt(3)
    drop_v = phase_factor * one_way_length_m * current_a * impedance_component
    drop_percent = drop_v / voltage_v * 100
    ampacity_pass = None if derated_ampacity_a is None else current_a <= derated_ampacity_a
    return {
        "phase": phase, "current_a": current_a, "one_way_length_m": one_way_length_m,
        "voltage_v": voltage_v, "conductor_area_mm2": conductor_area_mm2,
        "conductor_temperature_c": conductor_temperature_c, "power_factor": power_factor,
        "resistance_ohm_per_km": resistance * 1000, "reactance_ohm_per_km": reactance_ohm_per_km,
        "voltage_drop_v": drop_v, "voltage_drop_percent": drop_percent,
        "voltage_drop_pass": drop_percent <= max_drop_percent, "max_drop_percent": max_drop_percent,
        "derated_ampacity_a": derated_ampacity_a, "ampacity_pass": ampacity_pass,
    }


def recommend_ac_cable_size(current_a: float, one_way_length_m: float, voltage_v: float,
                            phase: str = "single-phase", power_factor: float = 1.0,
                            conductor_temperature_c: float = 70.0, max_drop_percent: float = 3.0,
                            derated_ampacity_a: float | None = None,
                            resistivity_20c_ohm_mm2_m: float = COPPER_RESISTIVITY_20C_OHM_MM2_M,
                            reactance_ohm_per_km: float = 0.0) -> dict:
    """Return first standard copper size meeting voltage-drop limit."""
    for area in STANDARD_AC_CABLE_SIZES_MM2:
        result = calculate_ac_cable_voltage_drop(
            current_a, one_way_length_m, voltage_v, area, phase, power_factor,
            conductor_temperature_c, max_drop_percent, derated_ampacity_a,
            resistivity_20c_ohm_mm2_m, reactance_ohm_per_km)
        if result["voltage_drop_pass"]:
            result["selected_area_mm2"] = area
            result["ampacity_screen_pass"] = result["ampacity_pass"]
            return result
    raise ValueError("Required cable area exceeds the built-in standard-size range; use a verified engineered design")
