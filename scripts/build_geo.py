"""Build web/geo.json for the map.

* countries: Saudi Arabia and neighbours, Natural Earth 1:50m admin-0 (public domain)
* regions: the 13 Saudi administrative regions, geoBoundaries ADM1 (ODbL), simplified to ~1 km
"""
import json
from pathlib import Path

from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
import sys; sys.path.insert(0, str(ROOT))
from wusool.config import REGIONS  # noqa: E402

BBOX = (30.0, 10.0, 62.0, 36.0)
ADM1_TO_KEY = {v[3]: k for k, v in REGIONS.items()}


def rings(geom, tol):
    g = shape(geom).simplify(tol, preserve_topology=True)
    polys = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
    for p in polys:
        xs, ys = p.exterior.xy
        if max(xs) < BBOX[0] or min(xs) > BBOX[2] or max(ys) < BBOX[1] or min(ys) > BBOX[3] or len(xs) < 5:
            continue
        yield [[round(x, 3), round(y, 3)] for x, y in zip(xs, ys)]


def main():
    ne = json.loads((ROOT / "data/raw/geo/ne50.geojson").read_text())
    countries = []
    for f in ne["features"]:
        p = f["properties"]
        rs = list(rings(f["geometry"], 0.02))
        if rs:
            countries.append({"iso": p["ADM0_A3"], "name_en": p["NAME_EN"], "name_ar": p["NAME_AR"],
                              "label": [p["LABEL_X"], p["LABEL_Y"]], "rings": rs})
    adm = json.loads((ROOT / "data/raw/boundaries/geoBoundaries-SAU-ADM1_simplified.geojson").read_text())
    regions = []
    for f in adm["features"]:
        key = ADM1_TO_KEY[f["properties"]["shapeName"]]
        c = shape(f["geometry"]).representative_point()
        regions.append({"key": key, "name_en": REGIONS[key][0], "name_ar": REGIONS[key][1],
                        "label": [round(c.x, 2), round(c.y, 2)], "rings": list(rings(f["geometry"], 0.01))})
    out = {"countries": countries, "regions": regions}
    (ROOT / "web/geo.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(len(countries), "countries,", len(regions), "regions,", (ROOT / "web/geo.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
