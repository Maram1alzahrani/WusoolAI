"""Central configuration: paths, region names, road speeds and demand assumptions.

Every number that is an assumption (not read from a dataset) is marked ASSUMPTION and
documented in docs/MODEL_CARD.md.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
ARTIFACTS = ROOT / "artifacts"

SEED = 7

# Saudi Arabia bounding box (lon_min, lat_min, lon_max, lat_max)
KSA_BBOX = (34.4, 16.3, 55.7, 32.2)

# Analysis grid: 0.01 degree (~1.1 km x 1.0 km at 24N). WorldPop 100 m cells are summed into it.
GRID_DEG = 0.01

# 13 administrative regions. key -> (English, Arabic, census name, geoBoundaries ADM1 name)
REGIONS = {
    "riyadh": ("Riyadh", "الرياض", "Ar Riyadh", "Riyadh Region"),
    "makkah": ("Makkah", "مكة المكرمة", "Makkah Al Mukarramah", "Makkah Region"),
    "madinah": ("Madinah", "المدينة المنورة", "Al Madinah Al Munawwarah", "Al Madinah Region"),
    "qassim": ("Al-Qassim", "القصيم", "Al Qaseem", "Al-Qassim Region"),
    "eastern": ("Eastern Province", "المنطقة الشرقية", "Eastern Region", "Eastern Region"),
    "asir": ("Asir", "عسير", "Aseer", "'Asir Region"),
    "tabuk": ("Tabuk", "تبوك", "Tabuk", "Tabuk Region"),
    "hail": ("Hail", "حائل", "Hail", "Hayel Region"),
    "northern": ("Northern Borders", "الحدود الشمالية", "Northern Borders", "Northern Borders Region"),
    "jazan": ("Jazan", "جازان", "Jazan", "Jazan Region"),
    "najran": ("Najran", "نجران", "Najran", "Najran Region"),
    "bahah": ("Al-Bahah", "الباحة", "Al Bahah", "Al Bahah Region"),
    "jawf": ("Al-Jawf", "الجوف", "Al Jawf", "Al Jawf Region"),
}

# Official hospital counts, GASTAT "Healthcare Establishments and Workforce Statistics 2023"
# (all sectors, based on MOH 2023 data). National total and the regions whose bar labels are
# legible in the publication. Used to measure OpenStreetMap completeness.
GASTAT_HOSPITALS_2023 = {
    "total": 499, "riyadh": 109, "makkah": 95, "eastern": 84, "madinah": 32,
    "qassim": 25, "najran": 16, "jawf": 15, "bahah": 10,
}

# Free-flow road speeds by OSM highway class, km/h. ASSUMPTION: conservative values below typical posted
# limits for each class; a way's own `maxspeed` tag overrides the class default (see network/osm_graph.py).
ROAD_SPEED_KMH = {
    "motorway": 110, "motorway_link": 60, "trunk": 95, "trunk_link": 55,
    "primary": 80, "primary_link": 50, "secondary": 65, "secondary_link": 45,
    "tertiary": 50, "tertiary_link": 40, "unclassified": 40, "residential": 30,
    "living_street": 15, "service": 20, "road": 30, "track": 20,
}
DRIVABLE = set(ROAD_SPEED_KMH)

# Annual healthcare visits per person, GASTAT Healthcare Statistics Publication 2024 (National Health
# Survey + Woman and Child Health Survey 2024): children under 15 Saudi 2.7 / non-Saudi 2.2;
# 15+ Saudi 2.6 / non-Saudi 1.2.
VISITS_PER_PERSON = {
    ("child", "Saudi"): 2.7, ("child", "Non-Saudi"): 2.2,
    ("adult", "Saudi"): 2.6, ("adult", "Non-Saudi"): 1.2,
}
# ASSUMPTION: relative uplift for 65+ within the adult rate (international PHC utilisation is roughly
# 1.5-2x the adult mean for older people). Exposed in the scenario API so planners can change it.
ELDERLY_UPLIFT = 1.6

# Access standards (minutes of driving). ASSUMPTION aligned with common planning norms:
# primary care within 15 minutes in cities, hospital within 30 minutes; 60 minutes is the rural ceiling.
PHC_STANDARD_MIN = 15
HOSPITAL_STANDARD_MIN = 30
RURAL_CEILING_MIN = 60
