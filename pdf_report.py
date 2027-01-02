"""Branded PDF report generation for Solar Energy Toolkit."""
from datetime import date
from io import BytesIO
from html import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.graphics.shapes import Drawing, String, Rect, Circle, Line


NAVY = colors.HexColor("#12304A")
BLUE = colors.HexColor("#1677A8")
CYAN = colors.HexColor("#21A6A1")
PALE = colors.HexColor("#EAF2F7")
LIGHT = colors.HexColor("#F4F7FA")
MID = colors.HexColor("#6B7C8F")
DARK = colors.HexColor("#1F2937")


def _brand_logo():
    """Create a small vector logo; no external image asset is required."""
    drawing = Drawing(42 * mm, 19 * mm)
    drawing.add(Circle(8 * mm, 11 * mm, 4.0 * mm, fillColor=colors.HexColor("#F4B942"), strokeColor=None))
    for angle in range(0, 360, 45):
        import math
        rad = math.radians(angle)
        x1 = 8 * mm + 5.0 * mm * math.cos(rad)
        y1 = 11 * mm + 5.0 * mm * math.sin(rad)
        x2 = 8 * mm + 6.4 * mm * math.cos(rad)
        y2 = 11 * mm + 6.4 * mm * math.sin(rad)
        drawing.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#F4B942"), strokeWidth=1.2))
    drawing.add(Rect(2 * mm, 1.2 * mm, 13 * mm, 5.5 * mm, fillColor=BLUE, strokeColor=NAVY, strokeWidth=0.7))
    for x in (6.3, 10.6):
        drawing.add(Line(x * mm, 1.2 * mm, x * mm, 6.7 * mm, strokeColor=colors.white, strokeWidth=0.6))
    drawing.add(Line(2 * mm, 4 * mm, 15 * mm, 4 * mm, strokeColor=colors.white, strokeWidth=0.6))
    drawing.add(String(18 * mm, 11 * mm, "SOLAR", fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))
    drawing.add(String(18 * mm, 5.5 * mm, "ENERGY TOOLKIT", fontName="Helvetica", fontSize=5.8, fillColor=MID))
    return drawing


def _bar_chart(items, title, width=170 * mm, height=70 * mm, value_suffix=" kWh"):
    """Build a lightweight vector bar chart suitable for PDF printing."""
    drawing = Drawing(width, height)
    drawing.add(String(2, height - 10, title, fontName="Helvetica-Bold", fontSize=9, fillColor=NAVY))
    values = [max(0.0, float(value)) for _, value in items]
    max_value = max(values, default=0.0) or 1.0
    left, right, bottom, top = 28, width - 8, 18, height - 22
    plot_h = top - bottom
    drawing.add(Line(left, bottom, right, bottom, strokeColor=MID, strokeWidth=0.6))
    count = max(1, len(items))
    slot = (right - left) / count
    bar_w = min(18, slot * 0.55)
    for index, (label, value) in enumerate(items):
        value = max(0.0, float(value))
        bar_h = plot_h * value / max_value
        x = left + index * slot + (slot - bar_w) / 2
        drawing.add(Rect(x, bottom, bar_w, bar_h, fillColor=BLUE if index % 2 == 0 else CYAN, strokeColor=None))
        drawing.add(String(x + bar_w / 2, bottom + bar_h + 3, f"{value:.2f}", textAnchor="middle", fontName="Helvetica", fontSize=6.5, fillColor=DARK))
        short_label = str(label)[:16]
        drawing.add(String(x + bar_w / 2, 6, short_label, textAnchor="middle", fontName="Helvetica", fontSize=6, fillColor=MID))
    drawing.add(String(2, height - 22, "Values:" + value_suffix, fontName="Helvetica", fontSize=6.5, fillColor=MID))
    return drawing


def _page_chrome(canvas, doc):
    canvas.saveState()
    page_w, page_h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, page_h - 5 * mm, page_w, 5 * mm, stroke=0, fill=1)
    canvas.setStrokeColor(colors.HexColor("#D7E1E8"))
    canvas.line(16 * mm, 13 * mm, page_w - 16 * mm, 13 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MID)
    canvas.drawString(16 * mm, 8 * mm, "Solar Energy Toolkit  |  Preliminary engineering estimate")
    canvas.drawRightString(page_w - 16 * mm, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf_report(report_data):
    """Generate a branded, multi-page preliminary PV design PDF in memory."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm,
        topMargin=17 * mm, bottomMargin=19 * mm,
        title="Solar Energy Toolkit — Preliminary PV Design Report",
        author="Solar Energy Toolkit",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BrandTitle", parent=styles["Title"], alignment=TA_LEFT,
                              textColor=NAVY, fontSize=20, leading=23, spaceAfter=2))
    styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], textColor=MID,
                              fontSize=9, leading=12))
    styles.add(ParagraphStyle(name="SectionBrand", parent=styles["Heading2"], textColor=NAVY,
                              fontSize=12, leading=15, spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name="SmallBrand", parent=styles["BodyText"], fontSize=7.5,
                              leading=10, textColor=MID))
    styles.add(ParagraphStyle(name="BodyBrand", parent=styles["BodyText"], fontSize=8.5,
                              leading=11, textColor=DARK))

    project = escape(str(report_data.get("project_name") or "Solar PV System Design"))
    client = escape(str(report_data.get("client_name") or "Not specified"))
    location = escape(str(report_data.get("project_location") or "Not specified"))
    designer = escape(str(report_data.get("designer_name") or "Not specified"))
    project_id = escape(str(report_data.get("project_id") or "Not specified"))
    revision = escape(str(report_data.get("project_revision") or "Rev 0"))
    design_stage = escape(str(report_data.get("design_stage") or "Not specified"))
    project_notes = escape(str(report_data.get("project_notes") or "No additional project notes."))
    module = report_data["module"]

    story = []
    brand_header = Table(
        [[_brand_logo(), Paragraph("PRELIMINARY PV SYSTEM<br/><font color='#1677A8'>DESIGN REPORT</font>", styles["BrandTitle"])]],
        colWidths=[48 * mm, 122 * mm],
    )
    brand_header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -1), 1.2, CYAN),
    ]))
    story += [brand_header, Spacer(1, 8)]
    metadata_rows = [
        ["PROJECT", Paragraph(project, styles["BodyBrand"]), "DATE", date.today().isoformat()],
        ["PROJECT ID", Paragraph(project_id, styles["BodyBrand"]), "REVISION", Paragraph(revision, styles["BodyBrand"])],
        ["PREPARED FOR", Paragraph(client, styles["BodyBrand"]), "LOCATION", Paragraph(location, styles["BodyBrand"])],
        ["PREPARED BY", Paragraph(designer, styles["BodyBrand"]), "STAGE", Paragraph(design_stage, styles["BodyBrand"])],
        ["PV MODULE", Paragraph(escape(str(module.get("model", "Not specified"))), styles["BodyBrand"]), "REPORT", "Preliminary"],
    ]
    meta = Table(metadata_rows, colWidths=[25 * mm, 61 * mm, 22 * mm, 62 * mm])
    meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), PALE), ("BACKGROUND", (2, 0), (2, -1), PALE),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY), ("TEXTCOLOR", (2, 0), (2, -1), NAVY),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7E1E8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [meta, Spacer(1, 5), Paragraph("PROJECT NOTES / SCOPE", styles["SectionBrand"]), Paragraph(project_notes or "No additional project notes.", styles["BodyBrand"]), Spacer(1, 4), Paragraph("1. System sizing summary", styles["SectionBrand"])]

    summary_rows = [["DESIGN PARAMETER", "ESTIMATED VALUE"]] + [
        ["Daily energy consumption", f"{report_data['daily_wh']:,.1f} Wh/day"],
        ["Monthly energy consumption", f"{report_data['monthly_kwh']:,.2f} kWh/month"],
        ["PV array estimate", f"{report_data['pv_w']:,.1f} W"],
        ["Battery capacity estimate", f"{report_data['battery_ah']:,.1f} Ah at {report_data['battery_v']} V"],
        ["Inverter estimate", f"{report_data['inverter_va']:,.1f} VA"],
        ["MPPT output current estimate", f"{report_data['controller_a']:,.2f} A"],
    ]
    story.append(Table(summary_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
    ])))

    battery_bank = report_data.get("battery_bank")
    if battery_bank:
        story += [Paragraph("2. Battery bank configuration", styles["SectionBrand"])]
        battery_rows = [
            ["CONFIGURATION ITEM", "ESTIMATED VALUE"],
            ["Batteries in series", str(battery_bank["series_batteries"])],
            ["Parallel strings", str(battery_bank["parallel_strings"])],
            ["Total battery units", str(battery_bank["total_batteries"])],
            ["Installed capacity", f'{battery_bank["installed_capacity_ah"]:,.1f} Ah'],
            ["Nominal bank energy", f'{battery_bank["nominal_energy_kwh"]:,.2f} kWh'],
            ["Usable energy at selected DoD", f'{battery_bank["usable_energy_kwh"]:,.2f} kWh'],
        ]
        story.append(Table(battery_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])))
        story.append(Paragraph("This is a preliminary arithmetic arrangement. Verify chemistry-specific limits, BMS compatibility, charge/discharge current, balancing and protection against the exact battery documentation.", styles["SmallBrand"]))
        battery_current = report_data.get("battery_current")
        if battery_current:
            story.append(Spacer(1, 5))
            story.append(Paragraph("Battery current-limit check", styles["BodyBrand"]))
            current_rows = [
                ["PARAMETER", "ESTIMATED VALUE"],
                ["Selected chemistry", escape(str(report_data.get("battery_chemistry") or "Not specified"))],
                ["Maximum charge rate (datasheet)", f'{battery_current["charge_c_rate"]:.2f} C'],
                ["Maximum charge current", f'{battery_current["maximum_charge_current_a"]:,.1f} A'],
                ["Maximum continuous discharge rate (datasheet)", f'{battery_current["discharge_c_rate"]:.2f} C'],
                ["Maximum continuous discharge current", f'{battery_current["maximum_discharge_current_a"]:,.1f} A'],
                ["Estimated peak-load discharge current", f'{battery_current["required_discharge_current_a"]:,.1f} A'],
                ["Discharge current check", "WITHIN ENTERED LIMIT" if battery_current["discharge_within_limit"] else "EXCEEDS ENTERED LIMIT"],
            ]
            story.append(Table(current_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("C-rate limits must be copied from the exact battery datasheet. This preliminary comparison does not verify BMS peak limits, temperature derating, charge-source capability, cables or protection.", styles["SmallBrand"]))

        battery_cable = report_data.get("battery_cable")
        if battery_cable:
            story.append(Spacer(1, 5))
            story.append(Paragraph("Battery DC cable and fuse screening", styles["BodyBrand"]))
            cable_rows = [
                ["PARAMETER", "ESTIMATED VALUE"],
                ["Minimum copper area by voltage drop", f'{battery_cable["minimum_area_mm2"]:.2f} mm²'],
                ["Next standard copper size", f'{battery_cable["selected_area_mm2"]:g} mm²'],
                ["Calculated voltage drop", f'{battery_cable["actual_drop_percent"]:.2f}%'],
                ["Derated cable ampacity entered", f'{battery_cable["derated_cable_ampacity_a"]:.1f} A'],
                ["Candidate fuse rating", f'{battery_cable["suggested_fuse_a"]} A' if battery_cable["suggested_fuse_a"] else "No suitable candidate"],
            ]
            if battery_cable["fuse_check"] is not None:
                cable_rows.append(["Selected fuse screening", "PASS" if battery_cable["fuse_check"]["screen_pass"] else "FAIL"])
            story.append(Table(cable_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("Preliminary screening only. Cable ampacity must be entered after installation and temperature derating. Final fuse selection must verify DC voltage rating, interrupting capacity, time-current characteristics, battery fault current, conductor protection and applicable standards.", styles["SmallBrand"]))

        grounding = report_data.get("grounding")
        if grounding:
            story.append(Spacer(1, 5))
            story.append(Paragraph("Grounding and earthing screening", styles["BodyBrand"]))
            grounding_rows = [
                ["CHECK", "RESULT / VALUE"],
                ["Soil resistivity entered", f'{grounding["soil_resistivity_ohm_m"]:.1f} ohm-m'],
                ["Wenner spacing / measured R", f'{report_data.get("wenner", {}).get("spacing_m", 0):.3f} m / {report_data.get("wenner", {}).get("measured_resistance_ohm", 0):.3f} ohm'],
                ["Wenner apparent resistivity", f'{report_data.get("wenner", {}).get("apparent_resistivity_ohm_m", grounding["soil_resistivity_ohm_m"]):.1f} ohm-m'],
                ["Single vertical rod estimate", f'{grounding["estimated_single_rod_resistance_ohm"]:.2f} ohm'],
                ["Project / code electrode target", f'{grounding["target_resistance_ohm"]:.2f} ohm'],
                ["Electrode resistance screen", "PASS" if grounding["checks"]["electrode_resistance_pass"] else "FAIL"],
                ["PE installed / required section", f'{grounding["pe_installed_mm2"]:g} / {grounding["pe_required_mm2"]:g} mm2'],
                ["PE conductor size screen", "PASS" if grounding["checks"]["protective_earth_conductor_pass"] else "FAIL"],
                ["Bonding measured / limit", f'{grounding["bonding_continuity_ohm"]:.3f} / {grounding["bonding_limit_ohm"]:.3f} ohm'],
                ["Bonding continuity screen", "PASS" if grounding["checks"]["bonding_continuity_pass"] else "FAIL"],
            ]
            story.append(Table(grounding_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("Wenner apparent resistivity uses shallow-electrode approximation rho=2*pi*a*R. Single-rod estimate assumes uniform soil and does not model electrode arrays, touch/step voltage, fault-loop impedance, lightning protection or code compliance. All PE minimums, electrode targets and bonding limits are user-entered from the applicable standard / project specification.", styles["SmallBrand"]))
        ac_cable = report_data.get("ac_cable")
        if ac_cable:
            story.append(Spacer(1, 5))
            story.append(Paragraph("AC cable voltage-drop screening", styles["BodyBrand"]))
            ac_rows = [
                ["PARAMETER", "CALCULATED VALUE"],
                ["Circuit / nominal voltage", f'{ac_cable["phase"]} / {ac_cable["voltage_v"]:.1f} V'],
                ["Design current / one-way length", f'{ac_cable["current_a"]:.1f} A / {ac_cable["one_way_length_m"]:.1f} m'],
                ["Conductor area / temperature", f'{ac_cable["conductor_area_mm2"]:g} mm² / {ac_cable["conductor_temperature_c"]:.1f} °C'],
                ["Power factor / resistance", f'{ac_cable["power_factor"]:.2f} / {ac_cable["resistance_ohm_per_km"]:.4f} Ω/km'],
                ["Voltage drop", f'{ac_cable["voltage_drop_v"]:.2f} V ({ac_cable["voltage_drop_percent"]:.2f}%)'],
                ["Voltage-drop screen", "PASS" if ac_cable["voltage_drop_pass"] else "EXCEEDS ENTERED LIMIT"],
                ["Entered derated ampacity / screen", f'{ac_cable["derated_ampacity_a"]:.1f} A / {"PASS" if ac_cable["ampacity_pass"] else "FAIL"}'],
            ]
            story.append(Table(ac_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("AC voltage-drop estimate uses copper resistance temperature correction and optional user-entered cable reactance. Ampacity is user-supplied after derating. This is not a cable selection or wiring-code compliance approval.", styles["SmallBrand"]))

        ac_short_circuit = report_data.get("ac_short_circuit")
        if ac_short_circuit:
            story.append(Spacer(1, 5))
            story.append(Paragraph("AC short-circuit withstand screening", styles["BodyBrand"]))
            sc_rows = [
                ["PARAMETER", "CALCULATED VALUE"],
                ["Prospective fault current / clearing time", f'{ac_short_circuit["prospective_fault_current_a"]:.1f} A / {ac_short_circuit["clearing_time_s"]:.3f} s'],
                ["Conductor area / k-factor", f'{ac_short_circuit["conductor_area_mm2"]:g} mm² / {ac_short_circuit["k_factor"]:g}'],
                ["Allowable adiabatic fault current", f'{ac_short_circuit["allowable_fault_current_a"]:.1f} A'],
                ["Required I²t / conductor limit", f'{ac_short_circuit["required_i2t_a2s"]:.1f} / {ac_short_circuit["conductor_i2t_limit_a2s"]:.1f} A²s'],
                ["Conductor withstand", "PASS" if ac_short_circuit["conductor_withstand_pass"] else "FAIL"],
                ["Device breaking capacity", f'{ac_short_circuit["device_breaking_capacity_ka"]:.2f} kA — {"PASS" if ac_short_circuit["device_breaking_capacity_pass"] else "FAIL"}'],
                ["Device / system maximum voltage", f'{ac_short_circuit["device_voltage_rating_v"]:.1f} / {ac_short_circuit["system_max_voltage_v"]:.1f} V — {"PASS" if ac_short_circuit["device_voltage_rating_pass"] else "FAIL"}'],
            ]
            story.append(Table(sc_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("Screening applies the adiabatic I²t ≤ k²S² relation. Fault current, clearing time and k-factor must be verified from the actual system study, conductor data and protective-device curves. It does not verify selectivity, peak making capacity or current-limiting let-through energy.", styles["SmallBrand"]))

        dc_protection = report_data.get("dc_protection")
        if dc_protection:
            story.append(Spacer(1, 5))
            story.append(Paragraph("DC protective device rating checks", styles["BodyBrand"]))
            protection_rows = [
                ["CHECK", "RESULT / VALUE"],
                ["Maximum system DC voltage", f'{dc_protection["system_max_voltage_v"]:,.1f} V'],
                ["Protective device DC voltage rating", f'{dc_protection["device_voltage_rating_v"]:,.1f} V'],
                ["Device voltage rating", "PASS" if dc_protection["voltage_rating_pass"] else "FAIL"],
                ["Design current / device / cable coordination", "PASS" if dc_protection["current_coordination_pass"] else "FAIL"],
                ["Prospective fault current", f'{dc_protection["prospective_fault_current_a"]:,.0f} A'],
                ["Device DC breaking capacity", f'{dc_protection["device_breaking_capacity_a"]:,.0f} A'],
                ["Interrupting capacity", "PASS" if dc_protection["interrupting_capacity_pass"] else "NOT VERIFIED / FAIL"],
                ["Overall preliminary screen", "PASS" if dc_protection["overall_screen_pass"] else "NOT VERIFIED / FAIL"],
            ]
            story.append(Table(protection_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E1E8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])))
            story.append(Paragraph("Ratings must be taken from manufacturer datasheets. This screen does not establish compliance with electrical codes, DC arc interruption suitability, polarity, selectivity, battery fault-current accuracy or approved pole-series wiring.", styles["SmallBrand"]))

    story += [Paragraph("3. Energy profile", styles["SectionBrand"])]
    load_items = []
    for item in report_data["loads"]:
        label = str(item.get("Appliance", "Load"))
        energy_kwh = float(item["Quantity"]) * float(item["Power (W)"]) * float(item["Hours/day"]) / 1000
        load_items.append((label, energy_kwh))
    if load_items:
        story.append(_bar_chart(load_items[:10], "Estimated daily energy by appliance (kWh/day)", value_suffix=" kWh/day"))
    pv_daily_kwh = float(report_data["pv_w"]) * float(report_data["sun_hours"]) * float(report_data["pv_eff"]) / 1000
    load_daily_kwh = float(report_data["daily_wh"]) / 1000
    story.append(_bar_chart(
        [("Daily load", load_daily_kwh), ("PV estimate", pv_daily_kwh)],
        "Daily energy comparison — PV estimate is a simplified model",
        height=62 * mm,
    ))
    story.append(Paragraph(
        "PV energy is estimated as array nameplate power × peak sun hours × the entered system-efficiency factor. "
        "It is a simplified planning estimate, not an hourly production simulation or a weather forecast.",
        styles["SmallBrand"],
    ))

    story += [Paragraph("4. Electrical loads", styles["SectionBrand"])]
    load_rows = [["Appliance", "Quantity", "Unit power (W)", "Hours/day", "Energy (Wh/day)"]]
    for item in report_data["loads"]:
        load_rows.append([
            Paragraph(escape(str(item["Appliance"])), styles["BodyBrand"]),
            str(item["Quantity"]), f"{float(item['Power (W)']):,.1f}",
            f"{float(item['Hours/day']):,.1f}",
            f"{float(item['Quantity']) * float(item['Power (W)']) * float(item['Hours/day']):,.1f}",
        ])
    story.append(Table(load_rows, repeatRows=1, colWidths=[47 * mm, 20 * mm, 30 * mm, 25 * mm, 48 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7E1E8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5), ("PADDING", (0, 0), (-1, -1), 5),
    ])))

    story += [Paragraph("5. Selected PV module", styles["SectionBrand"])]
    module_rows = [
        ["Manufacturer / model", f"{module.get('manufacturer', '')} {module.get('model', '')}"],
        ["Rated power", f"{module['pmax_w']} W"],
        ["Vmp / Imp", f"{module['vmp_v']} V / {module['imp_a']} A"],
        ["Voc / Isc", f"{module['voc_v']} V / {module['isc_a']} A"],
        ["Maximum system voltage", f"{module['max_system_voltage_v']} V"],
        ["Thermal rating", f"{module.get('thermal_rating_type', '')} {module.get('thermal_rating_c', '')} ± {module.get('thermal_rating_tolerance_c', '')} °C"],
    ]
    story.append(Table(module_rows, colWidths=[65 * mm, 105 * mm], style=TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7E1E8")),
        ("BACKGROUND", (0, 0), (0, -1), PALE), ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 5), ("FONTSIZE", (0, 0), (-1, -1), 8),
    ])))

    pv = report_data.get("string_result")
    if pv:
        story += [Paragraph("6. PV string and array calculation", styles["SectionBrand"])]
        pv_rows = [["Parameter", "Calculated value"],
            ["Modules in series × parallel strings", f"{pv['series_modules']} × {pv['parallel_strings']}"],
            ["Total modules / array power", f"{pv['total_modules']} / {pv['array_power_w']:,.1f} W"],
            ["String Vmp / STC Voc", f"{pv['string_vmp_v']:,.2f} V / {pv['string_voc_stc_v']:,.2f} V"],
            ["Array Imp / Isc", f"{pv['array_imp_a']:,.2f} A / {pv['array_isc_a']:,.2f} A"],
            ["Cold-corrected string Voc", f"{pv['voc_cold_v']:,.2f} V"]]
        if pv.get("vmp_temp_check_available"):
            pv_rows.append(["Hot-corrected string Vmp", f"{pv['vmp_hot_v']:,.2f} V"])
        story.append(Table(pv_rows, colWidths=[85 * mm, 85 * mm], style=TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7E1E8")),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("PADDING", (0, 0), (-1, -1), 5), ("FONTSIZE", (0, 0), (-1, -1), 8),
        ])))

    story += [
        Paragraph("7. Design assumptions and limitations", styles["SectionBrand"]),
        Paragraph(
            f"Peak sun hours: {report_data['sun_hours']} h/day; PV system efficiency: {report_data['pv_eff']}; "
            f"battery autonomy: {report_data['autonomy']} day(s); usable battery DoD: {report_data['dod']}; "
            f"inverter efficiency: {report_data['inv_eff']}.",
            styles["BodyBrand"],
        ),
        Spacer(1, 6),
        Paragraph(
            "<b>Important engineering notice:</b> This document contains preliminary estimates only. "
            "It is not a certified electrical design or safety approval. Verify exact manufacturer datasheets, "
            "site conditions, temperature extremes, MPPT operating limits, cable ampacity and voltage drop, "
            "protective devices, battery charge limits, grounding, installation method and applicable local codes "
            "before procurement or installation.",
            styles["SmallBrand"],
        ),
    ]
    doc.build(story, onFirstPage=_page_chrome, onLaterPages=_page_chrome)
    return buffer.getvalue()
