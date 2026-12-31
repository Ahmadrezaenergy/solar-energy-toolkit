"""Interactive command-line estimator for preliminary PV system planning."""
from solar_calculator import estimate_system, dc_cable_area_mm2


def ask_float(prompt: str, default: float | None = None) -> float:
    raw = input(prompt).strip()
    if not raw and default is not None:
        return default
    return float(raw)


def main() -> None:
    print("Solar Energy Toolkit v0.3 — preliminary educational estimator")
    print("Enter appliance details; leave the name blank when finished.\n")
    appliances = []
    while True:
        name = input("Appliance name: ").strip()
        if not name:
            break
        try:
            watts = ask_float("Rated power (W): ")
            hours = ask_float("Hours used per day: ")
            appliances.append((name, watts, hours))
        except ValueError:
            print("Invalid number; appliance skipped.\n")
    if not appliances:
        print("No appliances entered.")
        return
    try:
        sun = ask_float("Peak sun hours/day: ")
        voltage = ask_float("Battery-bank voltage (12, 24, 48, etc.): ")
        autonomy = ask_float("Autonomy days [1]: ", 1)
        result = estimate_system(appliances, sun, voltage, autonomy_days=autonomy)
    except ValueError as exc:
        print(f"Input error: {exc}")
        return

    print("\n--- Preliminary estimate ---")
    print(f"Daily energy:             {result.daily_load_wh:.0f} Wh/day")
    print(f"30-day energy:            {result.monthly_load_kwh:.1f} kWh/month")
    print(f"PV array:                 {result.pv_array_w:.0f} W")
    print(f"Battery bank:             {result.battery_ah:.0f} Ah at {voltage:g} V")
    print(f"Inverter estimate:        {result.inverter_va:.0f} VA")
    print(f"MPPT output current est.: {result.controller_output_a:.1f} A")
    print("\nCable-drop helper (optional):")
    try:
        current = ask_float("DC cable current (A; Enter to skip): ", 0)
        if current > 0:
            length = ask_float("One-way cable length (m): ")
            drop = ask_float("Allowed voltage drop % [3]: ", 3)
            area = dc_cable_area_mm2(current, length, voltage, drop)
            print(f"Voltage-drop minimum copper area: {area:.2f} mm^2")
            print("Choose a standard size above this and verify ampacity and protection.")
    except ValueError as exc:
        print(f"Cable estimate skipped: {exc}")
    print("\nWARNING: preliminary estimates only. Verify module Voc/Isc, controller limits,"
          " battery chemistry, surge loads, cable ampacity, protection, temperature,"
          " and local electrical standards before any installation.")


if __name__ == "__main__":
    main()
