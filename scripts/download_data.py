"""Download every raw dataset Wusool uses (idempotent: existing files are kept).

All sources are public and licensed for reuse; see docs/DATA_CARD.md.
"""
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
GB = "https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/SAU"
FILES = {
    "osm/gcc-states-latest.osm.pbf": "https://download.geofabrik.de/asia/gcc-states-latest.osm.pbf",
    "worldpop/sau_ppp_2020_constrained.tif": "https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/SAU/sau_ppp_2020_constrained.tif",
    "health/hotosm_sau_health_facilities.parquet": "https://production-raw-data-api.s3.amazonaws.com/ISO3/SAU/_layers/osm/health_facilities.parquet",
    "census/population_by_age_gender_governorate.csv": "https://datasource.kapsarc.org/api/explore/v2.1/catalog/datasets/population-by-detailed-age-gender-governorate-nationality-and-region/exports/csv?delimiter=%2C",
    "gastat/healthcare_establishments_workforce_2023_en.pdf": "https://www.stats.gov.sa/documents/d/guest/healthcare-establishments-and-workforce-statistics-2023en-pdf",
    "boundaries/geoBoundaries-SAU-ADM1_simplified.geojson": f"{GB}/ADM1/geoBoundaries-SAU-ADM1_simplified.geojson",
    "boundaries/geoBoundaries-SAU-ADM2.geojson": f"{GB}/ADM2/geoBoundaries-SAU-ADM2.geojson",
    "geo/ne50.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
}


def main():
    for rel, url in FILES.items():
        out = RAW / rel
        if out.exists() and out.stat().st_size > 0:
            print("keep", rel)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        print("get ", rel, file=sys.stderr)
        req = urllib.request.Request(url, headers={"User-Agent": "wusool-data-pipeline"})
        with urllib.request.urlopen(req, timeout=600) as r, open(out, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    print("hand-labelled evaluation samples are versioned in data/raw/health/*_labelled.csv")


if __name__ == "__main__":
    main()
