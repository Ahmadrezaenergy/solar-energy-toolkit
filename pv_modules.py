"""Seed catalogue of PV modules transcribed from manufacturer datasheets.

Electrical values are STC ratings. Always verify the exact regional datasheet
and revision against the physical module label before engineering use.
"""

PV_MODULES = {
    "Canadian Solar CS6W-590T (TOPHiKu6)": {
        "manufacturer": "Canadian Solar",
        "model": "CS6W-590T",
        "technology": "TOPCon monofacial",
        "pmax_w": 590,
        "vmp_v": 43.5,
        "imp_a": 13.57,
        "voc_v": 52.6,
        "isc_a": 14.06,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1500,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/2/2025/01/24183251/CS-Datasheet-TOPHiKu6_CS6W-T_v2.0C2_AU.pdf",
        "source_note": "Manufacturer datasheet, STC electrical data, 590T column.",
    },
    "Canadian Solar CS6W-600T (TOPHiKu6)": {
        "manufacturer": "Canadian Solar",
        "model": "CS6W-600T",
        "technology": "TOPCon monofacial",
        "pmax_w": 600,
        "vmp_v": 43.9,
        "imp_a": 13.68,
        "voc_v": 53.0,
        "isc_a": 14.18,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1500,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/2/2025/01/24183251/CS-Datasheet-TOPHiKu6_CS6W-T_v2.0C2_AU.pdf",
        "source_note": "Manufacturer datasheet, STC electrical data, 600T column.",
    },
    "Canadian Solar CS6.1-54TM-455H": {
        "manufacturer": "Canadian Solar",
        "model": "CS6.1-54TM-455H",
        "technology": "TOPCon",
        "pmax_w": 455,
        "vmp_v": 33.2,
        "imp_a": 13.72,
        "voc_v": 39.1,
        "isc_a": 14.61,
        "max_series_fuse_a": 25,
        "max_system_voltage_v": 1000,
        "datasheet": "https://static.csisolar.com/wp-content/uploads/sites/3/2025/08/18165947/CS-Datasheet-TOPHiKu6_All-Black_CS6.1-54TM-H_v1.4C25_F23_D2_TX.pdf",
        "source_note": "Manufacturer datasheet, STC electrical data, 455H column.",
    },
}
