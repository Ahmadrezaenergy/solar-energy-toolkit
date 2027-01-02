# Solar Energy Toolkit

An open-source Python toolkit for **preliminary solar PV system planning**. The goal is to make basic energy calculations transparent, testable, and understandable to students and practitioners.

## Current features (v0.3)
- Appliance-based daily energy calculation (Wh/day).
- Monthly energy estimate (kWh/month).
- Preliminary PV array sizing from peak-sun-hours and an overall efficiency assumption.
- Battery-bank capacity estimate for a selected autonomy period, nominal voltage, usable depth of discharge, and inverter efficiency.
- Preliminary series/parallel battery-bank configuration from individual battery voltage and Ah ratings, including installed and usable energy.
- Battery charge/discharge current estimates checked against user-entered C-rate limits from the exact manufacturer datasheet.
- Indicative inverter VA estimate using running load, power factor, and a surge factor.
- Preliminary MPPT controller output-current estimate.
- DC battery cable sizing by voltage drop with selection of the next standard copper cross-section.
- Preliminary fuse rating and cable ampacity coordination screening using user-entered derated ampacity.
- DC fuse/breaker/isolator rating checks for maximum system voltage, current coordination and prospective fault-current interrupting capacity.
- AC single-/three-phase cable voltage-drop estimate with copper temperature correction, optional reactance and user-entered derated ampacity screen.
- AC short-circuit adiabatic conductor withstand (I²t ≤ k²S²), device breaking-capacity and voltage-rating screening from user-supplied fault-study and datasheet values.
- Preliminary grounding screen: Wenner four-point apparent soil-resistivity calculation, single vertical earth-rod estimate, and user-defined PE conductor / bonding-continuity checks.
- Input validation and automated unit tests.

- In-app user guide and project-documentation metadata (project ID, revision, stage and notes) in the PDF report.

## Requirements
- Python 3.10 or newer
- Streamlit, Plotly and ReportLab (see `requirements.txt`)

## Run
```bash
python main.py
```

## Run tests
```bash
python -m unittest discover -s . -p "test_*.py" -v
```

## Calculation assumptions
- Default overall PV system efficiency: 75%.
- Default usable battery depth of discharge: 80%.
- Default inverter efficiency: 90%.
- Default MPPT output-current safety factor: 1.25.
- Default cable voltage-drop limit: 3%.

These are illustrative defaults, not universal design values. Adjust them using local solar-resource data and actual equipment datasheets.

## Important engineering limitations
This software is an educational preliminary estimator, **not** a certified design tool. It does not calculate fault current or protective-device clearing time, validate selectivity, peak making capacity or current-limiting let-through energy, cable ampacity or installation derating, grounding-system arrays, touch/step voltage, fault-loop impedance, lightning protection, or applicable electrical codes. AC cable voltage drop is an estimate based on entered conductor area, temperature, power factor and optional reactance; it is not a substitute for cable-manufacturer data or wiring rules. The cable calculation selects a standard cross-section by voltage drop and performs a preliminary ampacity/fuse screen; it must never be used alone to select conductors or protective devices. Have a qualified professional verify every real installation.

The Wenner soil-resistivity helper uses the shallow-electrode approximation rho = 2*pi*a*R; repeat field measurements at multiple spacings and directions are needed to characterize soil layering. The grounding estimate uses a simplified uniform-soil single-rod equation only. It does not calculate multiple-electrode interaction, grounding grids, touch/step voltage or fault-loop impedance. PE conductor minimums, electrode resistance targets and bonding test limits must be taken from the applicable local standard and project specification; the software supplies no universal pass threshold.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Please include calculation references, units, assumptions, and tests with engineering changes.

## Roadmap
See [ROADMAP.md](ROADMAP.md).

## License
MIT. See [LICENSE](LICENSE).
