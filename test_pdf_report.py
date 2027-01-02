from pdf_report import build_pdf_report


def sample_report_data():
    return {
        "project_name": "Test PV Project",
        "client_name": "Test Client",
        "project_location": "Kabul",
        "designer_name": "Test Engineer",
        "daily_wh": 1200,
        "monthly_kwh": 36,
        "pv_w": 400,
        "battery_ah": 100,
        "battery_v": 24,
        "inverter_va": 1000,
        "controller_a": 16.7,
        "loads": [
            {"Appliance": "LED lights", "Quantity": 4, "Power (W)": 10, "Hours/day": 5},
            {"Appliance": "Laptop", "Quantity": 1, "Power (W)": 60, "Hours/day": 5},
        ],
        "module": {
            "manufacturer": "Example", "model": "EX-400", "pmax_w": 400,
            "vmp_v": 40, "imp_a": 10, "voc_v": 48, "isc_a": 10.5,
            "max_system_voltage_v": 1000, "thermal_rating_type": "NMOT",
            "thermal_rating_c": 45, "thermal_rating_tolerance_c": 2,
        },
        "string_result": None,
        "sun_hours": 5,
        "pv_eff": 0.75,
        "autonomy": 1,
        "dod": 0.8,
        "inv_eff": 0.9,
    }


def test_branded_pdf_report_generates_valid_pdf_bytes():
    pdf = build_pdf_report(sample_report_data())
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 2500


def test_branded_pdf_report_handles_missing_project_metadata():
    data = sample_report_data()
    data.pop("project_name")
    data.pop("client_name")
    pdf = build_pdf_report(data)
    assert pdf.startswith(b"%PDF")
