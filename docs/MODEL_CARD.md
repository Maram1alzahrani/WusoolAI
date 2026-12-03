# Model Card

Wusool has two learned or optimised components. Both feed a planning decision, not a clinical one.

## A. Health-facility classifier

| | |
|---|---|
| Task | Map an OSM health feature to `hospital`, `phc`, `private_clinic`, `pharmacy`, `ems` or `other` |
| Input | Arabic and English names (normalised: diacritics removed, alef, ta marbuta and ya unified) plus `amenity` and `healthcare` tags |
| Model | Character n-gram TF-IDF (2–5, `char_wb`) plus one-hot tags → logistic regression (C = 4, balanced) |
| Supervision | **Weak.** Ordered bilingual keyword rules label 1,477 non-evaluation records; the classifier learns from them |
| Production label | Hybrid: the rule when it fires (81% of records), otherwise the classifier. Unnamed low-confidence records are flagged `unverified` |

**Results on the 150-record holdout** (labelled after the rules were frozen; 135 verifiable):

| Method | Accuracy | Macro-F1 | Hospital F1 | PHC F1 |
|---|---:|---:|---:|---:|
| Raw OSM tags (naive mapping) | 0.748 | 0.502 | 0.771 | 0.667 |
| Keyword rules | 0.911 | 0.892 | 1.000 | 0.947 |
| Weakly supervised classifier | 0.956 | 0.930 | 0.982 | 0.984 |
| **Hybrid (production)** | **0.956** | **0.930** | **0.982** | **0.984** |

On the development sample the rules score higher (0.954), because they were written against it. On the holdout the
classifier generalises better than the rules: it recovers brands (`Nahdi`, `Al-Dawaa`), transliterations and
misspellings (`مركزصحي`, `الرعياة`). The holdout has only one EMS record, so macro-F1 there is noisy.

**Effect.** 774 features tagged `amenity=hospital` become 445 hospitals after classification and deduplication,
against an official 499. Without this step, the hospital access gap would be understated.

## B. Robust facility-siting engine

**Problem.** For a region and a service (hospital, standard 30 min; PHC, standard 15 min), choose *k* candidate sites
that maximise the annual visits from currently uncovered cells that fall within the standard. This is the Maximal
Covering Location Problem.

**Candidates.** The demand-weighted centroid of uncovered demand in each block (0.08° for hospitals, 0.03° for PHC).
At most 350 candidates are kept per problem.

**Coverage.** A Dijkstra search from each candidate over the regional subgraph, plus off-road legs at 20 km/h. Times
are stored up to T / 0.7, so speed scenarios can be applied without recomputing.

**Solvers.**
- **Lazy greedy.** The objective is monotone submodular, so greedy reaches at least (1 − 1/e) of the optimum.
- **Exact MILP.** Solved with CBC through PuLP, with a 60–120 s limit. Every one of the 52 evaluation problems solved
  to proven optimality.

**Uncertainty scenarios.** Each scenario draws three things:
- a cell demand multiplier, exp(N(0, 0.25²));
- a governorate growth factor, N(1, 0.06²);
- a network speed factor, U(0.70, 1.00).

**Robust plan.** A sample-average approximation over 24 scenarios, solved by greedy.

### Evaluation (`python -m wusool.evaluate`; 13 regions × 2 services × k ∈ {5, 10})

Columns 2–4 show coverage as a share of the exact optimum (nominal scenario). The last three columns are out of
sample: both plans are re-scored on 200 fresh scenarios (seed 2027) that the optimiser never saw.

| | Greedy | Largest-gap-first | Random | Robust: mean | Robust: worst 5% | Robust ≥ nominal |
|---|---:|---:|---:|---:|---:|---:|
| Hospital, k = 5 | 0.996 (min 0.967) | 0.483 | 0.268 | **+6.5%** | **+17.9%** | 81% of scenarios |
| Hospital, k = 10 | 0.994 (min 0.969) | 0.491 | 0.415 | +5.6% | +14.4% | 79% |
| PHC, k = 5 | 0.994 (min 0.963) | 0.556 | 0.245 | +3.3% | +8.6% | 77% |
| PHC, k = 10 | 0.994 (min 0.984) | 0.497 | 0.440 | +3.4% | +9.4% | 81% |

**Trade-off, stated plainly.** In the single nominal scenario the robust plan reaches 97.2–97.9% of the optimum.
It gives up about 2–3% of "best-case" coverage to gain 6–18% in the scenarios planners actually fear. The main
mechanism is speed: nominal plans place sites at the edge of the 30-minute isochrone, and those sites lose their
coverage first when real speeds fall below free flow.

**Why "largest gap first" fails.** Ranking candidates by the uncovered demand around them ignores overlap.
Neighbouring candidates serve the same people, so this heuristic reaches only 48–56% of the optimum.

## Intended use and limits

- **Intended use.** Strategic planning and screening: where to study new hospitals or PHC centres, and how to
  compare regions. It is not for real-time EMS dispatch or clinical decisions.
- **Limits.**
  - No facility capacity: there are no bed counts per facility.
  - Free-flow speeds, covered only through the scenarios.
  - An undirected network.
  - PHC data is incomplete.
  - Demand rates are national survey averages by age band and nationality.
