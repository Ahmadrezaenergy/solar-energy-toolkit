"""Command-line demo for Solar Energy Toolkit."""

from solar_calculator import estimate_system


def main() -> None:
    print("Solar Energy Toolkit — educational estimator")
    print("Enter appliance details. Press Enter at appliance name to finish.\n")

    appliances = []
    while True:
        name = input("Appliance name: ").strip()
        if not name:
            break
        try:
            watts = float(input("Rated power (W): "))
            hours = float(input("Hours used per day: "))
            appliances.append((name, watts, hours))
        except ValueError:
            print("Please enter valid numbers. This appliance was skipped.\n")

    if not appliances:
        print("No appliances entered.")
        return

    try:
        sun_hours = float(input("Peak sun hours per day (e.g. 5): "))
        voltage = float(input("Battery-bank voltage (e.g. 12, 24, 48): "))
        days = float(input("Days of autonomy (default 1): ") or "1")
        result = estimate_system(appliances, sun_hours, voltage, autonomy_days=days)
    except ValueError as exc:
        print(f"Input error: {exc}")
        return

    print("\n--- Approximate results ---")
    print(f"Daily energy use:       {result.daily_load_wh:.0f} Wh/day")
    print(f"Suggested PV capacity:  {result.pv_array_w:.0f} W")
    print(f"Battery capacity:       {result.battery_ah:.0f} Ah at {voltage:g} V")
    print(f"Indicative inverter:    {result.inverter_va:.0f} VA")
    print("\nImportant: verify surge power, battery chemistry, temperature,")
    print("charge-controller limits, cable sizes, and protection before installation.")


if __name__ == "__main__":
    main()
