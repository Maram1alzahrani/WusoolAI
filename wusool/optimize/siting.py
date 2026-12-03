"""Where should the next k facilities go? Robust maximal-coverage siting.

Problem (per region and service): choose k sites from a candidate set to maximise the annual
healthcare demand (visits) that moves inside the access standard T minutes and is not already
covered by an existing facility. This is the Maximal Covering Location Problem (Church & ReVelle 1974).

Solvers
* exact: mixed-integer programme solved with CBC (PuLP);
* greedy: lazy greedy on the coverage function, which is monotone submodular, so the greedy value is
  at least (1 - 1/e) of the optimum (Nemhauser et al. 1978). Used for scenarios and the API.

Uncertainty (why a single optimum is not enough)
Planning inputs are uncertain: WorldPop cell populations carry modelling error, populations grow
unevenly, and real driving speeds are below free-flow speeds. S scenarios sample
  - a per-cell demand multiplier  exp(N(0, 0.25^2)),
  - a per-governorate growth factor N(1, 0.06^2) (2022 -> about 2030 dispersion),
  - a network speed factor U(0.70, 1.00) applied to the whole drive time.
The robust plan maximises *expected* coverage over the scenarios (sample-average approximation, still
submodular). It is compared with the nominal plan on expected, 5th-percentile and regret metrics, and
each site gets a selection frequency (how often it is picked when each scenario is optimised alone).
"""
from __future__ import annotations

import heapq
import json
import logging
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import pulp
from scipy.sparse.csgraph import dijkstra

from wusool.access.travel import Network
from wusool.config import (ARTIFACTS, DATA_PROCESSED, HOSPITAL_STANDARD_MIN, PHC_STANDARD_MIN, REGIONS, SEED)

log = logging.getLogger(__name__)
STANDARD = {"hospital": HOSPITAL_STANDARD_MIN, "phc": PHC_STANDARD_MIN}
MIN_SPEED_FACTOR = 0.70
BLOCK_DEG = {"hospital": 0.08, "phc": 0.03}
MAX_CANDIDATES = 350


@dataclass
class CoverageModel:
    region: str
    service: str
    T: float
    cell_idx: np.ndarray          # cells (rows of access.parquet) that are currently uncovered
    demand: np.ndarray            # their annual visits
    population: np.ndarray
    cand_lon: np.ndarray
    cand_lat: np.ndarray
    cand_gov: np.ndarray
    cover: list = field(default_factory=list)   # per candidate: (cell positions, minutes)

    def sets(self, speed_factor: float = 1.0):
        """Cells covered by each candidate when drive times are divided by speed_factor."""
        lim = self.T * speed_factor
        return [pos[m <= lim] for pos, m in self.cover]


def build_candidates(cells: pd.DataFrame, service: str):
    """Demand-weighted centroids of uncovered demand, one per block of BLOCK_DEG degrees."""
    T = STANDARD[service]
    unc = cells[cells[f"t_{service}"] > T]
    if unc.empty:
        return pd.DataFrame(columns=["lon", "lat", "demand", "governorate"])
    b = BLOCK_DEG[service]
    key = (np.floor(unc.lon / b)).astype(int).astype(str) + "_" + (np.floor(unc.lat / b)).astype(int).astype(str)
    g = unc.assign(key=key, wx=unc.lon * unc.demand, wy=unc.lat * unc.demand).groupby("key").agg(
        wx=("wx", "sum"), wy=("wy", "sum"), demand=("demand", "sum"),
        governorate=("governorate", lambda s: s.mode().iat[0]))
    g["lon"], g["lat"] = g.wx / g.demand, g.wy / g.demand
    g = g[g.demand >= g.demand.quantile(0.2)] if len(g) > 50 else g
    return g.sort_values("demand", ascending=False).head(MAX_CANDIDATES).reset_index(drop=True)


def build_model(net: Network, cells: pd.DataFrame, region: str, service: str) -> CoverageModel:
    T = STANDARD[service]
    rc = cells[cells.region == region]
    cand = build_candidates(rc, service)
    unc = rc[rc[f"t_{service}"] > T]
    m = CoverageModel(region, service, T, unc.index.values, unc.demand.values, unc.population.values,
                      cand.lon.values, cand.lat.values, cand.governorate.values)
    if cand.empty:
        return m
    # regional subgraph keeps Dijkstra rows small
    pad = 0.6
    box = (net.lon >= rc.lon.min() - pad) & (net.lon <= rc.lon.max() + pad) & \
          (net.lat >= rc.lat.min() - pad) & (net.lat <= rc.lat.max() + pad)
    sub = np.where(box)[0]
    pos_in_sub = np.full(len(net.lon), -1)
    pos_in_sub[sub] = np.arange(len(sub))
    Gs = net.G[sub][:, sub]
    cnode, coff = net.snap(cand.lon.values, cand.lat.values)
    cs = pos_in_sub[cnode]
    un_sub = pos_in_sub[unc.node.values]
    off = unc.offroad_s.values
    lim = T / MIN_SPEED_FACTOR * 60
    for i0 in range(0, len(cs), 40):
        batch = cs[i0:i0 + 40]
        D = dijkstra(Gs, directed=False, indices=batch, limit=lim)
        for r, b in enumerate(batch):
            d = D[r, un_sub] + off + coff[i0 + r]
            ok = (un_sub >= 0) & np.isfinite(d) & (d <= lim)
            pos = np.where(ok)[0]
            m.cover.append((pos, d[pos] / 60.0))
    return m


def greedy(sets, w, k):
    """Lazy greedy maximal coverage. Returns chosen candidate indices and marginal gains."""
    covered = np.zeros(len(w), dtype=bool)
    heap = [(-w[s].sum(), j) for j, s in enumerate(sets)]
    heapq.heapify(heap)
    chosen, gains = [], []
    while heap and len(chosen) < k:
        neg, j = heapq.heappop(heap)
        g = w[sets[j][~covered[sets[j]]]].sum()
        if heap and g < -heap[0][0] - 1e-9:
            heapq.heappush(heap, (-g, j))
            continue
        if g <= 0:
            break
        chosen.append(j); gains.append(float(g))
        covered[sets[j]] = True
    return chosen, gains


def greedy_saa(sets_s, W, k):
    """Greedy on the sample-average coverage over scenarios. sets_s[s][j], W[s] demand vectors."""
    S = len(W)
    cov = [np.zeros(len(W[0]), dtype=bool) for _ in range(S)]
    chosen = []
    J = len(sets_s[0])
    for _ in range(k):
        best, bj = 0.0, None
        for j in range(J):
            if j in chosen:
                continue
            g = sum(W[s][sets_s[s][j][~cov[s][sets_s[s][j]]]].sum() for s in range(S)) / S
            if g > best:
                best, bj = g, j
        if bj is None:
            break
        chosen.append(bj)
        for s in range(S):
            cov[s][sets_s[s][bj]] = True
    return chosen


def coverage(sets, w, chosen):
    if not chosen:
        return 0.0
    return float(w[np.unique(np.concatenate([sets[j] for j in chosen]))].sum())


def exact(sets, w, k, time_limit=60):
    cells = np.unique(np.concatenate(sets)) if sets else np.array([], int)
    if len(cells) == 0:
        return [], 0.0, "empty"
    prob = pulp.LpProblem("mclp", pulp.LpMaximize)
    x = [pulp.LpVariable(f"x{j}", cat="Binary") for j in range(len(sets))]
    y = {i: pulp.LpVariable(f"y{i}", 0, 1) for i in cells}
    by_cell: dict[int, list[int]] = {}
    for j, s in enumerate(sets):
        for i in s:
            by_cell.setdefault(int(i), []).append(j)
    prob += pulp.lpSum(float(w[i]) * y[i] for i in cells)
    prob += pulp.lpSum(x) <= k
    for i, js in by_cell.items():
        prob += y[i] <= pulp.lpSum(x[j] for j in js)
    status = prob.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=time_limit))
    chosen = [j for j in range(len(sets)) if (x[j].value() or 0) > 0.5]
    return chosen, coverage(sets, w, chosen), pulp.LpStatus[status]


def scenarios(m: CoverageModel, cells: pd.DataFrame, S: int, seed: int = SEED):
    rng = np.random.default_rng(seed)
    gov = cells.loc[m.cell_idx, "governorate"].values
    govs = np.unique(gov)
    out = []
    for _ in range(S):
        growth = dict(zip(govs, rng.normal(1.0, 0.06, len(govs))))
        mult = np.exp(rng.normal(0, 0.25, len(m.demand))) * np.vectorize(growth.get)(gov)
        f = rng.uniform(MIN_SPEED_FACTOR, 1.0)
        out.append((m.demand * mult, f))
    return out


def plan(m: CoverageModel, cells: pd.DataFrame, k: int, S: int = 24, with_exact: bool = True) -> dict:
    t0 = time.time()
    total_unc = float(m.demand.sum())
    base = {"region": m.region, "service": m.service, "standard_min": m.T, "k": k,
            "uncovered_visits": round(total_unc), "uncovered_population": round(float(m.population.sum())),
            "candidates": len(m.cover)}
    if not m.cover:
        return {**base, "sites": [], "note": "no uncovered demand"}
    sets = m.sets(1.0)
    g_idx, gains = greedy(sets, m.demand, k)
    g_val = coverage(sets, m.demand, g_idx)
    res = {**base, "greedy_visits": round(g_val)}
    if with_exact:
        e_idx, e_val, status = exact(sets, m.demand, k)
        res.update(exact_visits=round(e_val), exact_status=status,
                   greedy_gap=round(1 - g_val / e_val, 4) if e_val > 0 else 0.0)
    sc = scenarios(m, cells, S)
    sets_s = [m.sets(f) for _, f in sc]
    W = [w for w, _ in sc]
    r_idx = greedy_saa(sets_s, W, k)
    freq = np.zeros(len(sets))
    regret_nom, regret_rob, cov_nom, cov_rob = [], [], [], []
    for s in range(S):
        best, _ = greedy(sets_s[s], W[s], k)
        bv = coverage(sets_s[s], W[s], best)
        freq[best] += 1
        cn, cr = coverage(sets_s[s], W[s], g_idx), coverage(sets_s[s], W[s], r_idx)
        cov_nom.append(cn); cov_rob.append(cr)
        regret_nom.append(1 - cn / bv if bv else 0); regret_rob.append(1 - cr / bv if bv else 0)
    res["robust"] = {
        "scenarios": S,
        "expected_visits_nominal_plan": round(float(np.mean(cov_nom))),
        "expected_visits_robust_plan": round(float(np.mean(cov_rob))),
        "p05_visits_nominal_plan": round(float(np.percentile(cov_nom, 5))),
        "p05_visits_robust_plan": round(float(np.percentile(cov_rob, 5))),
        "mean_regret_nominal": round(float(np.mean(regret_nom)), 4),
        "mean_regret_robust": round(float(np.mean(regret_rob)), 4),
        "max_regret_robust": round(float(np.max(regret_rob)), 4),
    }
    # describe the robust plan site by site (marginal gain in the nominal scenario, in robust order)
    covered = np.zeros(len(m.demand), dtype=bool)
    sites = []
    for rank, j in enumerate(r_idx, 1):
        new = sets[j][~covered[sets[j]]]
        covered[sets[j]] = True
        pos, mins = m.cover[j]
        sites.append({"rank": rank, "lon": round(float(m.cand_lon[j]), 4), "lat": round(float(m.cand_lat[j]), 4),
                      "governorate": str(m.cand_gov[j]),
                      "added_visits": round(float(m.demand[new].sum())),
                      "added_population": round(float(m.population[new].sum())),
                      "selection_frequency": round(float(freq[j] / S), 3),
                      "in_nominal_plan": bool(j in g_idx),
                      "cells": [int(c) for c in m.cell_idx[new]]})
    res["sites"] = sites
    res["robust_visits_nominal_scenario"] = round(coverage(sets, m.demand, r_idx))
    res["share_of_uncovered_closed"] = round(res["robust_visits_nominal_scenario"] / total_unc, 4) if total_unc else 0
    res["seconds"] = round(time.time() - t0, 1)
    return res


def run(k_values=(1, 3, 5, 10)) -> dict:
    net = Network.load()
    cells = pd.read_parquet(DATA_PROCESSED / "access.parquet")
    out, models_dir = {}, DATA_PROCESSED / "coverage"
    models_dir.mkdir(parents=True, exist_ok=True)
    for service in ("hospital", "phc"):
        for region in REGIONS:
            t0 = time.time()
            m = build_model(net, cells, region, service)
            np.savez_compressed(models_dir / f"{service}_{region}.npz",
                                cell_idx=m.cell_idx, demand=m.demand, population=m.population,
                                cand_lon=m.cand_lon, cand_lat=m.cand_lat, cand_gov=m.cand_gov.astype(str),
                                cover_pos=np.array([p for p, _ in m.cover], dtype=object),
                                cover_min=np.array([t for _, t in m.cover], dtype=object), T=m.T)
            out[f"{service}/{region}"] = {str(k): plan(m, cells, k, with_exact=(k in (5, 10))) for k in k_values}
            log.info("%s %s built in %.0fs: %s", service, region, time.time() - t0,
                     {k: (v.get("greedy_visits"), v.get("exact_visits"), v.get("robust", {}).get("mean_regret_robust"))
                      for k, v in out[f"{service}/{region}"].items()})
    ARTIFACTS.mkdir(exist_ok=True)
    for v in out.values():  # the stored artefact keeps site summaries only; cell lists are served live
        for p in v.values():
            for s in p.get("sites", []):
                s.pop("cells", None)
    (ARTIFACTS / "siting_plans.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def load_model(service: str, region: str) -> CoverageModel:
    d = np.load(DATA_PROCESSED / "coverage" / f"{service}_{region}.npz", allow_pickle=True)
    m = CoverageModel(region, service, float(d["T"]), d["cell_idx"], d["demand"], d["population"],
                      d["cand_lon"], d["cand_lat"], d["cand_gov"])
    m.cover = list(zip(d["cover_pos"], d["cover_min"]))
    return m


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    run()
