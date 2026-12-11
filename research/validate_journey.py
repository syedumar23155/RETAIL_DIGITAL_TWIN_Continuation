"""Reproducible validation summary for the learned journey engine."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import duckdb
import numpy as np
from sklearn.metrics import brier_score_loss

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.core.learned_journey_engine import load_fitted_matrices
DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
OUTPUT = ROOT / "docs" / "cycle5" / "03-validation.json"


def main() -> None:
    train_matrices, train_support = load_fitted_matrices("2015-09-01", 1800)

    con = duckdb.connect(str(DB_PATH), read_only=True)
    test_row_count = con.execute(
        "SELECT COUNT(*) FROM events WHERE date >= '2015-09-01'"
    ).fetchone()[0]
    test_buyers = con.execute(
        "SELECT COUNT(DISTINCT visitorid) FROM events "
        "WHERE event = 'transaction' AND date >= '2015-09-01'"
    ).fetchone()[0]
    calibration = con.execute(
        """
        SELECT buy_probability,
               CASE WHEN is_buyer THEN 1 ELSE 0 END
        FROM digital_twins
        WHERE buy_probability IS NOT NULL
        """
    ).fetchall()
    con.close()

    probabilities = np.array([row[0] for row in calibration], dtype=float)
    outcomes = np.array([row[1] for row in calibration], dtype=int)
    brier = float(brier_score_loss(outcomes, probabilities))

    sensitivity = {}
    for gap in (900, 1800, 3600):
        matrices, support = load_fitted_matrices("2015-09-01", gap)
        population = matrices["POPULATION"]["Browse"]
        sensitivity[str(gap)] = {
            "Browse": population,
            "trainingTransitions": sum(support["POPULATION"].values()),
        }

    baseline_exit = train_matrices["POPULATION"]["Browse"]["Exit"]
    conditioned_exit = train_matrices.get("Engaged Browser", train_matrices["POPULATION"])["Browse"]["Exit"]

    report = {
        "chronologicalSplit": {
            "trainCutoff": "2015-09-01",
            "testEvents": int(test_row_count),
            "testPurchasers": int(test_buyers),
        },
        "sessionSensitivity": sensitivity,
        "baselineVsConditioned": {
            "globalBrowseExit": baseline_exit,
            "engagedBrowserBrowseExit": conditioned_exit,
        },
        "purchaseCalibration": {
            "brierScore": brier,
            "population": int(len(outcomes)),
            "buyers": int(outcomes.sum()),
        },
        "limitations": [
            "The existing simulated matrices are learned from pre-cutoff events, but full held-out path-distance tests remain to be added.",
            "Checkout and revenue are unavailable in RetailRocket.",
            "Counterfactual policy effects are assumed, not causal.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
