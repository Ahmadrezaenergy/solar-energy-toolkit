"""Preliminary battery-bank configuration from individual battery ratings."""
import math


def calculate_battery_bank(system_voltage_v: float, required_capacity_ah: float,
                           battery_voltage_v: float, battery_capacity_ah: float,
                           usable_dod: float = 0.8) -> dict:
    """Size a series/parallel bank using identical batteries.

    Series batteries raise bank voltage while Ah capacity stays unchanged.
    Parallel strings raise Ah capacity. This is a preliminary arithmetic
    configuration only; chemistry, BMS, charge limits, cable and protection
    compatibility must be verified separately.
    """
    values = {
        "system voltage": system_voltage_v,
        "required capacity": required_capacity_ah,
        "battery voltage": battery_voltage_v,
        "battery capacity": battery_capacity_ah,
    }
    for name, value in values.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero")
    if not isinstance(usable_dod, (int, float)) or not math.isfinite(usable_dod) or not 0 < usable_dod <= 1:
        raise ValueError("Usable DoD must be in the range (0, 1]")
    series_exact = system_voltage_v / battery_voltage_v
    series_count = round(series_exact)
    if series_count < 1 or not math.isclose(series_exact, series_count, rel_tol=0, abs_tol=1e-9):
        raise ValueError("Battery voltage must divide the system voltage into a whole number of series batteries")
    parallel_count = math.ceil(required_capacity_ah / battery_capacity_ah)
    installed_capacity_ah = parallel_count * battery_capacity_ah
    nominal_energy_kwh = system_voltage_v * installed_capacity_ah / 1000
    return {
        "series_batteries": series_count,
        "parallel_strings": parallel_count,
        "total_batteries": series_count * parallel_count,
        "installed_capacity_ah": installed_capacity_ah,
        "required_capacity_ah": required_capacity_ah,
        "capacity_margin_ah": installed_capacity_ah - required_capacity_ah,
        "nominal_energy_kwh": nominal_energy_kwh,
        "usable_energy_kwh": nominal_energy_kwh * usable_dod,
        "usable_dod": usable_dod,
        "battery_voltage_v": battery_voltage_v,
        "battery_capacity_ah": battery_capacity_ah,
        "system_voltage_v": system_voltage_v,
    }
