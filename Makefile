PY ?= python
export PYTHONPATH := .

.PHONY: data pipeline graph demand facilities access siting evaluate geo serve test docker
data:        ## download raw public datasets (idempotent)
	$(PY) scripts/download_data.py
graph:       ## OSM -> drivable road graph
	$(PY) -m wusool.network.osm_graph
demand:      ## WorldPop + Census 2022 -> demand grid
	$(PY) -m wusool.data.population
facilities:  ## classify + deduplicate OSM health facilities, evaluate on gold samples
	$(PY) -m wusool.facilities.classify
access:      ## drive times and regional baseline
	$(PY) -m wusool.access.travel
siting:      ## robust siting plans for 13 regions x 2 services
	$(PY) -m wusool.optimize.siting
evaluate:    ## baselines, exact optimum, out-of-sample robustness, figures, results.md
	$(PY) -m wusool.evaluate
geo:
	$(PY) scripts/build_geo.py
pipeline: data graph demand facilities access siting evaluate geo
serve:
	uvicorn wusool.api.main:app --host 0.0.0.0 --port 8000
test:
	$(PY) -m pytest -q
docker:
	docker compose up --build
