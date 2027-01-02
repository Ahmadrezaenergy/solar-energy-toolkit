"""Screen DC protective-device ratings against user-entered system and battery data."""
import math


def check_dc_protective_device(system_max_voltage_v: float, device_voltage_rating_v: float,
                              design_current_a: float, device_current_rating_a: float,
                              cable_ampacity_a: float, prospective_fault_current_a: float,
                              device_breaking_capacity_a: float, poles_in_series: int = 1) -> dict:
    """Check basic DC voltage, current, conductor and interrupting ratings.

    Values must come from equipment/battery datasheets and the engineered system.
    This is a screening aid, not a standards-compliance or selectivity calculation.
    """
    vals = {
        "system maximum voltage": system_max_voltage_v, "device voltage rating": device_voltage_rating_v,
        "design current": design_current_a, "device current rating": device_current_rating_a,
        "cable ampacity": cable_ampacity_a, "prospective fault current": prospective_fault_current_a,
        "device breaking capacity": device_breaking_capacity_a,
    }
    for name, value in vals.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be a finite non-negative number")
    if system_max_voltage_v <= 0 or device_voltage_rating_v <= 0 or device_current_rating_a <= 0 or cable_ampacity_a <= 0:
        raise ValueError("System voltage, device voltage/current ratings and cable ampacity must be greater than zero")
    if not isinstance(poles_in_series, int) or poles_in_series < 1:
        raise ValueError("Poles in series must be a positive whole number")
    voltage_pass = device_voltage_rating_v >= system_max_voltage_v
    current_pass = design_current_a <= device_current_rating_a <= cable_ampacity_a
    interrupt_pass = prospective_fault_current_a > 0 and device_breaking_capacity_a >= prospective_fault_current_a
    return {
        "voltage_rating_pass": voltage_pass,
        "current_coordination_pass": current_pass,
        "interrupting_capacity_pass": interrupt_pass,
        "overall_screen_pass": voltage_pass and current_pass and interrupt_pass,
        "system_max_voltage_v": system_max_voltage_v,
        "device_voltage_rating_v": device_voltage_rating_v,
        "design_current_a": design_current_a,
        "device_current_rating_a": device_current_rating_a,
        "cable_ampacity_a": cable_ampacity_a,
        "prospective_fault_current_a": prospective_fault_current_a,
        "device_breaking_capacity_a": device_breaking_capacity_a,
        "poles_in_series": poles_in_series,
    }
