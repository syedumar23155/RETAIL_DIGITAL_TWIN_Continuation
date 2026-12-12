"""Run split-conformal calibration for the temporal XGBoost purchase model."""

from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import duckdb
import numpy as np
from sklearn.model_selection import train_test_split
from mapie.classification import SplitConformalClassifier

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.models.bundle import load_bundle
from backend.models.train_temporal import FEATURE_NAMES, extract_point_in_time_dataset


DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
CLASSIFIER_PATH = ROOT / "backend" / "artifacts" / "conformal_xgb_temporal.pkl"
REPORT_PATH = ROOT / "docs" / "cycle5" / "CONFORMAL_PREDICTION.json"
CONFIDENCE_LEVEL = 0.90
BATCH_SIZE = 100_000


def main() -> None:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    calibration_pool = extract_point_in_time_dataset(
        con,
        "2015-08-15",
        "2015-08-15",
        "2015-09-01",
    )
    test_df = extract_point_in_time_dataset(
        con,
        "2015-09-01",
        "2015-09-01",
        None,
    )
    con.close()

    X_pool = calibration_pool[FEATURE_NAMES]
    y_pool = calibration_pool["is_buyer"].to_numpy(dtype=int)
    X_test = test_df[FEATURE_NAMES]
    y_test = test_df["is_buyer"].to_numpy(dtype=int)

    # Keep this split protocol separate from the champion's temporal training.
    # The 20% validation slice is used only to calibrate conformal thresholds.
    X_conformal, X_discard, y_conformal, y_discard = train_test_split(
        X_pool,
        y_pool,
        test_size=0.80,
        random_state=42,
        stratify=y_pool,
    )

    model = load_bundle()["model"]
    conformal = SplitConformalClassifier(
        estimator=model,
        confidence_level=CONFIDENCE_LEVEL,
        conformity_score="lac",
        prefit=True,
        random_state=42,
    )
    conformal.conformalize(X_conformal, y_conformal)

    covered = 0
    singleton_count = 0
    both_count = 0
    empty_count = 0

    for start in range(0, len(X_test), BATCH_SIZE):
        stop = min(start + BATCH_SIZE, len(X_test))
        _, prediction_sets = conformal.predict_set(X_test.iloc[start:stop])
        set_matrix = prediction_sets[:, :, 0]
        y_batch = y_test[start:stop]
        covered += int(
            sum(
                set_matrix[index, int(y_batch[index])]
                for index in range(len(y_batch))
            )
        )
        singleton_count += int(np.sum(set_matrix.sum(axis=1) == 1))
        both_count += int(np.sum(set_matrix.sum(axis=1) == 2))
        empty_count += int(np.sum(set_matrix.sum(axis=1) == 0))

    total = len(X_test)
    report = {
        "method": "MAPIE SplitConformalClassifier",
        "conformityScore": "lac",
        "confidenceLevel": CONFIDENCE_LEVEL,
        "dataset": "RetailRocket",
        "protocol": "Temporal holdout: calibration pool obs < 2015-09-01, test obs < 2015-09-01 -> transactions >= 2015-09-01",
        "calibrationRows": int(len(X_conformal)),
        "testRows": int(total),
        "testBuyers": int(y_test.sum()),
        "empiricalCoverage": covered / total,
        "singletonSetRows": singleton_count,
        "bothLabelSetRows": both_count,
        "emptySetRows": empty_count,
        "singletonSetShare": singleton_count / total,
        "bothLabelSetShare": both_count / total,
        "emptySetShare": empty_count / total,
        "modelArtifact": "backend/artifacts/xgb_temporal_model.pkl",
        "status": "Reproduced",
    }

    CLASSIFIER_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CLASSIFIER_PATH.open("wb") as handle:
        pickle.dump(conformal, handle)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
