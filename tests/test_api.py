import json

import pytest
from fastapi.testclient import TestClient

from wusool.api import main
from wusool.config import DATA_PROCESSED

pytestmark = pytest.mark.skipif(not (DATA_PROCESSED / "access.parquet").exists(), reason="run the pipeline first")
client = TestClient(main.app)


def test_health_and_summary():
    assert client.get("/api/health").json()["status"] == "ok"
    s = client.get("/api/summary").json()
    assert len(s["regions"]) == 13
    assert 0 < s["national"]["share_beyond_30_hospital"] < 1
    assert {r["data_confidence"] for r in s["regions"]} <= {"high", "medium", "low", "unknown"}


def test_grid_and_cell():
    g = client.get("/api/grid?service=hospital&region=hail").json()
    assert g["n"] == len(g["lon"]) == len(g["minutes"]) == len(g["id"]) > 100
    c = client.get("/api/cell?lon=46.7&lat=24.7").json()
    assert c["found"] and c["region"] == "riyadh" and c["minutes"]["hospital"] < 15


def test_plan_is_bounded_and_returns_covered_cells():
    p = client.get("/api/plan?region=jawf&service=hospital&k=3&scenarios=8").json()
    assert len(p["sites"]) <= 3
    assert all(s["cells"] for s in p["sites"])
    assert p["robust"]["expected_visits_robust_plan"] > 0
    assert sum(s["added_population"] for s in p["sites"]) <= p["uncovered_population"] + 1


def test_allocation_merges_regional_plans():
    a = client.get("/api/allocation?n=10").json()
    assert len(a["sites"]) == 10 and sum(a["by_region"].values()) == 10
    pops = [s["added_population"] for s in a["sites"]]
    assert pops == sorted(pops, reverse=True)


def test_unknown_region_is_404():
    assert client.get("/api/plan?region=atlantis").status_code == 404


def test_api_key_enforced_when_configured(monkeypatch):
    monkeypatch.setenv("WUSOOL_API_KEY", "secret")
    assert client.get("/api/summary").status_code == 401
    assert client.get("/api/summary", headers={"X-API-Key": "secret"}).status_code == 200


def test_audit_log_has_no_personal_data(tmp_path, monkeypatch):
    log = tmp_path / "audit.log"
    monkeypatch.setattr(main, "AUDIT_LOG", log)
    client.get("/api/cell?lon=46.7&lat=24.7", headers={"User-Agent": "tester"})
    rec = json.loads(log.read_text().splitlines()[-1])
    assert set(rec) == {"ts", "method", "path", "params", "status", "ms"}
    assert rec["params"] == ["lat", "lon"] and "46.7" not in json.dumps(rec)
