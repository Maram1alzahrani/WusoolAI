# Data Card

## Sources

| Dataset | Provider | Coverage used | Licence | Role |
|---|---|---|---|---|
| Population by detailed age, gender, governorate, nationality and region | GASTAT, Saudi Census 2022 (KAPSARC Data Portal mirror; reference `portal.saudicensus.sa`) | 150 governorates × 21 age bands × 2 sexes × 2 nationalities; 31,931,202 people | Public domain | Population level and structure |
| Healthcare Statistics Publication 2024 | GASTAT | Mean annual visits: under 15 Saudi 2.7 / non-Saudi 2.2; 15+ Saudi 2.6 / non-Saudi 1.2 | Open publication | Demand rates |
| Healthcare Establishments and Workforce Statistics 2023 | GASTAT (from MOH 2023 data) | 499 hospitals nationally; Riyadh 109, Makkah 95, Eastern 84, Madinah 32, Qassim 25, Najran 16, Jawf 15, Bahah 10 | Open publication | Completeness check |
| Constrained population 2020, 100 m | WorldPop, University of Southampton | Saudi Arabia, 1.9M settled pixels | CC BY 4.0 | Spatial pattern |
| OpenStreetMap GCC extract | Geofabrik | Drivable highways inside KSA | ODbL 1.0 | Road network |
| Health facilities (OSM) | HOT export via HDX | 2,284 features | ODbL 1.0 | Facility layer |
| ADM1 / ADM2 boundaries | geoBoundaries | 13 regions, 147 governorates | ODbL / CC BY-SA 2.0 | Assignment, map |
| Admin-0 countries 1:50m | Natural Earth | Map basemap | Public domain | Map |

Regional hospital counts that are not legible in the GASTAT bulletin chart are left out of the completeness check
rather than guessed: Asir, Tabuk, Hail, Northern Borders and Jazan.

## Processing

1. **Grid.** WorldPop pixels are summed into 0.01° cells (≈1.1 km × 1.0 km), giving 54,698 populated cells.
2. **Calibration to the Census.** Each cell is assigned to a governorate by point-in-polygon. The cells of each
   governorate are rescaled to its 2022 Census total; national error is under 15 people.
   - **Dammam** is a hole in the ADM2 layer. Cells within 0.35° of its seat that fall outside every polygon are
     assigned to it.
   - **Al Muwayh** has no polygon. It is merged into the polygon that contains its seat (Taif).
   - **Al Amoah** cannot be placed. Its population is spread over the Asir cells in proportion to WorldPop.
3. **Demand.** Annual visits = population × the governorate's visit rate. The rate is the age- and
   nationality-weighted GASTAT survey rate. People aged 65+ get an uplift of ×1.6, which is an ASSUMPTION that
   can be changed in `config.py`. The national total is 67.5M visits per year.
4. **Facilities.** Records are classified (see the model card) and deduplicated within 150 m per class. The result
   is 2,102 facilities: 445 hospitals, 389 PHC centres, 364 private polyclinics, 738 pharmacies, 56 EMS stations
   and 110 other.
5. **Roads.** The graph has 1,397,461 nodes and 2,009,728 edges.
   - Drivable classes only, with private and no-access ways removed.
   - Ways are split at intersections and degree-2 chains are contracted.
   - Only the largest connected component is kept; it holds 98.4% of nodes.

## Known data issues

| Issue | Size | Handling |
|---|---|---|
| OSM mis-tagging of facilities | 29.6% of records change class | Bilingual classifier, measured on a holdout |
| OSM PHC coverage | 389 of 2,177 MOH PHCs (≈18%) | PHC results flagged as illustrative in the UI and API |
| OSM hospital coverage | 445 vs 499 nationally; Bahah 30%, Najran 63% | Per-region data-confidence label |
| Makkah OSM count above official (101 vs 95) | Hajj seasonal hospitals in Mina and Arafat are mapped | Documented |
| WorldPop 2020 vs Census 2022 levels | 37.0M vs 31.9M | Rescaled per governorate |
| Governorate names | Census and geoBoundaries publish English names only | Shown in Latin script inside `<bdi>` |

## Hand-labelled evaluation samples

- `data/raw/health/gold_sample_labelled.csv`: 300 random records, the **development** set. The keyword rules were
  written while this sample was visible.
- `data/raw/health/holdout_labelled.csv`: 150 different random records, labelled **after** the rules were frozen.
  This is the honest estimate.
- Labels were assigned by the project developer from the name and tags. Records whose type cannot be told from the
  name are labelled `unverifiable` and excluded from scoring: 37 development records and 15 holdout records. A
  domain-expert review is recommended.
