"""Preliminary AC short-circuit conductor withstand and device-rating screen."""
import math


def check_ac_short_circuit_protection(
    prospective_fault_current_a: float,
    clearing_time_s: float,
    conductor_area_mm2: float,
    k_factor: float,
    device_breaking_capacity_ka: float,
    device_voltage_rating_v: float,
    system_max_voltage_v: float,
) -> dict:
    """Screen adiabatic conductor withstand and protective-device ratings.

    Adiabatic relation: I_fault * sqrt(t) <= k * S.
    k must be selected for the actual conductor/insulation material and
    initial/final temperatures from the applicable standard or manufacturer.
    The fault current and clearing time must come from a verified study/device
    time-current curve; this function does not calculate either value.
    """
    values = {
        "prospective fault current": prospective_fault_current_a,
        "clearing time": clearing_time_s,
        "conductor area": conductor_area_mm2,
        "k factor": k_factor,
        "device breaking capacity": device_breaking_capacity_ka,
        "device voltage rating": device_voltage_rating_v,
        "system maximum voltage": system_max_voltage_v,
    }
    for name, value in values.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")

    allowable_fault_current_a = k_factor * conductor_area_mm2 / math.sqrt(clearing_time_s)
    required_i2t_a2s = prospective_fault_current_a ** 2 * clearing_time_s
    conductor_i2t_limit_a2s = (k_factor * conductor_area_mm2) ** 2
    conductor_pass = required_i2t_a2s <= conductor_i2t_limit_a2s
    breaking_capacity_a = device_breaking_capacity_ka * 1000
    breaking_pass = breaking_capacity_a >= prospective_fault_current_a
    voltage_pass = device_voltage_rating_v >= system_max_voltage_v

    return {
        "prospective_fault_current_a": prospective_fault_current_a,
        "clearing_time_s": clearing_time_s,
        "conductor_area_mm2": conductor_area_mm2,
        "k_factor": k_factor,
        "allowable_fault_current_a": allowable_fault_current_a,
        "required_i2t_a2s": required_i2t_a2s,
        "conductor_i2t_limit_a2s": conductor_i2t_limit_a2s,
        "conductor_withstand_pass": conductor_pass,
        "device_breaking_capacity_ka": device_breaking_capacity_ka,
        "device_breaking_capacity_a": breaking_capacity_a,
        "device_breaking_capacity_pass": breaking_pass,
        "device_voltage_rating_v": device_voltage_rating_v,
        "system_max_voltage_v": system_max_voltage_v,
        "device_voltage_rating_pass": voltage_pass,
        "overall_screen_pass": conductor_pass and breaking_pass and voltage_pass,
    }
