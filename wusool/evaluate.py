"""Evaluate the siting engine against baselines and test robustness out of sample.

For every region and service (26 problems) and k in {5, 10}:
* coverage of the exact MILP optimum, lazy greedy, the robust SAA plan, and two baselines planners use
  in practice: "largest gap first" (top-k candidates by uncovered demand, ignoring overlap) and random
  candidates (mean of 30 draws);
* out-of-sample robustness: both the nominal plan and the robust plan (optimised on 24 scenarios,
  seed 7) are re-scored on 200 *fresh* scenarios (seed 2027) that the optimiser never saw.
Writes artifacts/evaluation.json, artifacts/results.md and docs/img/*.png.
"""
from __future__ import annotations

import json
import logging

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from wusool.config import ARTIFACTS, DATA_PROCESSED, REGIONS, ROOT  # noqa: E402
from wusool.optimize.siting import coverage, exact, greedy, greedy_saa, load_model, scenarios  # noqa: E402

log = logging.getLogger(__name__)
IMG = ROOT / "docs" / "img"
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#898781"


def evaluate_problem(m, cells, k, S_train=24, S_test=200):
    sets = m.sets(1.0)
    w = m.demand
    if not sets or w.sum() == 0:
        return None
    total = float(w.sum())
    e_idx, e_val, status = exact(sets, w, k, time_limit=120)
    g_idx, _ = greedy(sets, w, k)
    naive = list(np.argsort([-w[s].sum() for s in sets])[:k])
    rng = np.random.default_rng(0)
    rand = np.mean([coverage(sets, w, list(rng.choice(len(sets), size=min(k, len(sets)), replace=False))) for _ in range(30)])
    tr = scenarios(m, cells, S_train, seed=7)
    r_idx = greedy_saa([m.sets(f) for _, f in tr], [d for d, _ in tr], k)
    te = scenarios(m, cells, S_test, seed=2027)
    nom, rob = [], []
    for d, f in te:
        ss = m.sets(f)
        nom.append(coverage(ss, d, g_idx)); rob.append(coverage(ss, d, r_idx))
    nom, rob = np.array(nom), np.array(rob)
    return {
        "region": m.region, "service": m.service, "k": k, "uncovered_visits": total, "candidates": len(sets),
        "exact": e_val, "exact_status": status, "greedy": coverage(sets, w, g_idx),
        "robust_nominal_scenario": coverage(sets, w, r_idx),
        "largest_gap_first": coverage(sets, w, naive), "random": float(rand),
        "oos_mean_nominal": float(nom.mean()), "oos_mean_robust": float(rob.mean()),
        "oos_p05_nominal": float(np.percentile(nom, 5)), "oos_p05_robust": float(np.percentile(rob, 5)),
        "oos_robust_wins_share": float((rob >= nom).mean()),
    }


def run():
    cells = pd.read_parquet(DATA_PROCESSED / "access.parquet")
    rows = []
    for service in ("hospital", "phc"):
        for region in REGIONS:
            m = load_model(service, region)
            for k in (5, 10):
                r = evaluate_problem(m, cells, k)
                if r:
                    rows.append(r)
                    log.info("%s %s k=%d exact=%.0f greedy=%.0f naive=%.0f oos robust/nominal=%.3f",
                             service, region, k, r["exact"], r["greedy"], r["largest_gap_first"],
                             r["oos_mean_robust"] / max(r["oos_mean_nominal"], 1))
    df = pd.DataFrame(rows)
    df.to_csv(ARTIFACTS / "evaluation_problems.csv", index=False)
    summ = {}
    for (service, k), g in df.groupby(["service", "k"]):
        rel = lambda col: g[col] / g["exact"]  # noqa: E731
        summ[f"{service}_k{k}"] = {
            "problems": len(g),
            "exact_optimal_share": float((g.exact_status == "Optimal").mean()),
            "greedy_share_of_optimum_mean": round(float(rel("greedy").mean()), 4),
            "greedy_share_of_optimum_min": round(float(rel("greedy").min()), 4),
            "robust_share_of_optimum_nominal_scenario": round(float(rel("robust_nominal_scenario").mean()), 4),
            "largest_gap_first_share_of_optimum": round(float(rel("largest_gap_first").mean()), 4),
            "random_share_of_optimum": round(float(rel("random").mean()), 4),
            "oos_mean_uplift_robust_vs_nominal": round(float((g.oos_mean_robust / g.oos_mean_nominal - 1).mean()), 4),
            "oos_p05_uplift_robust_vs_nominal": round(float((g.oos_p05_robust / g.oos_p05_nominal - 1).mean()), 4),
            "oos_robust_better_or_equal_share_of_scenarios": round(float(g.oos_robust_wins_share.mean()), 4),
            "uncovered_share_closed_by_optimum": round(float((g.exact / g.uncovered_visits).mean()), 4),
        }
    out = {"summary": summ, "notes": "shares are relative to the exact MILP optimum on the nominal scenario; "
                                     "oos = 200 fresh scenarios (seed 2027) not used in optimisation"}
    (ARTIFACTS / "evaluation.json").write_text(json.dumps(out, indent=2))
    figures(df)
    write_results(out)
    return out


def figures(df):
    IMG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    g = df[(df.service == "hospital") & (df.k == 5)].copy()
    g["name"] = g.region.map(lambda r: REGIONS[r][0])
    g = g.sort_values("exact", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(g))
    h = 0.26
    ax.barh(y + h, g.largest_gap_first / 1e3, h, color=GRAY, label="Largest-gap-first heuristic")
    ax.barh(y, g.greedy / 1e3, h, color=ORANGE, label="Lazy greedy")
    ax.barh(y - h, g.exact / 1e3, h, color=BLUE, label="Exact MILP optimum")
    ax.set_yticks(y, g.name)
    ax.set_xlabel("Annual visits brought within 30 min by 5 new hospitals (thousands)")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("Siting quality by region (hospitals, k = 5)", loc="left", fontweight="bold")
    fig.tight_layout(); fig.savefig(IMG / "siting_vs_baselines.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    d = df.groupby(["service", "k"]).apply(lambda x: pd.Series({
        "mean": (x.oos_mean_robust / x.oos_mean_nominal - 1).mean() * 100,
        "p05": (x.oos_p05_robust / x.oos_p05_nominal - 1).mean() * 100})).reset_index()
    lab = [f"{s} k={k}" for s, k in zip(d.service, d.k)]
    x = np.arange(len(d))
    ax.bar(x - 0.18, d["mean"], 0.34, color=BLUE, label="Scenario mean")
    ax.bar(x + 0.18, d["p05"], 0.34, color=ORANGE, label="Worst 5% of scenarios")
    ax.axhline(0, color="#c9cbc5", lw=1)
    ax.set_xticks(x, lab); ax.set_ylabel("Robust vs nominal plan, % more visits covered")
    ax.set_title("Out-of-sample robustness (200 unseen scenarios)", loc="left", fontweight="bold")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(IMG / "robustness_oos.png", dpi=160); plt.close(fig)

    base = json.loads((ARTIFACTS / "access_baseline.json").read_text())["regions"]
    r = pd.DataFrame(base).sort_values("share_beyond_30_hospital")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.barh(r.name_en, r.share_beyond_30_hospital * 100, color=BLUE)
    ax.set_xlabel("% of residents more than 30 min drive from the nearest hospital")
    ax.set_title("Hospital access gap by region (baseline)", loc="left", fontweight="bold")
    for i, v in enumerate(r.share_beyond_30_hospital * 100):
        ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9, color="#4c5650")
    fig.tight_layout(); fig.savefig(IMG / "access_gap_by_region.png", dpi=160); plt.close(fig)


def write_results(out):
    cls = json.loads((ARTIFACTS / "facility_classification.json").read_text())
    base = json.loads((ARTIFACTS / "access_baseline.json").read_text())
    nat = base["national"]
    L = ["# Results", "", "Generated by `python -m wusool.evaluate`. All numbers come from the files in `artifacts/`.", "",
         "## 1. Baseline access (2022 Census population, OSM 2026 road network)", "",
         f"- Mean drive time to the nearest hospital: **{nat['mean_min_hospital']} min**",
         f"- Residents beyond 30 min: **{nat['pop_beyond_30_hospital']:,}** ({nat['share_beyond_30_hospital']:.1%}); beyond 60 min: {nat['share_beyond_60_hospital']:.1%}",
         f"- Hospitals after classification: {nat['hospitals_osm']} vs {nat['hospitals_gastat_2023']} official (GASTAT 2023)", "",
         "| Region | Population | Mean min to hospital | Beyond 30 min | OSM hospitals | Official 2023 |", "|---|---:|---:|---:|---:|---:|"]
    for r in sorted(base["regions"], key=lambda r: -r["share_beyond_30_hospital"]):
        off = r["hospitals_gastat_2023"]
        L.append(f"| {r['name_en']} | {r['population']:,} | {r['mean_min_hospital']} | {r['share_beyond_30_hospital']:.1%} | {r['hospitals_osm']} | {int(off) if off else '—'} |")
    L += ["", "## 2. Facility classification (150-record holdout, labelled after rules were frozen)", "",
          "| Method | Accuracy | Macro-F1 | Hospital F1 | PHC F1 |", "|---|---:|---:|---:|---:|"]
    names = {"raw_osm_tags": "Raw OSM tags", "keyword_rules": "Keyword rules",
             "weakly_supervised_classifier": "Weakly supervised classifier", "hybrid_rules_then_classifier": "**Wusool hybrid**"}
    for k, n in names.items():
        h = cls["holdout"][k]
        L.append(f"| {n} | {h['accuracy']:.3f} | {h['macro_f1']:.3f} | {h['hospital_f1']:.3f} | {h['phc_f1']:.3f} |")
    d = cls["development"]
    L += ["", f"Development sample (300 records, rules written against it): rules {d['keyword_rules']['accuracy']:.3f}, classifier {d['weakly_supervised_classifier']['accuracy']:.3f}, hybrid {d['hybrid_rules_then_classifier']['accuracy']:.3f} accuracy.", "",
          "## 3. Siting engine (13 regions x 2 services)", "",
          "Coverage is relative to the exact MILP optimum in the nominal scenario. Out-of-sample = 200 fresh scenarios never used by the optimiser.", "",
          "| Problem set | Greedy / optimum (mean, min) | Largest-gap-first / optimum | Random / optimum | Robust plan: OOS mean uplift | Robust plan: OOS worst-5% uplift | Scenarios where robust >= nominal |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for key, s in out["summary"].items():
        L.append(f"| {key} ({s['problems']}) | {s['greedy_share_of_optimum_mean']:.3f}, {s['greedy_share_of_optimum_min']:.3f} | {s['largest_gap_first_share_of_optimum']:.3f} | {s['random_share_of_optimum']:.3f} | {s['oos_mean_uplift_robust_vs_nominal']:+.1%} | {s['oos_p05_uplift_robust_vs_nominal']:+.1%} | {s['oos_robust_better_or_equal_share_of_scenarios']:.0%} |")
    L += ["", "![](../docs/img/siting_vs_baselines.png)", "", "![](../docs/img/robustness_oos.png)", ""]
    (ARTIFACTS / "results.md").write_text("\n".join(L))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    run()
