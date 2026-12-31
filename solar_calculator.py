"""Simple educational calculations for small solar power systems."""

from dataclasses import dataclass


def _positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")


def daily_energy_wh(appliances: list[tuple[str, float, float]]) -> float:
    """Return daily energy in Wh. Each item is (name, watts, hours_per_day)."""
    total = 0.0
    for name, watts, hours in appliances:
        if watts < 0 or hours < 0:
            raise ValueError(f"Power and hours for {name} cannot be negative")
        total += watts * hours
    return total


def required_pv_w(load_wh_per_day: float, peak_sun_hours: float,
                  system_efficiency: float = 0.75) -> float:
    """Estimate PV array watts from daily energy and peak sun hours."""
    _positive("Daily load", load_wh_per_day)
    _positive("Peak sun hours", peak_sun_hours)
    if not 0 < system_efficiency <= 1:
        raise ValueError("System efficiency must be greater than 0 and at most 1")
    return load_wh_per_day / (peak_sun_hours * system_efficiency)


def battery_capacity_ah(load_wh_per_day: float, autonomy_days: float,
                        battery_voltage: float, usable_dod: float = 0.8,
                        inverter_efficiency: float = 0.9) -> float:
    """Estimate battery Ah, allowing for usable DoD and inverter efficiency."""
    _positive("Daily load", load_wh_per_day)
    _positive("Autonomy days", autonomy_days)
    _positive("Battery voltage", battery_voltage)
    if not 0 < usable_dod <= 1:
        raise ValueError("Usable depth of discharge must be in (0, 1]")
    if not 0 < inverter_efficiency <= 1:
        raise ValueError("Inverter efficiency must be in (0, 1]")
    required_wh = load_wh_per_day * autonomy_days / (usable_dod * inverter_efficiency)
    return required_wh / battery_voltage


def inverter_size_va(total_running_w: float, surge_factor: float = 1.25,
                     power_factor: float = 0.8) -> float:
    """Rough inverter VA estimate; actual surge loads must be checked."""
    _positive("Running load", total_running_w)
    _positive("Surge factor", surge_factor)
    if not 0 < power_factor <= 1:
        raise ValueError("Power factor must be in (0, 1]")
    return total_running_w * surge_factor / power_factor


@dataclass(frozen=True)
class SystemEstimate:
    daily_load_wh: float
    pv_array_w: float
    battery_ah: float
    inverter_va: float


def estimate_system(appliances: list[tuple[str, float, float]],
                    peak_sun_hours: float, battery_voltage: float,
                    autonomy_days: float = 1,
                    system_efficiency: float = 0.75,
                    usable_dod: float = 0.8,
                    inverter_efficiency: float = 0.9,
                    surge_factor: float = 1.25,
                    power_factor: float = 0.8) -> SystemEstimate:
    load = daily_energy_wh(appliances)
    if load <= 0:
        raise ValueError("At least one appliance must have a positive daily energy use")
    running_w = sum(watts for _, watts, _ in appliances)
    return SystemEstimate(
        daily_load_wh=load,
        pv_array_w=required_pv_w(load, peak_sun_hours, system_efficiency),
        battery_ah=battery_capacity_ah(
            load, autonomy_days, battery_voltage, usable_dod, inverter_efficiency
        ),
        inverter_va=inverter_size_va(running_w, surge_factor, power_factor),
    )
