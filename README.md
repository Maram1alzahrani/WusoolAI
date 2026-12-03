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

## Overview

Wusool is a bilingual decision-support system for identifying healthcare accessibility gaps and evaluating new facility locations across Saudi Arabia. It combines population demand modeling, road-network analysis, bilingual facility classification and robust mathematical optimization.

## Reported results

| Metric | Result |
|---|---:|
| Population demand cells | 54,698 |
| Road graph nodes | ~1.4 million |
| Facility classification accuracy (150-record holdout) | 95.6% |
| Facility classification macro-F1 | 93.0% |
| Mean greedy coverage relative to exact optimum | 99.5% |
| Robust hospital plan mean uplift, 200 unseen scenarios (k=5) | +6.5% |
| Robust hospital plan worst-5% uplift (k=5) | +17.9% |

These are reported project results, not independently reproduced measurements.

## System architecture

```mermaid
flowchart TD
    A[WorldPop and Census] --> D[Population demand grid]
    B[OpenStreetMap roads] --> E[Road network graph]
    C[Health facility records] --> F[Bilingual facility classifier]
    D --> G[Accessibility analysis]
    E --> G
    F --> G
    G --> H[Candidate site generation]
    H --> I[Lazy greedy and exact MILP]
    I --> J[Robust scenario optimization]
    J --> K[FastAPI]
    K --> L[Bilingual planning dashboard]
```

## Engineering highlights

- Arabic and English facility classification using character n-gram TF-IDF and logistic regression.
- Multi-source Dijkstra for modeled travel-time accessibility.
- Maximal covering location optimization with lazy greedy and exact MILP benchmarking.
- Sample-average approximation for uncertain demand, growth and road speeds.
- Arabic-first RTL and English LTR planning interface.

## Evaluation

| Hospital siting, k = 5 | Coverage relative to exact optimum |
|---|---:|
| Exact MILP | 100% |
| Lazy greedy | 99.6% |
| Largest gap first | 48.3% |
| Random selection | 26.8% |

## Responsible use

This is a research and planning prototype, not an official Ministry of Health assessment. Facility-register incompleteness, modeled travel times and missing capacity and land feasibility constraints limit real-world deployment. PHC results are illustrative because OpenStreetMap covers only about 18% of the official PHC count.

Data sources include WorldPop, GASTAT, OpenStreetMap and geoBoundaries; their respective licenses apply.

## Author

**Maram Alzahrani** — AI Engineering & Research

> Source code and reproducibility assets are pending upload. This page summarizes the supplied project documentation; it is not yet a runnable repository.
