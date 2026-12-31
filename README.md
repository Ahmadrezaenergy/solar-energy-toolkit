# Solar Energy Toolkit ☀️

An open-source, beginner-friendly toolkit for transparent first-pass solar PV and battery sizing. Built with Python and no third-party runtime dependencies.

**Status:** early prototype. Contributions, field feedback, and independent verification are welcome.

## What it does
- Calculates daily energy use from appliance power and operating hours.
- Estimates PV array power from peak-sun-hours and an explicit system-efficiency assumption.
- Estimates nominal battery capacity from autonomy, usable depth of discharge, and inverter efficiency.
- Gives a rough inverter VA estimate from connected running load and a configurable surge factor.
- Includes input validation and automated tests.

## Quick start
Requires Python 3.10+.

```bash
git clone https://github.com/Ahmadrezaenergy/solar-energy-toolkit.git
cd solar-energy-toolkit
python main.py
```

Run tests:
```bash
python -m unittest discover -s . -p "test_*.py" -v
```

## Example
For 2,000 Wh/day, 5 peak-sun-hours/day, and 75% assumed system efficiency:

- PV array estimate: about 533 W
- Battery for one day at 80% usable DoD, 90% inverter efficiency, and 24 V: about 116 Ah

These are simplified estimates, not a construction-ready design. Actual sizing must consider seasonal solar resource, temperature, shading, module/inverter/controller limits, battery chemistry and manufacturer limits, surge currents, cable voltage drop, protective devices, grounding, and local electrical rules.

## Project roadmap
See [ROADMAP.md](ROADMAP.md). Features are not considered complete until documented and tested.

## Safety and scope
This tool is for education and preliminary planning. It does not replace a site assessment, manufacturer datasheets, applicable electrical codes, or review by a qualified solar/electrical professional. Never use its output alone to select protection devices or cable sizes.

## Contributing
Please read [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports should include inputs, expected output, actual output, and Python version. Do not submit private customer data or exact home addresses.

## License
MIT — see [LICENSE](LICENSE).
