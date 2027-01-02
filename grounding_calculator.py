"""Preliminary grounding and earthing screening for PV installations."""
import math


def calculate_grounding_screen(soil_resistivity_ohm_m, rod_length_m, rod_diameter_mm,
                               target_resistance_ohm, pe_installed_mm2, pe_required_mm2,
                               bonding_continuity_ohm, bonding_limit_ohm):
    """Estimate one vertical rod in uniform soil and screen user-entered criteria."""
    values = {
        "soil resistivity": soil_resistivity_ohm_m, "rod length": rod_length_m,
        "rod diameter": rod_diameter_mm, "target resistance": target_resistance_ohm,
        "installed PE cross-section": pe_installed_mm2,
        "required PE cross-section": pe_required_mm2,
        "measured bonding continuity": bonding_continuity_ohm,
        "bonding continuity limit": bonding_limit_ohm,
    }
    for name, value in values.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be a finite non-negative number")
    for name in ("soil resistivity", "rod length", "rod diameter", "target resistance",
                 "installed PE cross-section", "required PE cross-section", "bonding continuity limit"):
        if values[name] <= 0:
            raise ValueError(f"{name} must be greater than zero")
    radius_m = rod_diameter_mm / 2000.0
    if rod_length_m <= radius_m or rod_length_m / (2 * radius_m) < 5:
        raise ValueError("Rod length must be at least 5 times its diameter for this simplified estimate")
    estimated = soil_resistivity_ohm_m / (2 * math.pi * rod_length_m) * (
        math.log(4 * rod_length_m / radius_m) - 1
    )
    checks = {
        "electrode_resistance_pass": estimated <= target_resistance_ohm,
        "protective_earth_conductor_pass": pe_installed_mm2 >= pe_required_mm2,
        "bonding_continuity_pass": bonding_continuity_ohm <= bonding_limit_ohm,
    }
    return {
        "estimated_single_rod_resistance_ohm": estimated,
        "target_resistance_ohm": target_resistance_ohm,
        "soil_resistivity_ohm_m": soil_resistivity_ohm_m,
        "rod_length_m": rod_length_m, "rod_diameter_mm": rod_diameter_mm,
        "pe_installed_mm2": pe_installed_mm2, "pe_required_mm2": pe_required_mm2,
        "bonding_continuity_ohm": bonding_continuity_ohm,
        "bonding_limit_ohm": bonding_limit_ohm,
        "checks": checks, "overall_screen_pass": all(checks.values()),
    }
