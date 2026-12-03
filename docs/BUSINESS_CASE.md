# Business Case

## Problem

Saudi Arabia is building and re-organising healthcare capacity at scale. The Health Sector Transformation Program
(Vision 2030) has moved MOH services into regional **health clusters** run by Health Holding, and privatisation and
PPP programmes invite private operators to build hospitals and clinics.

Every one of these programmes has to answer the same question: **where does the next facility do the most good?**
Today that answer usually comes from consultants' one-off GIS studies with straight-line buffers. Those studies:
- assume the facility data is clean, and
- give one "optimal" map with no sense of how fragile it is.

## What Wusool measures today (from public data only)

- **3.40 million residents (10.6%)** live more than a 30-minute drive from the nearest hospital, and **3.9%** live
  more than 60 minutes away.
- **The gap is very uneven.**
  - Northern Borders: 28% of residents beyond 30 minutes, and a mean of 38 minutes to the nearest hospital.
  - Al-Jawf: 29%. Hail: 27%. Asir: 25%.
  - Riyadh: 4.5%.
- **Twelve well-placed hospitals** would bring **848,615 people** within 30 minutes, closing **25%** of the national
  gap (robust national allocation, `GET /api/allocation?n=12`).
- **Naive siting wastes capital.** Ranking sites by the largest uncovered population around them reaches only about
  48% of the coverage of the optimal plan, because neighbouring sites overlap.

## Customers and value

| Customer | Decision supported | Value driver |
|---|---|---|
| MOH / health clusters (Health Holding) | Where to add PHC centres and hospitals; which regions to prioritise | Population covered per riyal of capex; equity KPIs by region |
| Private healthcare operators and investors | Site selection for new hospitals or polyclinics | Uncovered demand (visits per year) per catchment, stability of the site under uncertainty |
| PPP / National Center for Privatization | Defining lots and service obligations in health PPP tenders | Evidence-based coverage targets |
| Municipalities / MOMAH, Royal Commissions (e.g. AlUla, NEOM) | Land allocation for health facilities in new districts | Scenario testing as populations grow |
| Insurers (CCHI ecosystem) | Network adequacy: are members within reach of in-network providers? | Regulatory compliance, member experience |

## Product and pricing (ASSUMPTION, for discussion)

| Tier | Contents | Indicative price |
|---|---|---|
| Insight | National and regional access baseline, quarterly refresh | SAR 150k / year |
| Planner | Site planner for one region or service, own facility register, scenario studio | SAR 400k / year per cluster |
| Enterprise | All regions, API, on-premise / in-Kingdom deployment, capacity and traffic modules | SAR 1.2M+ / year |

**Unit economics.** The engine runs on a single CPU: a national plan takes seconds and a full rebuild takes minutes,
so gross margin is driven by data integration and support rather than compute.

## Moat

1. **A cleaned Saudi facility layer** with a measured error rate, which improves with every client register.
2. **Census-calibrated, nationality-aware demand**, which is specific to the Saudi population structure.
3. **Robustness as a feature.** Plans come with a stability score per site and out-of-sample evidence, which is
   what investment committees ask for.
4. **Bilingual, in-Kingdom deployable** and PDPL-aligned by design.

## Roadmap

1. **Pilot.** One health cluster: ingest the official PHC register and validate drive times against cluster
   travel surveys.
2. **Capacity-aware access** (E2SFCA with beds and clinicians) and time-of-day traffic.
3. **Extend to schools and civil-defence stations** (same engine, new demand layer).
4. **Network-adequacy module for insurers.**
