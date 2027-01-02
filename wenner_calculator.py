"""Wenner four-point apparent soil-resistivity calculation."""
import math


def calculate_wenner_resistivity(spacing_m, measured_resistance_ohm, electrode_depth_m=0.05):
    """Calculate apparent resistivity with shallow-electrode approximation rho=2*pi*a*R."""
    values = {"electrode spacing": spacing_m, "measured resistance": measured_resistance_ohm, "electrode depth": electrode_depth_m}
    for name, value in values.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero")
    return {
        "method": "Wenner four-point (shallow-electrode approximation)",
        "spacing_m": spacing_m,
        "measured_resistance_ohm": measured_resistance_ohm,
        "electrode_depth_m": electrode_depth_m,
        "apparent_resistivity_ohm_m": 2 * math.pi * spacing_m * measured_resistance_ohm,
        "shallow_electrode_assumption_ok": spacing_m >= 20 * electrode_depth_m,
    }
