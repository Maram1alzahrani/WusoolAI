"""Drive-time access from every populated cell to the nearest facility of each class.

* Cells and facilities are snapped to the nearest road-graph node. The off-network leg (cell centre
  or facility entrance to the road) is charged at 20 km/h along the straight line.
* One multi-source Dijkstra per facility class gives the time from every node to its nearest facility.
* Outputs per cell: minutes to nearest hospital / PHC / private clinic / EMS station, plus the
  region-level coverage table and the OSM completeness check against GASTAT.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from wusool.config import (ARTIFACTS, DATA_PROCESSED, GASTAT_HOSPITALS_2023, HOSPITAL_STANDARD_MIN,
                           PHC_STANDARD_MIN, REGIONS, RURAL_CEILING_MIN)

log = logging.getLogger(__name__)
OFFROAD_KMH = 20.0
SERVICE_CLASSES = ["hospital", "phc", "private_clinic", "ems"]
M_PER_DEG_LAT = 110_574.0


def _xy(lon, lat):
    return np.c_[np.asarray(lon) * 111_320.0 * np.cos(np.radians(24.0)), np.asarray(lat) * M_PER_DEG_LAT]


@dataclass
class Network:
    lon: np.ndarray
    lat: np.ndarray
    G: csr_matrix
    tree: cKDTree

    @classmethod
    def load(cls) -> "Network":
        d = np.load(DATA_PROCESSED / "graph.npz")
        n = len(d["lon"])
        u, v, t = d["u"], d["v"], d["time_s"].astype(np.float64)
        G = _min_parallel(u, v, t, n)
        return cls(d["lon"], d["lat"], G, cKDTree(_xy(d["lon"], d["lat"])))

    def snap(self, lon, lat):
        dist, idx = self.tree.query(_xy(lon, lat))
        return idx, dist / (OFFROAD_KMH / 3.6)  # seconds of off-network travel

    def nearest_time(self, src_nodes, src_offset_s=None, limit_s=np.inf):
        """Seconds from every node to the nearest source (multi-source Dijkstra via a super-source)."""
        n = self.G.shape[0]
        k = len(src_nodes)
        off = np.zeros(k) if src_offset_s is None else np.asarray(src_offset_s, dtype=float)
        S = csr_matrix((off + 1e-3, (np.zeros(k, dtype=int), np.asarray(src_nodes))), shape=(1, n))
        from scipy.sparse import bmat
        G2 = bmat([[csr_matrix((1, 1)), S], [csr_matrix((n, 1)), self.G]], format="csr")
        dist = dijkstra(G2, directed=True, indices=0, limit=limit_s)
        return dist[1:]


def _min_parallel(u, v, t, n):
    a, b = np.minimum(u, v), np.maximum(u, v)
    key = a.astype(np.int64) * n + b
    order = np.lexsort((t, key))
    key, t, a, b = key[order], t[order], a[order], b[order]
    first = np.r_[True, key[1:] != key[:-1]]
    a, b, t = a[first], b[first], t[first]
    return csr_matrix((np.r_[t, t], (np.r_[a, b], np.r_[b, a])), shape=(n, n))


def run() -> dict:
    net = Network.load()
    cells = pd.read_parquet(DATA_PROCESSED / "demand.parquet")
    fac = pd.read_parquet(DATA_PROCESSED / "facilities.parquet")
    cnode, coff = net.snap(cells.lon, cells.lat)
    cells["node"], cells["offroad_s"] = cnode, coff
    fnode, foff = net.snap(fac.lon, fac.lat)
    fac["node"], fac["offroad_s"] = fnode, np.minimum(foff, 600)
    for c in SERVICE_CLASSES:
        f = fac[fac.category == c]
        d = net.nearest_time(f.node.values, f.offroad_s.values, limit_s=6 * 3600)
        cells[f"t_{c}"] = np.minimum((d[cnode] + coff) / 60.0, 360.0).round(2)

    # region of each facility: nearest populated cell's region (facilities sit inside settlements)
    _, j = cKDTree(_xy(cells.lon, cells.lat)).query(_xy(fac.lon, fac.lat))
    fac["region"] = cells.region.values[j]
    fac["governorate"] = cells.governorate.values[j]
    cells.to_parquet(DATA_PROCESSED / "access.parquet")
    fac.to_parquet(DATA_PROCESSED / "facilities.parquet")

    rows = []
    for key, (en, ar, *_rest) in REGIONS.items():
        c = cells[cells.region == key]
        P = c.population.sum()
        w = c.population / P
        rows.append({
            "region": key, "name_en": en, "name_ar": ar, "population": round(P),
            "hospitals_osm": int((fac.region == key).mul(fac.category == "hospital").sum()),
            "hospitals_gastat_2023": GASTAT_HOSPITALS_2023.get(key),
            "phc_osm": int((fac.region == key).mul(fac.category == "phc").sum()),
            "mean_min_hospital": round(float((w * c.t_hospital).sum()), 1),
            "share_beyond_30_hospital": round(float(w[c.t_hospital > HOSPITAL_STANDARD_MIN].sum()), 4),
            "share_beyond_60_hospital": round(float(w[c.t_hospital > RURAL_CEILING_MIN].sum()), 4),
            "pop_beyond_30_hospital": round(float(c.population[c.t_hospital > HOSPITAL_STANDARD_MIN].sum())),
            "share_beyond_15_phc_osm": round(float(w[c.t_phc > PHC_STANDARD_MIN].sum()), 4),
            "mean_min_ems": round(float((w * c.t_ems).sum()), 1),
        })
    reg = pd.DataFrame(rows)
    reg["osm_completeness"] = (reg.hospitals_osm / reg.hospitals_gastat_2023).round(3)
    reg.to_parquet(DATA_PROCESSED / "regions.parquet")
    P = cells.population.sum()
    nat = {
        "population": round(P),
        "mean_min_hospital": round(float((cells.population * cells.t_hospital).sum() / P), 1),
        "share_beyond_30_hospital": round(float(cells.population[cells.t_hospital > 30].sum() / P), 4),
        "share_beyond_60_hospital": round(float(cells.population[cells.t_hospital > 60].sum() / P), 4),
        "pop_beyond_30_hospital": round(float(cells.population[cells.t_hospital > 30].sum())),
        "hospitals_osm": int((fac.category == "hospital").sum()),
        "hospitals_gastat_2023": GASTAT_HOSPITALS_2023["total"],
        "phc_osm": int((fac.category == "phc").sum()),
        "phc_moh_2025": 2177,
        "median_snap_offroad_min": round(float(np.median(coff) / 60), 2),
    }
    out = {"national": nat, "regions": json.loads(reg.to_json(orient="records"))}
    ARTIFACTS.mkdir(exist_ok=True)
    (ARTIFACTS / "access_baseline.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log.info("national %s", nat)
    return out


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    run()
