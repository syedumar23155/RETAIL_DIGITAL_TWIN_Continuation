"""
End-to-end integration tests for the Retail Digital Twin platform.

Covers:
  1. Auth enforcement & structured error codes
  2. OpenAPI 3.0 spec endpoint
  3. DuckDB-backed Overview, Cohort, Prediction, Twin, and Research endpoints
  4. Stateful Twin mutation & SQLite persistence across cache clears (restart simulation)
  5. Event Pipeline ingestion, provenance tagging, and SQLite event log restoration
  6. Markov Monte Carlo & Counterfactual Interventions with 95% Confidence Intervals
  7. Temporal leakage-free evaluation metrics & heuristic baseline parity
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("ADMIN_USERNAME", "adminuser")
os.environ.setdefault("ADMIN_PASSWORD", "Admin12345!@#xyz")
os.environ.setdefault("AUTH_SECRET", "a0b1c2d3e4f5g6h7i8j9k0l1m2n3o4p5")
os.environ.setdefault("PYTHONUTF8", "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import app  # noqa: E402
from backend.core.stateful_digital_twin import DigitalTwinStore  # noqa: E402
from backend.core.event_pipeline import EventPipeline  # noqa: E402


def _auth_headers(client):
    resp = client.post(
        "/api/auth/login",
        json={"username": os.environ["ADMIN_USERNAME"], "password": os.environ["ADMIN_PASSWORD"]},
    )
    assert resp.status_code == 200
    token = resp.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_openapi_and_auth():
    client = app.test_client()
    assert client.get("/api/health").status_code == 200

    spec_resp = client.get("/api/openapi.json")
    assert spec_resp.status_code == 200
    spec = spec_resp.get_json()
    assert spec["openapi"] == "3.0.3"
    assert "/api/twin/{visitorId}/state" in spec["paths"]

    unauth = client.get("/api/overview")
    assert unauth.status_code == 401


def test_structured_error_codes():
    client = app.test_client()
    hdr = _auth_headers(client)

    not_found = client.get("/api/nonexistent_route", headers=hdr)
    assert not_found.status_code == 404
    body = not_found.get_json()
    assert body["code"] == "NOT_FOUND"
    assert body["status"] == 404

    pred_404 = client.get("/api/prediction/999999999", headers=hdr)
    assert pred_404.status_code == 404
    assert pred_404.get_json()["code"] == "CUSTOMER_NOT_FOUND"


def test_core_analytical_endpoints():
    client = app.test_client()
    hdr = _auth_headers(client)

    assert client.get("/api/overview", headers=hdr).status_code == 200
    assert client.get("/api/cohort/options", headers=hdr).status_code == 200
    assert client.get("/api/cohort?segment=Power%20Buyer", headers=hdr).status_code == 200
    assert client.get("/api/prediction/1150086", headers=hdr).status_code == 200
    assert client.get("/api/recommendations/1150086", headers=hdr).status_code == 200

    res_resp = client.get("/api/research", headers=hdr)
    assert res_resp.status_code == 200
    research = res_resp.get_json()
    assert "heuristicBaseline" in research
    assert len(research["modelComparison"]) == 4


def test_sqlite_twin_persistence_across_restart():
    client = app.test_client()
    hdr = _auth_headers(client)

    # Reset first so test starts clean
    assert client.post("/api/twin/1150086/reset", headers=hdr).status_code == 200

    # Apply synthetic mobile cart event
    ev_resp = client.post(
        "/api/twin/1150086/event",
        json={"channel": "mobile", "event": "addtocart", "itemid": 888888, "price": 55.0},
        headers=hdr,
    )
    assert ev_resp.status_code == 200
    state_before = ev_resp.get_json()["state"]
    assert 888888 in state_before["session"]["cart_items"]

    # Simulate process restart by clearing in-memory cache
    DigitalTwinStore.get_instance()._cache.clear()

    # Fetch state again — must restore from SQLite
    restored = client.get("/api/twin/1150086/state", headers=hdr).get_json()["state"]
    assert 888888 in restored["session"]["cart_items"]

    # Clean up
    assert client.post("/api/twin/1150086/reset", headers=hdr).status_code == 200


def test_event_pipeline_and_sqlite_event_log():
    client = app.test_client()
    hdr = _auth_headers(client)

    ingest = client.post(
        "/api/events/ingest",
        json={
            "customerId": 1150086,
            "channel": "PHYSICAL_STORE",
            "eventType": "SHELF_SCAN",
            "itemId": 777777,
            "provenance": "SYNTHETIC",
        },
        headers=hdr,
    )
    assert ingest.status_code == 200, ingest.get_json()
    assert ingest.get_json()["event"]["provenance"] == "SYNTHETIC"

    # Simulate EventPipeline restart by re-instantiating from SQLite
    pipe = EventPipeline()
    assert len(pipe.get_recent_events(10)) >= 1

    # Reset twin
    client.post("/api/twin/1150086/reset", headers=hdr)


def test_markov_and_counterfactual_confidence_intervals():
    client = app.test_client()
    hdr = _auth_headers(client)

    mc = client.post(
        "/api/simulator/1150086/journey",
        json={"numSimulations": 50, "maxSteps": 10, "intervention": "NONE"},
        headers=hdr,
    )
    assert mc.status_code == 200
    metrics = mc.get_json()["metrics"]
    assert 0.0 <= metrics["ciLow"] <= metrics["purchaseProbability"] <= metrics["ciHigh"] <= 1.0

    iv = client.get("/api/simulator/1150086/interventions", headers=hdr)
    assert iv.status_code == 200
    rows = iv.get_json()["comparison"]
    assert len(rows) == 4
    for row in rows:
        assert "ciLow" in row and "ciHigh" in row
        assert "liftCiLow" in row and "liftCiHigh" in row


def test_data_trained_journey_api_and_experiment_history():
    client = app.test_client()
    hdr = _auth_headers(client)

    result = client.post(
        "/api/simulator/1150086/journey/v2",
        json={
            "numRuns": 20,
            "maxSteps": 10,
            "seed": 2026,
            "sessionGapSeconds": 1800,
            "intervention": "NONE",
        },
        headers=hdr,
    )
    assert result.status_code == 200
    body = result.get_json()
    assert body["seed"] == 2026
    assert body["backoff"] in {"segment-prior", "population-prior"}
    assert body["metrics"]["confidenceLevel"] == 0.95

    history = client.get("/api/simulator/experiments?limit=5", headers=hdr)
    assert history.status_code == 200
    assert history.get_json()["count"] >= 1


def test_temporal_evaluation_artifact():
    from backend.models.bundle import load_bundle
    from backend.utils.evaluation_metrics_loader import load_evaluation_metrics

    bundle = load_bundle()
    metrics = load_evaluation_metrics()
    engagement = metrics["engagement_model"]
    dataset = metrics["dataset"]

    assert bundle["model_name"].endswith("(Temporal)")
    assert bundle["feature_version"] == "point_in_time_temporal_v3"
    assert "Temporal point-in-time split" in dataset["split_protocol"]
    assert engagement["champion"] == "XGBoost"
    assert engagement["performance"]["rocAuc"] < 1.0
    assert len(engagement["model_comparison"]) == 4
    assert engagement["previous_lifetime_split"]["split_type"] == "random_70_15_15_lifetime_leakage"


def test_temporal_scores_are_served_from_duckdb():
    from backend.data.duckdb_engine import DuckDBEngine

    con = DuckDBEngine.get_instance().get_connection(read_only=True)
    row_count = con.execute("SELECT COUNT(*) FROM digital_twins").fetchone()[0]
    predicted = con.execute(
        "SELECT COUNT(*) FROM digital_twins WHERE predicted_buyer = 1"
    ).fetchone()[0]
    avg_probability = con.execute(
        "SELECT AVG(buy_probability) FROM digital_twins"
    ).fetchone()[0]
    con.close()

    assert row_count == 1_407_580
    assert predicted > 0
    assert 0.0 <= float(avg_probability) <= 1.0


def test_conformal_prediction_set_is_served():
    client = app.test_client()
    hdr = _auth_headers(client)
    response = client.get("/api/prediction/1150086", headers=hdr)
    assert response.status_code == 200
    body = response.get_json()
    assert body["conformal"]["confidenceLevel"] == 0.90
    assert body["conformal"]["testRows"] == 1_250_856
    assert 0.0 <= body["conformal"]["empiricalCoverage"] <= 1.0
    assert isinstance(body["conformal"]["predictionSet"], list)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS: {name}")
    print("ALL INTEGRATION TESTS PASSED")
