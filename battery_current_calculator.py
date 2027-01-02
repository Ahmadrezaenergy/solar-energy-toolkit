"""Battery charge/discharge current checks using manufacturer C-rate limits."""
import math


def calculate_battery_current_limits(bank_voltage_v: float, bank_capacity_ah: float,
                                    peak_ac_load_w: float, inverter_efficiency: float,
                                    max_charge_c_rate: float, max_discharge_c_rate: float) -> dict:
    """Compare estimated operating currents with user-entered datasheet C-rates.

    C-rate limits are deliberately supplied by the user from the exact battery
    datasheet. No generic chemistry defaults are assumed.
    """
    values = {
        "bank voltage": bank_voltage_v,
        "bank capacity": bank_capacity_ah,
        "peak AC load": peak_ac_load_w,
        "inverter efficiency": inverter_efficiency,
        "maximum charge C-rate": max_charge_c_rate,
        "maximum discharge C-rate": max_discharge_c_rate,
    }
    for name, value in values.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
    if bank_voltage_v <= 0 or bank_capacity_ah <= 0:
        raise ValueError("Bank voltage and capacity must be greater than zero")
    if peak_ac_load_w < 0:
        raise ValueError("Peak AC load cannot be negative")
    if not 0 < inverter_efficiency <= 1:
        raise ValueError("Inverter efficiency must be in the range (0, 1]")
    if max_charge_c_rate <= 0 or max_discharge_c_rate <= 0:
        raise ValueError("Enter positive charge and discharge C-rates from the exact battery datasheet")
    required_dc_power_w = peak_ac_load_w / inverter_efficiency
    required_discharge_current_a = required_dc_power_w / bank_voltage_v
    maximum_charge_current_a = bank_capacity_ah * max_charge_c_rate
    maximum_discharge_current_a = bank_capacity_ah * max_discharge_c_rate
    return {
        "required_dc_power_w": required_dc_power_w,
        "required_discharge_current_a": required_discharge_current_a,
        "maximum_charge_current_a": maximum_charge_current_a,
        "maximum_discharge_current_a": maximum_discharge_current_a,
        "charge_current_margin_a": maximum_charge_current_a,
        "discharge_current_margin_a": maximum_discharge_current_a - required_discharge_current_a,
        "charge_limit_a": maximum_charge_current_a,
        "discharge_limit_a": maximum_discharge_current_a,
        "charge_c_rate": max_charge_c_rate,
        "discharge_c_rate": max_discharge_c_rate,
        "charge_limit_entered": True,
        "discharge_within_limit": required_discharge_current_a <= maximum_discharge_current_a,
    }
