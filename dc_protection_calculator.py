"""Preliminary DC battery cable and fuse coordination calculations."""
import math
from solar_calculator import dc_cable_area_mm2


STANDARD_CABLE_SIZES_MM2 = (1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240)
STANDARD_FUSE_RATINGS_A = (2, 3, 5, 7.5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 600)


def calculate_dc_cable_and_fuse(current_a: float, one_way_length_m: float,
                                voltage_v: float, max_drop_percent: float,
                                derated_cable_ampacity_a: float,
                                design_current_factor: float = 1.25,
                                fuse_rating_a: float | None = None,
                                resistivity_ohm_mm2_m: float = 0.0175) -> dict:
    """Select next standard copper size by voltage drop and check fuse coordination.

    Ampacity must be supplied after applying the relevant installation/temperature
    correction factors from the cable standard or manufacturer. Fuse suitability
    is only a screening check; final protection coordination is standards-specific.
    """
    vals = {"current": current_a, "one-way length": one_way_length_m,
            "voltage": voltage_v, "voltage-drop limit": max_drop_percent,
            "derated cable ampacity": derated_cable_ampacity_a,
            "design-current factor": design_current_factor,
            "resistivity": resistivity_ohm_mm2_m}
    for name, value in vals.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero")
    if max_drop_percent >= 100:
        raise ValueError("Voltage-drop limit must be less than 100%")
    if fuse_rating_a is not None and (not isinstance(fuse_rating_a, (int, float)) or not math.isfinite(fuse_rating_a) or fuse_rating_a <= 0):
        raise ValueError("Fuse rating must be a finite number greater than zero")
    minimum_area = dc_cable_area_mm2(current_a, one_way_length_m, voltage_v,
                                     max_drop_percent, resistivity_ohm_mm2_m)
    selected = next((size for size in STANDARD_CABLE_SIZES_MM2 if size >= minimum_area), None)
    if selected is None:
        raise ValueError("Required cable area exceeds the built-in standard-size range; use a verified engineered design")
    actual_drop_v = 2 * resistivity_ohm_mm2_m * one_way_length_m * current_a / selected
    actual_drop_percent = actual_drop_v / voltage_v * 100
    design_current_a = current_a * design_current_factor
    fuse_candidates = [rating for rating in STANDARD_FUSE_RATINGS_A
                       if rating >= design_current_a and rating <= derated_cable_ampacity_a]
    suggested_fuse_a = min(fuse_candidates) if fuse_candidates else None
    fuse_check = None
    if fuse_rating_a is not None:
        fuse_check = {
            "protects_against_overload_screen": fuse_rating_a <= derated_cable_ampacity_a,
            "above_design_current_screen": fuse_rating_a >= design_current_a,
            "screen_pass": design_current_a <= fuse_rating_a <= derated_cable_ampacity_a,
        }
    return {
        "minimum_area_mm2": minimum_area, "selected_area_mm2": selected,
        "actual_drop_v": actual_drop_v, "actual_drop_percent": actual_drop_percent,
        "design_current_a": design_current_a,
        "derated_cable_ampacity_a": derated_cable_ampacity_a,
        "ampacity_screen_pass": selected is not None and current_a <= derated_cable_ampacity_a,
        "suggested_fuse_a": suggested_fuse_a, "fuse_check": fuse_check,
        "current_a": current_a, "voltage_v": voltage_v,
    }
