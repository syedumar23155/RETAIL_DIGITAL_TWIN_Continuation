from __future__ import annotations

import pandas as pd
import duckdb

from backend.core.learned_journey_engine import (
    JourneyConfig,
    fit_markov_matrices,
    load_fitted_matrices,
    run_monte_carlo,
    sessionize_events,
    wilson_interval,
)


def _events() -> pd.DataFrame:
    return pd.DataFrame(
        [
            [100_000, "view", "Buyer"],
            [1_900_000, "addtocart", "Buyer"],
            [3_800_000, "view", "Buyer"],
            [100_000, "view", "Passive Visitor"],
        ],
        columns=["timestamp", "event", "customer_segment"],
    ).assign(visitorid=[1, 1, 1, 2])


def test_sessionization_uses_inactivity_gap():
    sessions = sessionize_events(_events(), gap_seconds=1800)
    ids = sessions.groupby("visitorid")["session_id"].nunique().to_dict()
    assert ids[1] == 2
    assert ids[2] == 1
    # The first 1,800,000 ms is exactly 30 minutes and remains in-session.
    assert sessions.loc[sessions["visitorid"] == 1, "session_id"].tolist() == [0, 0, 1]


def test_fitted_matrices_are_normalized():
    sessions = sessionize_events(_events(), gap_seconds=1800)
    matrices, support = fit_markov_matrices(sessions, alpha=1.0, min_support=1)
    for matrix in matrices.values():
        for state, row in matrix.items():
            assert abs(sum(row.values()) - 1.0) < 1e-9
    assert "POPULATION" in matrices
    assert "POPULATION" in support


def test_seeded_monte_carlo_is_reproducible():
    config = JourneyConfig(
        visitor_id=1150086,
        num_runs=20,
        max_steps=10,
        seed=2026,
    )
    first = run_monte_carlo(config)
    second = run_monte_carlo(config)
    assert first["seed"] == second["seed"] == 2026
    assert first["outcomes"] == second["outcomes"]
    assert first["pathFrequency"] == second["pathFrequency"]
    assert first["stageDistribution"] == second["stageDistribution"]


def test_wilson_interval_is_bounded_and_contains_rate():
    low, high = wilson_interval(5, 20)
    assert 0.0 <= low <= 0.25 <= high <= 1.0


def test_invalid_config_is_rejected():
    try:
        JourneyConfig(visitor_id=0, num_runs=0).validate()
    except ValueError:
        return
    raise AssertionError("Invalid journey config was accepted")


def test_fitted_matrix_excludes_events_on_and_after_cutoff(tmp_path):
    db_path = tmp_path / "temporal_fixture.duckdb"
    connection = duckdb.connect(str(db_path))
    connection.execute(
        "CREATE TABLE events (visitorid BIGINT, timestamp BIGINT, event VARCHAR, date DATE)"
    )
    connection.execute(
        "CREATE TABLE digital_twins (visitorid BIGINT, customer_segment VARCHAR)"
    )
    connection.executemany(
        "INSERT INTO events VALUES (?, ?, ?, ?)",
        [
            (2, 1_440_000_000_000, "view", "2015-08-31"),
            (2, 1_440_001_000_000, "addtocart", "2015-09-01"),
        ],
    )
    connection.executemany(
        "INSERT INTO digital_twins VALUES (?, ?)",
        [(2, "Buyer")],
    )
    connection.close()

    matrices, support = load_fitted_matrices(
        "2015-09-01", 1800, str(db_path)
    )
    # Visitor 2's future add-to-cart is excluded. The sole pre-cutoff Browse
    # transition is the inferred session exit, with Laplace smoothing over 4 states.
    assert support["POPULATION"]["Browse"] == 1
    assert matrices["POPULATION"]["Browse"]["Cart"] == 0.2
    assert matrices["POPULATION"]["Browse"]["Exit"] == 0.4
