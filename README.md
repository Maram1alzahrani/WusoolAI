<div align="center">

# WUSOOL AI · وصول

### Healthcare Access Intelligence for Saudi Arabia

**Geospatial AI · Robust Optimization · Healthcare Planning**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Optimization](https://img.shields.io/badge/Optimization-MILP%20%7C%20SAA-174C4F)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-64748B)

*Where should the next healthcare facility go?*

</div>

**A bilingual decision-support prototype for healthcare access and facility placement in Saudi Arabia.**

[Quick start](#run-it) · [Results](#results) · [Architecture](docs/ARCHITECTURE.md) · [Data and licenses](docs/DATA_CARD.md)

The travel-time gaps and coverage gains below are model estimates, not measured outcomes or recommendations to build at specific sites.

*Wusool* (وصول) means "access" or "arrival" in Arabic.

The interface is Arabic-first (RTL) and English (LTR). Everything runs on public Saudi and open data.

| | |
|---|---|
| Residents more than 30 min from a hospital | estimated **3.40 M (10.6%)**; Northern Borders 28%, Riyadh 4.5% |
| 12 well-placed new hospitals | could bring **848,615 people** within 30 min in the simulation (25% of the estimated gap) |
| Facility classifier (Arabic + English names, holdout) | accuracy **0.956** vs 0.748 for raw OSM tags |
| Siting: greedy vs exact MILP optimum | **99.5%** of optimum (worst case 96.3%); naive "largest gap first" reaches 48% |
| Robust plan vs nominal plan, 200 unseen scenarios | **+6.5%** mean and **+17.9%** worst-5% coverage (hospitals, k = 5) |

## Why

Saudi health clusters, private operators and PPP programmes keep asking the same question: where should the next
facility go? Answering it well needs three things that are usually missing.

1. **Clean facility data.** OpenStreetMap lists 774 "hospitals" in the Kingdom. The official count is 499 (GASTAT
   2023), because private dispensaries (مستوصف) and medical complexes (مجمع طبي) are tagged as hospitals.
2. **Real demand.** Population calibrated to the 2022 Census, weighted by how often each age group and nationality
   actually uses care.
3. **Robust decisions.** A single "optimal" map is fragile. Real speeds are lower than free flow, and populations
   grow unevenly.

## What it does

| Page | Content |
|---|---|
| **Overview** | National KPIs, a drive-time map, regional priorities with a data-confidence label, and a national allocation slider ("if we build N hospitals…") |
| **Access map** | Drive time from every ≈1 km² populated cell to the nearest hospital, PHC centre, private polyclinic or EMS station; click a cell for population, visits per year, age and nationality mix |
| **Site planner** | Pick a region, service and *k*; get a robust plan with the newly covered cells on the map, stability per site, the greedy-vs-exact gap and a robustness chart |
| **Data quality** | Classifier benchmark, OSM completeness against official counts, and correction examples |
| **Method & governance** | Pipeline, PDPL controls, sources and licences, known limits |

## How it works

```
WorldPop 100 m ─┐
Census 2022 ────┼─► demand grid (54,698 cells, 31.9 M people, 67.5 M visits/yr)
GASTAT 2024 ────┘                                   │
OSM roads (Geofabrik) ─► road graph (1.4 M nodes, 530k km) ─► multi-source Dijkstra ─► drive times
OSM health facilities ─► bilingual weak-supervision classifier ─► 2,102 facilities ─┘        │
                                                                                         ▼
           Maximal Covering Location: lazy greedy ⟷ exact MILP (CBC) ⟷ SAA over uncertainty scenarios
                                                                                         │
                                                FastAPI ─► bilingual web app (vanilla JS, no build)
```

1. **Facility classification.** Bilingual normalisation and ordered keyword rules act as weak labels. A character
   n-gram TF-IDF model with logistic regression generalises to brands, transliterations and misspellings. It is
   evaluated on a holdout that was labelled after the rules were frozen.
2. **Demand.** WorldPop is rescaled to each governorate's 2022 Census total. Visits use GASTAT survey rates by age
   band and nationality.
3. **Access.** A virtual super-source Dijkstra runs over a contracted OSM graph, with off-road legs at 20 km/h.
4. **Siting.**
   - Candidates are demand-weighted centroids of uncovered demand.
   - Coverage sets are stored up to T / 0.7, so speed scenarios cost nothing extra.
   - Lazy greedy carries a (1 − 1/e) guarantee and is verified against the exact MILP.
   - The robust plan comes from a sample-average approximation over demand, growth and speed scenarios.

## Results

Full tables are in [`artifacts/results.md`](artifacts/results.md).

**Facility classification** (150-record holdout):

| Method | Accuracy | Macro-F1 | Hospital F1 | PHC F1 |
|---|---:|---:|---:|---:|
| Raw OSM tags | 0.748 | 0.502 | 0.771 | 0.667 |
| Keyword rules | 0.911 | 0.892 | 1.000 | 0.947 |
| **Wusool hybrid** | **0.956** | **0.930** | **0.982** | **0.984** |

**Siting** (13 regions; coverage as a share of the exact optimum; OOS = 200 unseen scenarios):

| | Greedy | Largest gap first | Random | Robust: OOS mean | Robust: OOS worst 5% |
|---|---:|---:|---:|---:|---:|
| Hospital, k = 5 | 0.996 | 0.483 | 0.268 | +6.5% | +17.9% |
| Hospital, k = 10 | 0.994 | 0.491 | 0.415 | +5.6% | +14.4% |
| PHC, k = 5 | 0.994 | 0.556 | 0.245 | +3.3% | +8.6% |
| PHC, k = 10 | 0.994 | 0.497 | 0.440 | +3.4% | +9.4% |

![Siting quality vs baselines](docs/img/evaluation/siting_vs_baselines.png)
![Out-of-sample robustness](docs/img/evaluation/robustness_oos.png)
![Access gap by region](docs/img/evaluation/access_gap_by_region.png)

### Findings, stated plainly

1. **Robustness has a price, and it is worth paying.** In the single nominal scenario the robust plan reaches
   97–98% of the optimum. Out of sample, it beats the nominal plan in about 80% of scenarios and by 9–18% in the
   worst 5%. Nominal plans put sites at the edge of the 30-minute isochrone, and those sites lose their coverage
   first when real speeds fall below free flow.
2. **Greedy is enough for interactive use.** All 52 MILPs solved to proven optimality, and greedy was within 3.7%
   of the optimum in the worst case. The UI uses greedy and exposes the MILP as a check.
3. **The data is the bottleneck, not the optimiser.**
   - OSM holds about 18% of the MOH's 2,177 PHC centres, so PHC gaps are overstated and labelled illustrative.
   - Hospital coverage is 89% nationally, but only 30% in Al-Bahah and 63% in Najran. Each region carries a
     data-confidence label.
   - The product is designed to ingest the official facility register.
4. **The rules looked better than they were.** On the sample they were written against, keyword rules scored 0.954.
   On a fresh holdout they scored 0.911, while the learned model scored 0.956. That is why the holdout was created.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
make serve           # open http://localhost:8000
# In another terminal with the same virtual environment: make test
```

The repository ships the processed outputs (about 15 MB), so `make serve` works right after `pip install` with no rebuild. The large raw downloads (OSM roads, WorldPop, boundaries), the official GASTAT reference PDF and the road graph are not stored; `make pipeline` fetches and rebuilds them.

Docker: `docker compose up --build`. To regenerate the full analysis, run `make pipeline`; it downloads the public inputs and rebuilds the outputs. Set `WUSOOL_API_KEY` to require an `X-API-Key` header.

## Repository

```
wusool/
  config.py               paths, regions, speeds, survey rates, standards (assumptions marked)
  network/osm_graph.py    OSM PBF → contracted drivable graph
  data/population.py      WorldPop + Census 2022 → demand grid
  facilities/classify.py  bilingual weak-supervision facility classifier + evaluation
  access/travel.py        multi-source Dijkstra, regional baseline, completeness
  optimize/siting.py      candidates, coverage sets, greedy, MILP, scenarios, robust SAA
  evaluate.py             baselines, exact gap, out-of-sample robustness, figures
  api/main.py             FastAPI + PDPL-minimal audit log
web/                      Arabic/English SPA (index.html, styles.css, app.js, geo.json)
docs/                     IDEA_SELECTION, DATA_CARD, MODEL_CARD, ARCHITECTURE, BUSINESS_CASE, GOVERNANCE_PDPL
data/raw/health/          hand-labelled development (300) and holdout (150) samples
```

## Author

**Maram Alzahrani** · AI Engineering & Research

## Data and licences

- GASTAT Census 2022 (public domain, via KAPSARC).
- GASTAT health publications.
- WorldPop (CC BY 4.0).
- © OpenStreetMap contributors (ODbL), via Geofabrik and HOT/HDX.
- geoBoundaries (ODbL / CC BY-SA 2.0).
- Natural Earth (public domain).

See [docs/DATA_CARD.md](docs/DATA_CARD.md). The code is MIT-licensed.

*Wusool is a planning tool. Drive times are modelled estimates, and results are not official Ministry of Health
statistics.*
