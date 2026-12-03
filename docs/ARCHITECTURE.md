# Architecture

```
data/raw  ──►  wusool.network.osm_graph   ──► graph.npz (1.4M nodes, CSR travel-time graph)
          ──►  wusool.data.population     ──► demand.parquet (54,698 cells: population, visits)
          ──►  wusool.facilities.classify ──► facilities.parquet + facility_classification.json
                                │
                                ▼
               wusool.access.travel  (multi-source Dijkstra per class)
                                │  access.parquet, regions.parquet, access_baseline.json
                                ▼
               wusool.optimize.siting (candidates → coverage sets → greedy / MILP / SAA)
                                │  coverage/*.npz (cached), siting_plans.json
                                ▼
               wusool.evaluate  ──► evaluation.json, results.md, docs/img/*.png
                                │
                                ▼
               wusool.api.main (FastAPI) ──► web/ (vanilla JS SPA, AR RTL / EN LTR)
```

## Key design choices

| Choice | Why |
|---|---|
| Own OSM graph builder (pyosmium + SciPy CSR) instead of OSMnx | The whole Kingdom (530k km) fits in memory, and builds in about 2 minutes on a laptop |
| Multi-source Dijkstra through a virtual super-source | One graph search per facility class gives nearest-facility times for all 54k cells |
| Store coverage times up to T / 0.7 | Speed scenarios become a threshold change, not a new graph search |
| Lazy greedy for interactive use, MILP for verification | Interactive plans take about 0.1–2 s; the optimality gap is measured, not assumed |
| Sample-average approximation for robustness | Keeps submodularity, so the same greedy machinery and guarantees apply |
| Regional decomposition and national merge | Regions are independent coverage problems, so ranking the regional plans by marginal gain solves the national allocation |
| No front-end build step | Easy to audit and to host in-Kingdom; the only external asset is Google Fonts (Noto Sans Arabic, Inter) |

## API

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Liveness |
| `GET /api/summary` | National and regional baseline, with a data-confidence label per region |
| `GET /api/grid?service=&region=` | Per-cell drive minutes and population (gzip, about 360 KB national) |
| `GET /api/cell?lon=&lat=` | Details of one cell |
| `GET /api/facilities?category=&region=` | Classified facility layer |
| `GET /api/quality` | Classification metrics, completeness and correction examples |
| `GET /api/plan?region=&service=&k=&scenarios=&exact=` | Live robust siting plan, including the newly covered cell ids |
| `GET /api/allocation?n=` | National allocation of *n* new hospitals |
| `GET /api/plans/precomputed` | Stored plans for k = 1, 3, 5, 10 |

**Authentication.** Set `WUSOOL_API_KEY` to require the `X-API-Key` header.

**Audit.** Each `/api/*` call is appended to `artifacts/audit.log` with the time, method, path, query *keys*,
status and duration. No IP address, user agent or query values are stored.

## Scaling path

- **Multi-tenant SaaS.** Each health cluster uploads its facility register (CSV or FHIR `Location`). The classifier
  becomes a reconciliation step against OSM, not the source of truth.
- **Traffic.** Plug in time-of-day speed profiles from a mapping or telematics provider, as a drop-in for
  `ROAD_SPEED_KMH`.
- **Capacity.** Add beds per facility and switch the access metric to E2SFCA, a capacity-weighted catchment ratio.
- **Other services.** Schools, civil-defence stations and municipal service centres use the same engine with a
  different demand layer.
