"""Wusool API: access baseline, facility layer, data quality and on-demand robust siting plans."""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from wusool.config import ARTIFACTS, DATA_PROCESSED, REGIONS, ROOT
from wusool.optimize.siting import STANDARD, load_model, plan

app = FastAPI(title="Wusool API", version="1.0.0",
              description="Healthcare access intelligence and robust facility siting for Saudi Arabia")
app.add_middleware(GZipMiddleware, minimum_size=1000)
AUDIT_LOG = Path(os.environ.get("WUSOOL_AUDIT_LOG", str(ARTIFACTS / "audit.log")))


@app.middleware("http")
async def audit(request: Request, call_next):
    """Operational audit trail for /api calls: time, method, path, query keys, status, duration.

    Data minimisation (PDPL): no IP address, user agent, cookies or query values are stored.
    """
    t0 = time.perf_counter()
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        rec = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "method": request.method,
               "path": request.url.path, "params": sorted(request.query_params.keys()),
               "status": response.status_code, "ms": round((time.perf_counter() - t0) * 1000, 1)}
        try:
            AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
            with AUDIT_LOG.open("a") as f:
                f.write(json.dumps(rec) + "\n")
        except OSError:
            pass
    return response
WEB = ROOT / "web"


def api_key(x_api_key: str | None = Header(default=None)):
    """Optional shared-secret auth: enforced only when WUSOOL_API_KEY is set (production)."""
    want = os.environ.get("WUSOOL_API_KEY")
    if want and x_api_key != want:
        raise HTTPException(status_code=401, detail="invalid API key")


@lru_cache(maxsize=1)
def _cells() -> pd.DataFrame:
    return pd.read_parquet(DATA_PROCESSED / "access.parquet")


@lru_cache(maxsize=1)
def _facilities() -> pd.DataFrame:
    return pd.read_parquet(DATA_PROCESSED / "facilities.parquet")


def _clean(o):
    """Replace NaN with None so responses are valid JSON."""
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v) for v in o]
    if isinstance(o, float) and o != o:
        return None
    return o


@lru_cache(maxsize=None)
def _json(name: str):
    return _clean(json.loads((ARTIFACTS / name).read_text()))


@lru_cache(maxsize=32)
def _model(service: str, region: str):
    return load_model(service, region)


def _check(region: str | None = None, service: str | None = None):
    if region is not None and region not in REGIONS:
        raise HTTPException(404, f"unknown region '{region}'")
    if service is not None and service not in STANDARD:
        raise HTTPException(404, f"unknown service '{service}'")


@app.get("/api/health")
def health():
    return {"status": "ok", "cells": len(_cells()), "facilities": len(_facilities())}


@app.get("/api/summary", dependencies=[Depends(api_key)])
def summary():
    base = _json("access_baseline.json")
    regions = []
    for r in base["regions"]:
        k = r["region"]
        en, ar, *_ = REGIONS[k]
        comp = r.get("osm_completeness")
        conf = "unknown" if comp is None else ("high" if comp >= 0.85 else "medium" if comp >= 0.65 else "low")
        regions.append({**r, "name_en": en, "name_ar": ar, "data_confidence": conf})
    return {"national": base["national"], "regions": regions}


@app.get("/api/grid", dependencies=[Depends(api_key)])
def grid(service: str = "hospital", region: str | None = None):
    """Per-cell drive time (minutes) to the nearest facility of a class, with population."""
    if service not in {"hospital", "phc", "private_clinic", "ems"}:
        raise HTTPException(404, "unknown service")
    _check(region)
    c = _cells()
    if region:
        c = c[c.region == region]
    return {"service": service, "n": len(c), "id": c.index.tolist(),
            "lon": c.lon.round(3).tolist(), "lat": c.lat.round(3).tolist(),
            "minutes": c[f"t_{service}"].round(1).tolist(), "population": c.population.round(0).astype(int).tolist(),
            "region": c.region.tolist()}


@app.get("/api/cell", dependencies=[Depends(api_key)])
def cell(lon: float, lat: float):
    c = _cells()
    i = int(np.argmin((c.lon.values - lon) ** 2 + (c.lat.values - lat) ** 2))
    r = c.iloc[i]
    if abs(r.lon - lon) > 0.02 or abs(r.lat - lat) > 0.02:
        return {"found": False}
    return {"found": True, "lon": float(r.lon), "lat": float(r.lat), "region": r.region, "governorate": r.governorate,
            "population": round(float(r.population)), "annual_visits": round(float(r.demand)),
            "elderly_share": round(float(r.elderly_share), 4), "saudi_share": round(float(r.saudi_share), 4),
            "minutes": {s: float(r[f"t_{s}"]) for s in ("hospital", "phc", "private_clinic", "ems")}}


@app.get("/api/facilities", dependencies=[Depends(api_key)])
def facilities(category: str | None = None, region: str | None = None):
    _check(region)
    f = _facilities()
    if category:
        f = f[f.category == category]
    if region:
        f = f[f.region == region]
    cols = ["id", "lon", "lat", "name", "name_en", "category", "confidence", "label_source", "amenity", "region"]
    return {"n": len(f), "items": json.loads(f[cols].to_json(orient="records", force_ascii=False))}


@app.get("/api/quality", dependencies=[Depends(api_key)])
def quality():
    q = _json("facility_classification.json")
    base = _json("access_baseline.json")
    f = _facilities()
    ex = f[(f.amenity == "hospital") & (f.category != "hospital") & f.name.notna()]
    ex = ex.groupby("category").head(3)
    examples = ex[["name", "name_en", "amenity", "category", "label_source"]].fillna("").to_dict(orient="records")
    return {"classification": q, "examples": examples, "completeness": [
        {k: r[k] for k in ("region", "hospitals_osm", "hospitals_gastat_2023", "osm_completeness", "phc_osm")}
        for r in base["regions"]], "national": base["national"]}


@app.get("/api/plans/precomputed", dependencies=[Depends(api_key)])
def precomputed(service: str = "hospital", region: str = "riyadh"):
    _check(region, service)
    return _json("siting_plans.json")[f"{service}/{region}"]


@app.get("/api/allocation", dependencies=[Depends(api_key)])
def allocation(n: int = Query(10, ge=1, le=60), service: str = "hospital"):
    """National allocation of n new facilities across regions.

    Regions are independent coverage problems, so merging every region's robust plan by marginal
    population gain is the greedy solution of the national problem.
    """
    _check(service=service)
    plans = _json("siting_plans.json")
    sites = []
    for r in REGIONS:
        for s in plans[f"{service}/{r}"]["10"]["sites"]:
            sites.append({**s, "region": r})
    sites.sort(key=lambda s: -s["added_population"])
    pick = sites[:n]
    by = {}
    for s in pick:
        by[s["region"]] = by.get(s["region"], 0) + 1
    base = _json("access_baseline.json")["national"]
    added = sum(s["added_population"] for s in pick)
    return {"n": n, "service": service, "sites": pick, "by_region": by, "added_population": added,
            "pop_beyond_standard_before": base["pop_beyond_30_hospital"] if service == "hospital" else None}


@app.get("/api/plan", dependencies=[Depends(api_key)])
def make_plan(region: str, service: str = "hospital", k: int = Query(5, ge=1, le=15),
              scenarios: int = Query(24, ge=4, le=60), exact: bool = False):
    """Robust siting plan for k new facilities in one region (lazy greedy + scenario SAA, optional MILP)."""
    _check(region, service)
    return plan(_model(service, region), _cells(), k, S=scenarios, with_exact=exact)


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


app.mount("/static", StaticFiles(directory=WEB), name="static")
