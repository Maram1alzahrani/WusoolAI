"""Build a drivable road graph for Saudi Arabia from an OpenStreetMap PBF extract.

Steps
1. Stream every way tagged with a drivable `highway` value (config.DRIVABLE) using pyosmium,
   keeping node ids and coordinates.
2. Keep ways with at least one node inside the Saudi bounding box, then drop nodes outside the
   Saudi land polygon (removes Bahrain, Qatar, UAE, Kuwait and Oman roads from the GCC extract).
3. Split ways at intersections (nodes shared by 2+ ways, plus way ends) and contract chains of
   degree-2 nodes into single edges whose weight is the summed travel time.
4. Keep the largest connected component. Edges are undirected: one-way restrictions change urban
   times by seconds, not the minutes this planning model resolves (documented limitation).

Output: data/processed/graph.npz with node lon/lat, edge endpoints, length (m) and time (s).
"""
from __future__ import annotations

import json
import logging
import time

import numpy as np
import osmium
from matplotlib.path import Path as MplPath
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from wusool.config import DATA_PROCESSED, DATA_RAW, DRIVABLE, KSA_BBOX, ROAD_SPEED_KMH

log = logging.getLogger(__name__)
R_EARTH = 6_371_000.0


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(a))


def _speed(tags) -> float:
    hw = tags.get("highway")
    base = ROAD_SPEED_KMH[hw]
    ms = tags.get("maxspeed")
    if ms:
        try:
            v = float(str(ms).split()[0])
            # posted limits are upper bounds; never exceed them, never go below half the class default
            return float(np.clip(v * 0.9, base * 0.5, base * 1.2))
        except ValueError:
            pass
    return float(base)


def read_ways(pbf: str):
    lon0, lat0, lon1, lat1 = KSA_BBOX
    ways_nodes, ways_speed = [], []
    coords: dict[int, tuple[float, float]] = {}
    fp = (osmium.FileProcessor(pbf)
          .with_locations()
          .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
          .with_filter(osmium.filter.KeyFilter("highway")))
    for w in fp:
        hw = w.tags.get("highway")
        if hw not in DRIVABLE:
            continue
        if w.tags.get("access") in {"private", "no"} or w.tags.get("area") == "yes":
            continue
        ids, inside = [], False
        for n in w.nodes:
            if not n.location.valid():
                continue
            x, y = n.location.lon, n.location.lat
            ids.append(n.ref)
            coords[n.ref] = (x, y)
            if lon0 <= x <= lon1 and lat0 <= y <= lat1:
                inside = True
        if inside and len(ids) >= 2:
            ways_nodes.append(np.asarray(ids, dtype=np.int64))
            ways_speed.append(_speed(w.tags))
    return ways_nodes, np.asarray(ways_speed), coords


def ksa_path() -> list[MplPath]:
    g = json.loads((DATA_RAW / "boundaries" / "geoBoundaries-SAU-ADM1_simplified.geojson").read_text())
    paths = []
    for f in g["features"]:
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        paths += [MplPath(np.asarray(p[0])) for p in polys]
    return paths


def inside_ksa(lon, lat, paths, buffer_deg=0.03):
    pts = np.c_[lon, lat]
    out = np.zeros(len(pts), dtype=bool)
    for p in paths:
        bb = p.get_extents()
        m = ~out & (pts[:, 0] >= bb.x0 - buffer_deg) & (pts[:, 0] <= bb.x1 + buffer_deg) \
            & (pts[:, 1] >= bb.y0 - buffer_deg) & (pts[:, 1] <= bb.y1 + buffer_deg)
        if m.any():
            out[m] = p.contains_points(pts[m], radius=buffer_deg)
    return out


def build_graph(pbf: str | None = None) -> dict:
    t0 = time.time()
    pbf = pbf or str(DATA_RAW / "osm" / "gcc-states-latest.osm.pbf")
    ways, speeds, coords = read_ways(pbf)
    log.info("read %d drivable ways, %d nodes in %.0fs", len(ways), len(coords), time.time() - t0)

    ids = np.fromiter(coords.keys(), dtype=np.int64, count=len(coords))
    xy = np.array([coords[i] for i in ids])
    del coords
    order = np.argsort(ids)
    ids, xy = ids[order], xy[order]
    keep = inside_ksa(xy[:, 0], xy[:, 1], ksa_path())
    log.info("nodes inside KSA: %d / %d", keep.sum(), len(keep))

    # node usage count -> intersections
    all_refs = np.concatenate(ways)
    pos = np.searchsorted(ids, all_refs)
    use = np.bincount(pos, minlength=len(ids))
    is_junction = use >= 2
    for w in ways:  # way ends are always graph nodes
        p = np.searchsorted(ids, w[[0, -1]])
        is_junction[p] = True

    eu, ev, elen, etime = [], [], [], []
    for w, sp in zip(ways, speeds):
        p = np.searchsorted(ids, w)
        k = keep[p]
        # split the way into runs of consecutive in-KSA nodes
        runs = np.split(p, np.where(~k)[0])
        for r in runs:
            r = r[keep[r]]
            if len(r) < 2:
                continue
            seg = haversine(xy[r[:-1], 0], xy[r[:-1], 1], xy[r[1:], 0], xy[r[1:], 1])
            cum = np.concatenate([[0.0], np.cumsum(seg)])
            j = np.where(is_junction[r])[0]
            j = np.unique(np.concatenate([[0], j, [len(r) - 1]]))
            for a, b in zip(j[:-1], j[1:]):
                L = cum[b] - cum[a]
                if L <= 0:
                    continue
                eu.append(r[a]); ev.append(r[b]); elen.append(L); etime.append(L / (sp / 3.6))
    eu, ev = np.asarray(eu), np.asarray(ev)
    elen, etime = np.asarray(elen, dtype=np.float32), np.asarray(etime, dtype=np.float32)

    # compact node index to used nodes only
    used = np.unique(np.concatenate([eu, ev]))
    remap = np.full(len(ids), -1, dtype=np.int64)
    remap[used] = np.arange(len(used))
    u, v = remap[eu], remap[ev]
    lon, lat = xy[used, 0].astype(np.float32), xy[used, 1].astype(np.float32)
    n = len(used)

    A = coo_matrix((np.ones(len(u)), (u, v)), shape=(n, n))
    ncomp, lab = connected_components(A, directed=False)
    big = np.argmax(np.bincount(lab))
    m_node = lab == big
    m_edge = m_node[u] & m_node[v]
    remap2 = np.full(n, -1, dtype=np.int64)
    remap2[m_node] = np.arange(m_node.sum())
    u, v = remap2[u[m_edge]], remap2[v[m_edge]]
    out = dict(lon=lon[m_node], lat=lat[m_node], u=u.astype(np.int32), v=v.astype(np.int32),
               length_m=elen[m_edge], time_s=etime[m_edge])
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(DATA_PROCESSED / "graph.npz", **out)
    stats = {"nodes": int(m_node.sum()), "edges": int(m_edge.sum()), "components_dropped": int(ncomp - 1),
             "node_share_in_main_component": float(m_node.mean()),
             "road_km": float(elen[m_edge].sum() / 1000), "seconds": round(time.time() - t0)}
    (DATA_PROCESSED / "graph_stats.json").write_text(json.dumps(stats, indent=2))
    log.info("graph %s", stats)
    return stats


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    build_graph()
