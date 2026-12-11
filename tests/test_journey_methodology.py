from __future__ import annotations

import pandas as pd

from backend.core.learned_journey_engine import (
    JourneyConfig,
    fit_markov_matrices,
    run_monte_carlo,
    sessionize_events,
    wilson_interval,
)


def _events() -> pd.DataFrame:
    return pd.DataFrame(
        [
            [100, "view", "Buyer"],
            [1900, "addtocart", "Buyer"],
            [3800, "view", "Buyer"],
            [100, "view", "Passive Visitor"],
        ],
        columns=["timestamp", "event", "customer_segment"],
    ).assign(visitorid=[1, 1, 1, 2])


def test_sessionization_uses_inactivity_gap():
    sessions = sessionize_events(_events(), gap_seconds=1800)
    ids = sessions.groupby("visitorid")["session_id"].nunique().to_dict()
    assert ids[1] == 2
    assert ids[2] == 1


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
