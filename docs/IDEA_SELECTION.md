# Idea Selection Report

How Wusool was chosen. Data was tested **before** any idea was scored: "verified" means files or API
records were actually downloaded on 2026-11-29 and inspected, not that a portal exists.

## 1. Constraints applied before scoring

- **No overlap with the author's existing work.** Excluded topics: dust storms and PV soiling (SuhailAI), ZATCA e-invoicing
  (zatca-compliance-agent), insurance invoice audit and fraud (insurance-invoice-audit, AuditFlow), coral reefs (ReefEye),
  fresh-food waste (Wafrah), mammography (MedGuard), tender intelligence (RFP), US aviation (AIRSPACE), organ matching.
- **Not a chatbot, a dashboard or a single forecast model.**
- **Product-owner feedback.** A first shortlist led by mineral prospectivity was presented and declined. The owner asked
  for a "services and people" theme (health, Hajj, transport, housing), so the final round was re-scored in that space.

## 2. Data-source verification

| Source | Test performed | Finding | Licence | Status |
|---|---|---|---|---|
| GASTAT Census 2022 by governorate × age × sex × nationality (KAPSARC mirror) | CSV export | 50,588 rows, 150 governorates, total 31,931,202 | Public domain | ✅ used |
| GASTAT Healthcare Establishments & Workforce 2023 | PDF downloaded, text extracted | 499 hospitals nationally, regional counts | GASTAT open publication | ✅ used (validation) |
| GASTAT Healthcare Statistics 2024 | web publication | visits per person by age band and nationality | GASTAT open publication | ✅ used (demand rates) |
| WorldPop 2020 constrained 100 m | GeoTIFF (35 MB) | 1.9M populated pixels; totals 37.0M (UN projection, rescaled to the Census) | CC BY 4.0 | ✅ used |
| OpenStreetMap GCC extract (Geofabrik) | PBF (258 MB) | 530,507 km of drivable roads inside KSA | ODbL | ✅ used |
| HOT/HDX Saudi health facilities (OSM) | GeoParquet | 2,284 records; tags noisy (774 "hospitals" vs 499 official) | ODbL | ✅ used, cleaned |
| geoBoundaries ADM1/ADM2 | GeoJSON | 13 regions, 147 governorates (Dammam is a polygon hole: handled) | ODbL / CC BY-SA | ✅ used |
| FAO Locust Hub feature services | ArcGIS REST + Hub download API | every layer returns `499 Token Required` / `403` | — | ❌ not accessible |
| KAPSARC "Hajj" datasets | catalog search | 2 datasets: vehicles to Makkah, post offices 1999–2008 | — | ❌ too coarse |
| KAPSARC road traffic accidents | catalog search | one dataset, 2008, region level | — | ❌ too coarse |
| KAPSARC real-estate transactions | catalog search | no transaction-level data | — | ❌ |
| Transitland / Mobility Database GTFS | API | both require auth tokens | — | ❌ not tested further |
| USGS MRDS + Arabian Peninsula geology | search + catalog | public, but idea declined by owner | Public domain | — |

## 3. Scoring (technical depth 25 · data 20 · Saudi value 20 · portfolio 15 · innovation 10 · feasibility 10)

| # | Idea | Sector | Tech | Data | Value | Portfolio | Innov. | Feas. | **Total** | Decision |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | **Wusool: healthcare access + robust facility siting** | Health / urban planning | 22 | 17 | 18 | 14 | 8 | 9 | **88** | ✅ selected |
| 2 | Mineral prospectivity for exploration-licence rounds | Mining | 23 | 15 | 18 | 14 | 9 | 7 | 86 | declined by owner |
| 3 | Ambulance standby positioning (Red Crescent) | Health / crisis | 21 | 9 | 18 | 13 | 8 | 8 | 77 | OSM EMS mapped mainly in Makkah/Riyadh |
| 4 | School access and capacity siting | Education | 19 | 15 | 15 | 11 | 6 | 9 | 75 | weaker AI angle, same engine |
| 5 | Urban heat and tree-planting optimisation (Riyadh) | Smart cities | 21 | 14 | 15 | 12 | 7 | 6 | 75 | satellite processing heavy |
| 6 | Sand-dune encroachment on rail and roads | Transport | 21 | 12 | 15 | 13 | 9 | 5 | 75 | no ground truth for dune motion |
| 7 | Center-pivot detection and groundwater use | Water / agriculture | 21 | 11 | 16 | 12 | 8 | 5 | 73 | no pivot labels |
| 8 | Open-data portal quality and PII audit | Data governance | 18 | 13 | 13 | 11 | 8 | 8 | 71 | narrower buyer |
| 9 | Desert-locust breeding early warning | Agriculture | 22 | 4 | 17 | 14 | 9 | 5 | 71 | ❌ data token-gated |
| 10 | Harmful algal bloom risk at desalination intakes | Water | 20 | 8 | 17 | 13 | 9 | 4 | 71 | no event labels |
| 11 | Hajj crowd heat-stress risk | Hajj & Umrah | 20 | 4 | 19 | 13 | 7 | 5 | 68 | ❌ only annual aggregates |
| 12 | Riyadh transit accessibility and bus-route design | Transport | 20 | 5 | 16 | 12 | 7 | 6 | 66 | ❌ GTFS behind auth |
| 13 | Real-estate fair-value engine (AVM) | Housing | 16 | 5 | 16 | 8 | 4 | 8 | 57 | ❌ no transaction data; common |
| 14 | Road-crash hotspot prediction | Road safety | 16 | 3 | 17 | 10 | 5 | 6 | 57 | ❌ 2008 regional only |
| 15 | Saudization labour-market skills gap | Labour market | 15 | 8 | 15 | 9 | 5 | 6 | 58 | job-board licensing unclear |
| 16 | Hospital bed-demand forecasting by region | Health | 14 | 9 | 14 | 8 | 4 | 8 | 57 | simple forecast |
| 17 | Saudi-dialect complaint triage for municipal 940 | Gov services | 17 | 6 | 16 | 9 | 6 | 6 | 60 | no open labelled corpus; chatbot-adjacent |
| 18 | Tourism hotel demand nowcasting | Tourism | 14 | 8 | 13 | 8 | 4 | 8 | 55 | aggregate data only |

## 4. Gap analysis for the winner

- **Existing tools.** Commercial GIS suites (Esri Network Analyst, location-allocation) and global accessibility maps
  (e.g. Weiss et al., *Nature Medicine* 2020, 1 km friction surfaces) exist. They answer "how far" with global
  speed assumptions. They do not fix Saudi facility data, do not use Saudi Census structure, and do not tell a
  planner how robust a siting plan is.
- **Academic work.** Maximal-coverage location (Church & ReVelle 1974) and the E2SFCA accessibility index are
  well studied. Saudi studies are usually city-level GIS buffer analyses (e.g. Riyadh, Jeddah, Makkah PHC access)
  without optimisation under uncertainty.
- **Gaps Wusool fills.**
  1. Bilingual facility-data cleaning with a measured error rate.
  2. Census-calibrated, nationality-aware demand.
  3. Road-network times for the whole Kingdom.
  4. An exact plus greedy solver with a verified optimality gap.
  5. Robust plans tested out of sample.
  6. A data-confidence label per region, so planners know where the data is thin.
