"""Transparent, educational sizing calculations for small PV systems.

These calculations are preliminary estimates, not a substitute for a site survey,
manufacturer limits, applicable standards, or a qualified electrical design.
"""
from dataclasses import dataclass


def _positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")


def _fraction(name: str, value: float) -> None:
    if not 0 < value <= 1:
        raise ValueError(f"{name} must be in the range (0, 1]")


def daily_energy_wh(appliances: list[tuple[str, float, float]]) -> float:
    """Daily energy in Wh; each appliance is (name, rated watts, hours/day)."""
    total = 0.0
    for name, watts, hours in appliances:
        if watts < 0 or hours < 0:
            raise ValueError(f"Power and hours for {name} cannot be negative")
        total += watts * hours
    return total


def monthly_energy_kwh(load_wh_per_day: float, days: int = 30) -> float:
    """Monthly energy use in kWh for a chosen number of days."""
    _positive("Daily load", load_wh_per_day)
    _positive("Days", days)
    return load_wh_per_day * days / 1000


def required_pv_w(load_wh_per_day: float, peak_sun_hours: float,
                  system_efficiency: float = 0.75) -> float:
    """Approximate PV array nameplate watts."""
    _positive("Daily load", load_wh_per_day)
    _positive("Peak sun hours", peak_sun_hours)
    _fraction("System efficiency", system_efficiency)
    return load_wh_per_day / (peak_sun_hours * system_efficiency)


def battery_capacity_ah(load_wh_per_day: float, autonomy_days: float,
                         battery_voltage: float, usable_dod: float = 0.8,
                         inverter_efficiency: float = 0.9) -> float:
    """Approximate nominal battery capacity in Ah at the stated DC voltage."""
    _positive("Daily load", load_wh_per_day)
    _positive("Autonomy days", autonomy_days)
    _positive("Battery voltage", battery_voltage)
    _fraction("Usable depth of discharge", usable_dod)
    _fraction("Inverter efficiency", inverter_efficiency)
    required_wh = load_wh_per_day * autonomy_days / (usable_dod * inverter_efficiency)
    return required_wh / battery_voltage


def inverter_size_va(total_running_w: float, surge_factor: float = 1.25,
                     power_factor: float = 0.8) -> float:
    """Rough VA estimate; motor starting and surge ratings need separate checks."""
    _positive("Running load", total_running_w)
    _positive("Surge factor", surge_factor)
    _fraction("Power factor", power_factor)
    return total_running_w * surge_factor / power_factor


def controller_current_a(pv_array_w: float, battery_voltage: float,
                         safety_factor: float = 1.25) -> float:
    """Preliminary MPPT output-current estimate: PV watts / battery volts * factor."""
    _positive("PV array power", pv_array_w)
    _positive("Battery voltage", battery_voltage)
    _positive("Safety factor", safety_factor)
    return pv_array_w / battery_voltage * safety_factor


def dc_cable_area_mm2(current_a: float, one_way_length_m: float,
                       voltage_v: float, max_drop_percent: float = 3.0,
                       copper_resistivity_ohm_mm2_m: float = 0.0175) -> float:
    """Minimum copper cross-section by voltage drop for a two-conductor DC run.

    Formula: A = 2 * rho * L * I / allowed_voltage_drop.
    This does not check ampacity, installation method, temperature, fault current,
    protective-device coordination, or local wiring rules. Select the next standard
    size upward and verify all those constraints independently.
    """
    _positive("Current", current_a)
    _positive("One-way cable length", one_way_length_m)
    _positive("System voltage", voltage_v)
    _positive("Maximum voltage-drop percent", max_drop_percent)
    _positive("Copper resistivity", copper_resistivity_ohm_mm2_m)
    if max_drop_percent >= 100:
        raise ValueError("Voltage-drop percent must be less than 100")
    allowed_drop_v = voltage_v * max_drop_percent / 100
    return 2 * copper_resistivity_ohm_mm2_m * one_way_length_m * current_a / allowed_drop_v


@dataclass(frozen=True)
class SystemEstimate:
    daily_load_wh: float
    monthly_load_kwh: float
    pv_array_w: float
    battery_ah: float
    inverter_va: float
    controller_output_a: float


def estimate_system(appliances: list[tuple[str, float, float]],
                    peak_sun_hours: float, battery_voltage: float,
                    autonomy_days: float = 1, system_efficiency: float = 0.75,
                    usable_dod: float = 0.8, inverter_efficiency: float = 0.9,
                    surge_factor: float = 1.25, power_factor: float = 0.8,
                    controller_safety_factor: float = 1.25) -> SystemEstimate:
    load = daily_energy_wh(appliances)
    if load <= 0:
        raise ValueError("At least one appliance must have positive daily energy use")
    running_w = sum(watts for _, watts, _ in appliances)
    pv_w = required_pv_w(load, peak_sun_hours, system_efficiency)
    return SystemEstimate(
        daily_load_wh=load,
        monthly_load_kwh=monthly_energy_kwh(load),
        pv_array_w=pv_w,
        battery_ah=battery_capacity_ah(load, autonomy_days, battery_voltage,
                                       usable_dod, inverter_efficiency),
        inverter_va=inverter_size_va(running_w, surge_factor, power_factor),
        controller_output_a=controller_current_a(pv_w, battery_voltage,
                                                  controller_safety_factor),
    )
