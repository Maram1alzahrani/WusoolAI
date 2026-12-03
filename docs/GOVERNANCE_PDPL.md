# Data Governance and PDPL Alignment

Saudi Personal Data Protection Law (PDPL, Royal Decree M/19, 1443H, as amended) and its Implementing Regulations,
plus the NDMO / SDAIA National Data Management and Personal Data Protection Standards.

## What data Wusool processes

| Layer | Personal data? | Notes |
|---|---|---|
| Census counts by governorate, age, sex, nationality | No | Published aggregates |
| WorldPop grid | No | Modelled counts per 100 m pixel |
| OSM roads and facilities | No | Places, not people. Doctors' names appear in a few OSM facility names (e.g. private clinics named after their owner); these are public business names, and only the name and class are displayed |
| Demand cells (≈1 km²) | No | The smallest unit shown is a cell. No individual or household is represented |

## Controls

1. **Data minimisation.** The model only needs counts per cell. If a client supplies visit records (for example from
   health-cluster EHRs), they are aggregated *inside the client environment* to cell × age band × nationality
   counts before entering Wusool. Cells with fewer than 10 visits are suppressed or merged.
2. **Purpose limitation.** The documented purpose is planning the locations of health services. The API exposes no
   person-level endpoints.
3. **Audit trail.** Every `/api/*` call is logged with the time, method, path, parameter *names*, status and
   latency. IP addresses, user agents, cookies and parameter values are not stored (see `tests/test_api.py`).
4. **Access control.** Set `WUSOOL_API_KEY` to require a key; in production, place it behind the client's SSO and
   reverse proxy.
5. **Data residency.** Runs as one Docker image with no external calls at runtime, apart from optional web fonts
   that can be self-hosted. Can be deployed on Saudi cloud regions or on-premise.
6. **Licences.** ODbL attribution is shown in the UI and docs. CC BY 4.0 (WorldPop) attribution is included.
   Census and GASTAT data are public.
7. **Transparency.** Every figure is labelled as measured or as an assumption. Assumptions live in
   `wusool/config.py`. Known data gaps are surfaced in the UI as data-confidence labels and warnings.

## Model risk management

| Risk | Mitigation |
|---|---|
| Planning on incomplete facility data | Per-region completeness against GASTAT; PHC flagged as illustrative; client register ingestion |
| Overconfidence in a single "optimal" plan | Scenario testing, stability per site, out-of-sample evaluation |
| Bias against non-Saudi residents in demand weighting | Rates come from GASTAT surveys (non-Saudi adults report fewer visits). This may reflect access barriers rather than need, so planners can set nationality-neutral rates in `config.py` |
| Misuse for individual targeting | No person-level data or endpoints exist |
