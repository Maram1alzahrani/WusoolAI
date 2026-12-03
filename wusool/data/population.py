"""Population and healthcare demand on a 0.01 degree grid.

* WorldPop 2020 constrained (100 m, built-settlement mask) gives the *spatial pattern*.
* The 2022 Saudi Census (GASTAT, via the KAPSARC portal) gives the *level and structure*:
  each governorate's grid cells are rescaled so they sum to its census population, and the
  governorate's age x nationality mix sets its visits-per-person rate.
* Demand (expected visits per year) = population x governorate visit rate, using GASTAT 2024
  survey rates by age band and nationality (config.VISITS_PER_PERSON).
"""
from __future__ import annotations

import json
import logging
import re

import numpy as np
import pandas as pd
import rasterio
from matplotlib.path import Path as MplPath

from wusool.config import DATA_PROCESSED, DATA_RAW, ELDERLY_UPLIFT, GRID_DEG, REGIONS, VISITS_PER_PERSON

log = logging.getLogger(__name__)

# geoBoundaries ADM2 name -> census name, where spelling differs
ADM2_TO_CENSUS = {"Abqaiq": "Buqayq", "Riyadh": "Ar Riyadh", "Jiddah": "Jeddah"}
# census governorates with no ADM2 polygon: assign to the polygon that contains their seat
CENSUS_SEATS = {"Ad Dammam": (50.103, 26.420), "Al Muwayh": (41.758, 22.433)}

CENSUS_REGION_TO_KEY = {v[2]: k for k, v in REGIONS.items()}


def _norm(s: str) -> str:
    s = s.replace(" Governorate", "")
    return ADM2_TO_CENSUS.get(s, s)


def load_census() -> pd.DataFrame:
    c = pd.read_csv(DATA_RAW / "census" / "population_by_age_gender_governorate.csv", encoding="utf-8-sig")
    lo = c["age_group"].str.extract(r"^(\d+)")[0].astype(int)
    c["band"] = np.where(lo < 15, "child", np.where(lo < 65, "adult", "elderly"))
    c["region_key"] = c["region"].map(CENSUS_REGION_TO_KEY)
    return c


def governorate_table(c: pd.DataFrame | None = None, elderly_uplift: float = ELDERLY_UPLIFT) -> pd.DataFrame:
    c = load_census() if c is None else c
    rate = []
    for _, r in c.iterrows():
        band = "adult" if r.band == "elderly" else r.band
        v = VISITS_PER_PERSON[(band, r.nationality)]
        rate.append(v * (elderly_uplift if r.band == "elderly" else 1.0))
    c = c.assign(visits=c.population * np.asarray(rate))
    g = c.groupby(["region_key", "governorate"]).agg(
        population=("population", "sum"), visits=("visits", "sum")).reset_index()
    piv = c.pivot_table(index="governorate", columns="band", values="population", aggfunc="sum").fillna(0)
    nat = c.pivot_table(index="governorate", columns="nationality", values="population", aggfunc="sum").fillna(0)
    g = g.join(piv, on="governorate").join(nat, on="governorate")
    g["visits_per_person"] = g.visits / g.population
    g["elderly_share"] = g.elderly / g.population
    g["saudi_share"] = g.Saudi / g.population
    return g


def _paths(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [MplPath(np.asarray(p[0])) for p in polys]


def load_adm2():
    g = json.loads((DATA_RAW / "boundaries" / "geoBoundaries-SAU-ADM2.geojson").read_text())
    return [(_norm(f["properties"]["shapeName"]), _paths(f["geometry"])) for f in g["features"]]


def grid_population() -> pd.DataFrame:
    """Sum WorldPop 100 m pixels into GRID_DEG cells."""
    with rasterio.open(DATA_RAW / "worldpop" / "sau_ppp_2020_constrained.tif") as r:
        a = r.read(1).astype(np.float64)
        tr = r.transform
    a[a < 0] = 0
    k = int(round(GRID_DEG / tr.a))  # pixels per cell side (12)
    H, W = a.shape
    a = np.pad(a, ((0, (-H) % k), (0, (-W) % k)))
    blocks = a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).sum(axis=(1, 3))
    iy, ix = np.nonzero(blocks > 0)
    lon = tr.c + (ix + 0.5) * k * tr.a
    lat = tr.f + (iy + 0.5) * k * tr.e
    return pd.DataFrame({"lon": lon, "lat": lat, "wp_pop": blocks[iy, ix]})


def build_demand() -> pd.DataFrame:
    cells = grid_population()
    gov = governorate_table()
    pts = cells[["lon", "lat"]].values
    owner = np.full(len(cells), "", dtype=object)
    for name, paths in load_adm2():
        for p in paths:
            bb = p.get_extents()
            m = (owner == "") & (pts[:, 0] >= bb.x0) & (pts[:, 0] <= bb.x1) & (pts[:, 1] >= bb.y0) & (pts[:, 1] <= bb.y1)
            if m.any():
                hit = p.contains_points(pts[m])
                idx = np.where(m)[0][hit]
                owner[idx] = name
    # cells in a polygon hole near a census seat (Dammam is a hole in geoBoundaries ADM2)
    miss = owner == ""
    for cg, (x, y) in CENSUS_SEATS.items():
        near = miss & (np.hypot(pts[:, 0] - x, pts[:, 1] - y) < 0.35)
        owner[near] = cg
    # coastal / sliver cells outside every polygon: nearest assigned cell
    miss = owner == ""
    if miss.any():
        from scipy.spatial import cKDTree
        t = cKDTree(pts[~miss])
        _, j = t.query(pts[miss])
        owner[miss] = owner[~miss][j]
    # census governorates without a polygon take the polygon that contains their seat
    polys = dict(load_adm2())
    alias = {}
    for cg, (x, y) in CENSUS_SEATS.items():
        for name, paths in polys.items():
            if any(p.contains_point((x, y)) for p in paths):
                alias.setdefault(name, []).append(cg)
    cells["adm2"] = owner
    gidx = gov.set_index("governorate")
    rows = []
    for name, grp in cells.groupby("adm2"):
        members = [name] + [a for a in alias.get(name, []) if a != name]
        members = [m for m in members if m in gidx.index]
        if not members:
            continue
        sub = gidx.loc[members]
        pop, visits = sub.population.sum(), sub.visits.sum()
        w = grp.wp_pop / grp.wp_pop.sum()
        out = grp.assign(population=w * pop, demand=w * visits, governorate=members[0],
                         region=sub.region_key.iloc[0],
                         elderly_share=(sub.elderly.sum() / pop), saudi_share=(sub.Saudi.sum() / pop))
        rows.append(out)
    d = pd.concat(rows, ignore_index=True)
    leftover = set(gov.governorate) - set(d.governorate) - {m for v in alias.values() for m in v}
    # any census governorate still without cells: spread over its region in proportion to WorldPop
    for cg in leftover:
        r = gidx.loc[cg]
        m = d.region == r.region_key
        w = d.loc[m, "wp_pop"] / d.loc[m, "wp_pop"].sum()
        d.loc[m, "population"] += w * r.population
        d.loc[m, "demand"] += w * r.visits
    d = d[d.population > 0.5].reset_index(drop=True)
    d["cell_id"] = np.arange(len(d))
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    d.to_parquet(DATA_PROCESSED / "demand.parquet")
    gov.to_parquet(DATA_PROCESSED / "governorates.parquet")
    summary = {"cells": len(d), "population": float(d.population.sum()),
               "census_population": float(gov.population.sum()),
               "worldpop_2020_total": float(cells.wp_pop.sum()),
               "annual_visits": float(d.demand.sum()), "unassigned_governorates_spread": sorted(leftover),
               "seat_assigned": alias}
    (DATA_PROCESSED / "demand_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    log.info("demand %s", summary)
    return d


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    build_demand()
