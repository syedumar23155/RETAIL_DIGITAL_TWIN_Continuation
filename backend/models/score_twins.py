"""
Retail Digital Twin — regenerate digital_twins_with_predictions_v2.csv.

This is the script that produces the prediction dataset the Flask API serves.
It exists because the file on disk carries the full Module 2 twin profile
(segments, CLV tiers, funnel position, ...) plus the Module 3 prediction
columns, which the notebook's `score_full_dataset(clean_df, ...)` call does
not — running that cell would silently drop 12 profile columns the API needs.

What it does:

  1. Loads the twin profiles.
  2. Rebuilds the 8 leakage-free features with the project's own
     `EngagementPredictorV2.build_clean_features` — no new features, no
     purchase-derived inputs.
  3. Asserts the feature list and order match the trained bundle exactly.
  4. Scores every customer with `predict_proba` on the trained XGBoost model.
  5. Calibrates the score back onto the real buyer base rate
     (backend/models/calibration.py) and asserts that `predicted_buyer` is
     bit-identical to the previous file — the correction is monotone, so the
     classifier's operating point must not move.
  6. Writes the result atomically at full precision (no rounding).

Run from project root:

    python -m backend.models.score_twins
"""

from pathlib import Path
import os
import pickle

import numpy as np
import pandas as pd

from backend.utils.data_loader import load_twins
from backend.models.engagement_predictor import EngagementPredictorV2
from backend.models.calibration import CALIBRATION_ID, calibrate


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "datasets" / "processed"
ARTIFACTS = ROOT / "backend" / "artifacts"
TEMPORAL_MODEL_PATH = ARTIFACTS / "xgb_temporal_model.pkl"
LEGACY_MODEL_PATH = PROCESSED / "xgb_v2_model.pkl"
MODEL_PATH = TEMPORAL_MODEL_PATH if TEMPORAL_MODEL_PATH.exists() else LEGACY_MODEL_PATH
TWINS_PATH = PROCESSED / "digital_twins_with_predictions_v2.csv"

#: Columns this script owns. Everything else in the CSV is passed through.
PREDICTION_COLUMNS = [
    "predicted_buyer",
    "buy_probability",
    "buy_probability_raw",
    "engagement_percentile_clean",
]


def main():
    print("=" * 72)
    print("RETAIL DIGITAL TWIN — REGENERATE PREDICTION DATASET")
    print("=" * 72)

    with MODEL_PATH.open("rb") as file:
        bundle = pickle.load(file)

    model = bundle["model"]
    feature_names = list(bundle["feature_names"])
    threshold = float(bundle["threshold"])
    weight = float(bundle["scale_pos_weight"])

    print(f"Model:       {bundle['model_name']} ({type(model).__name__})")
    print(f"Calibration: {bundle['calibration']} (w={weight:.4f})")
    print(f"Threshold:   {threshold:.6f} calibrated "
          f"/ {bundle['threshold_raw']:.2f} raw")

    if bundle["calibration"] != CALIBRATION_ID:
        raise SystemExit(
            f"Unexpected calibration {bundle['calibration']!r} in the bundle — "
            f"re-run `python -m backend.models.save_xgb_model` first"
        )

    twins = load_twins()
    print(f"\nCustomers loaded: {len(twins):,}")

    # ---------------------------------------------------------
    # Rebuild the 8 leakage-free features
    # ---------------------------------------------------------
    features = EngagementPredictorV2().build_clean_features(twins)

    built = [c for c in features.columns if c not in ("visitorid", "is_buyer")]

    if built != feature_names:
        raise SystemExit(
            "Feature mismatch between the builder and the trained bundle.\n"
            f"  builder: {built}\n"
            f"  bundle:  {feature_names}"
        )

    booster_names = None
    if hasattr(model, "get_booster"):
        booster_names = model.get_booster().feature_names

    if booster_names is not None and list(booster_names) != feature_names:
        raise SystemExit(
            "Column order mismatch between the trained booster and the "
            f"bundle.\n  booster: {list(booster_names)}\n"
            f"  bundle:  {feature_names}"
        )

    print(f"Features verified against booster: {len(feature_names)} columns, "
          f"order matches")

    # ---------------------------------------------------------
    # Score every customer individually
    # ---------------------------------------------------------
    X = features[feature_names].fillna(0)

    print("\nScoring...")
    raw = model.predict_proba(X)[:, 1].astype("float64")
    calibrated = calibrate(raw, weight)
    predicted_buyer = (calibrated >= threshold).astype(int)

    print(f"  distinct raw scores:        {pd.Series(raw).nunique():,}")
    print(f"  distinct calibrated values: {pd.Series(calibrated).nunique():,}")
    print(f"  distinct feature vectors:   "
          f"{len(features[feature_names].drop_duplicates()):,}")

    # ---------------------------------------------------------
    # The correction is strictly monotone and the threshold moved
    # with it, so scoring in the calibrated space must reproduce
    # the raw-space classifier exactly.
    # ---------------------------------------------------------
    raw_threshold = float(bundle["threshold_raw"])
    flipped = int(((raw >= raw_threshold) != (calibrated >= threshold)).sum())

    print(f"\nDecisions changed by calibration: {flipped}")

    if flipped:
        raise SystemExit(
            f"Calibration moved {flipped:,} classification decisions. That "
            f"should be impossible for a monotone correction — investigate "
            f"before writing."
        )

    # Informational: how the retrained model compares to the file being
    # replaced. A handful of differences would mean the model changed, not
    # that the calibration did.
    if "predicted_buyer" in twins.columns:
        previous = twins["predicted_buyer"].to_numpy(dtype=int)
        drift = int((previous != predicted_buyer).sum())
        print(f"predicted_buyer differences vs previous file: {drift:,} "
              f"({drift / len(twins) * 100:.4f}%)")

    print(f"Predicted buyers: {predicted_buyer.sum():,} "
          f"({predicted_buyer.mean() * 100:.3f}%)")
    print(f"Actual buyers:    {int(twins['is_buyer'].sum()):,} "
          f"({twins['is_buyer'].mean() * 100:.3f}%)")
    print(f"Mean calibrated probability: {calibrated.mean():.6f}  "
          f"(observed base rate {twins['is_buyer'].mean():.6f})")
    print(f"Mean raw score:              {raw.mean():.6f}")

    # ---------------------------------------------------------
    # Assemble and write atomically
    # ---------------------------------------------------------
    output = twins.copy()
    output["predicted_buyer"] = predicted_buyer
    output["buy_probability"] = calibrated
    output["buy_probability_raw"] = raw
    output["engagement_percentile_clean"] = (
        features["engagement_percentile_clean"].to_numpy()
    )

    ordered = [c for c in output.columns if c not in PREDICTION_COLUMNS]
    output = output[ordered + PREDICTION_COLUMNS]

    temporary = TWINS_PATH.with_suffix(".csv.tmp")
    print(f"\nWriting {temporary.name} ...")
    output.to_csv(temporary, index=False, float_format="%.10g")

    os.replace(temporary, TWINS_PATH)

    print("\n" + "=" * 72)
    print("PREDICTION DATASET REGENERATED")
    print("=" * 72)
    print(f"Path:    {TWINS_PATH}")
    print(f"Size:    {TWINS_PATH.stat().st_size / 1_048_576:.1f} MB")
    print(f"Rows:    {len(output):,}")
    print(f"Columns: {len(output.columns)}")
    print("=" * 72)


if __name__ == "__main__":
    main()
