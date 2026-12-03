"""Evaluate the siting engine against baselines and test robustness out of sample.

For every region and service (26 problems) and k in {5, 10}:
* coverage of the exact MILP optimum, lazy greedy, the robust SAA plan, and two baselines planners use
  in practice: "largest gap first" (top-k candidates by uncovered demand, ignoring overlap) and random
  candidates (mean of 30 draws);
* out-of-sample robustness: both the nominal plan and the robust plan (optimised on 24 scenarios,
  seed 7) are re-scored on 200 *fresh* scenarios (seed 2027) that the optimiser never saw.
Writes artifacts/evaluation.json, artifacts/results.md and docs/img/evaluation/*.png.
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
IMG = ROOT / "docs" / "img" / "evaluation"
INK = "#501D36"
ROSE = "#A06A7B"
TAUPE = "#B4A79A"
MUTED = "#694D56"
GRID = "#D7C9B6"
PAPER = "#FBF7F2"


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


def _figure(title, subtitle, size):
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    fig.patch.set_facecolor(PAPER)
    fig.get_layout_engine().set(w_pad=0.25, h_pad=0.22)
    fig.suptitle(title, x=0.035, ha="left", color=INK, fontsize=17, fontweight="bold")
    ax.set_title(subtitle, loc="left", pad=14, color=MUTED, fontsize=10)
    ax.set_facecolor(PAPER)
    ax.set_axisbelow(True)
    return fig, ax


def _save(fig, name):
    fig.savefig(IMG / name, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def figures(df):
    IMG.mkdir(parents=True, exist_ok=True)
    with plt.rc_context({
        "font.size": 10,
        "axes.labelcolor": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "xtick.color": MUTED,
        "ytick.color": INK,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 7,
        "ytick.major.pad": 7,
        "grid.color": GRID,
        "text.color": INK,
        "hatch.linewidth": 0.55,
    }):
        g = df[(df.service == "hospital") & (df.k == 5)].copy()
        g["name"] = g.region.map(lambda r: REGIONS[r][0])
        g = g.sort_values("exact")
        fig, ax = _figure(
            "How the hospital siting methods compare",
            "Five proposed hospitals per region · Modelled visits brought within a 30-minute drive",
            (8.8, 5.8),
        )
        y = np.arange(len(g))
        h = 0.24
        ax.grid(axis="x")
        ax.barh(y + h, g.exact / 1e3, h, color=INK, label="Exact MILP")
        ax.barh(y, g.greedy / 1e3, h, color=ROSE, label="Lazy greedy")
        ax.barh(y - h, g.largest_gap_first / 1e3, h, color=TAUPE,
                edgecolor=PAPER, hatch="///", linewidth=0.2, label="Largest gap first")
        ax.set_yticks(y, g.name)
        ax.set_xlabel("Additional annual visits covered (thousands)", labelpad=9)
        ax.legend(frameon=False, ncols=3, loc="upper left", bbox_to_anchor=(0, -0.15), borderaxespad=0)
        _save(fig, "siting_vs_baselines.png")

        d = (df.assign(
            mean=(df.oos_mean_robust / df.oos_mean_nominal - 1) * 100,
            p05=(df.oos_p05_robust / df.oos_p05_nominal - 1) * 100,
        ).groupby(["service", "k"], as_index=False)[["mean", "p05"]].mean())
        labels = [f"{'Hospitals' if s == 'hospital' else 'PHC centres'}\n{k} new sites"
                  for s, k in zip(d.service, d.k)]
        fig, ax = _figure(
            "Does the robust plan hold up?",
            "Coverage gains over the nominal plan across 200 previously unseen scenarios",
            (8.8, 4.7),
        )
        x = np.arange(len(d))
        ax.grid(axis="y")
        avg = ax.bar(x - 0.18, d["mean"], 0.31, color=ROSE, label="Scenario mean")
        tail = ax.bar(x + 0.18, d["p05"], 0.31, color=INK,
                      edgecolor=PAPER, hatch="///", linewidth=0.2, label="Worst 5% of scenarios")
        for bars in (avg, tail):
            ax.bar_label(bars, fmt="%+.1f%%", padding=4, color=INK, fontsize=9)
        ax.margins(y=0.16)
        ax.axhline(0, color=TAUPE, lw=0.8)
        ax.set_xticks(x, labels)
        ax.set_ylabel("Gain in visits covered (%)", labelpad=10)
        ax.legend(frameon=False, ncols=2, loc="upper left", bbox_to_anchor=(0, -0.19), borderaxespad=0)
        _save(fig, "robustness_oos.png")

        base = json.loads((ARTIFACTS / "access_baseline.json").read_text())
        r = pd.DataFrame(base["regions"]).sort_values("share_beyond_30_hospital")
        values = r.share_beyond_30_hospital * 100
        fig, ax = _figure(
            "Where hospital access gaps are largest",
            "Estimated share of residents more than a 30-minute drive from the nearest hospital",
            (8.8, 5.4),
        )
        ax.grid(axis="x")
        bars = ax.barh(r.name_en, values, height=0.58, color=INK)
        ax.bar_label(bars, fmt="%.1f%%", padding=6, color=INK, fontsize=9)
        ax.set_xlim(0, values.max() * 1.16)
        ax.set_xlabel("Share of residents (%)", labelpad=9)
        _save(fig, "access_gap_by_region.png")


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
    L += ["", "![](../docs/img/evaluation/siting_vs_baselines.png)", "", "![](../docs/img/evaluation/robustness_oos.png)", ""]
    (ARTIFACTS / "results.md").write_text("\n".join(L))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    run()
