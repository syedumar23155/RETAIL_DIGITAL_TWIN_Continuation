"""
Retail Digital Twin — single cached loader for the trained XGBoost V2 bundle.

Every consumer that needs the model, its feature order, its decision threshold
or its calibration weight reads it from here, so the decision threshold is
never re-typed as a literal in an endpoint. Loaded once per process.

The bundle is produced by `python -m backend.models.save_xgb_model` and
contains:

    model                  trained XGBClassifier (200 trees, depth 6)
    feature_names          the 8 leakage-free features, in training order
    threshold              decision threshold in the calibrated space
    threshold_raw          the same threshold in the model's reweighted space
    scale_pos_weight       positive-class weight used during training
    calibration            identifier of the correction applied
    percentile_reference   sorted views + 3*carts over the full population
    model_name             "XGBoost V2"
    feature_version        "leakage_free_v2"
"""
from __future__ import annotations

from pathlib import Path
from functools import lru_cache
import pickle


ROOT = Path(__file__).resolve().parents[2]
TEMPORAL_MODEL_PATH = ROOT / "backend" / "artifacts" / "xgb_temporal_model.pkl"
LEGACY_MODEL_PATH = ROOT / "datasets" / "processed" / "xgb_v2_model.pkl"
MODEL_PATH = TEMPORAL_MODEL_PATH if TEMPORAL_MODEL_PATH.exists() else LEGACY_MODEL_PATH

REQUIRED_KEYS = (
    "model",
    "feature_names",
    "threshold",
    "scale_pos_weight",
    "calibration",
)


@lru_cache(maxsize=1)
def load_bundle() -> dict:
    """Load and validate the persisted model bundle."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"XGBoost model not found at: {MODEL_PATH}"
        )

    with MODEL_PATH.open("rb") as file:
        bundle = pickle.load(file)

    missing = [key for key in REQUIRED_KEYS if key not in bundle]

    if missing:
        raise KeyError(
            f"{MODEL_PATH.name} is missing {missing} — it predates probability "
            f"calibration. Regenerate it with "
            f"`python -m backend.models.save_xgb_model`, then "
            f"`python -m backend.models.score_twins`."
        )

    return bundle


def decision_threshold() -> float:
    """The model's decision threshold, in the calibrated probability space."""
    return float(load_bundle()["threshold"])


def positive_weight() -> float:
    """The scale_pos_weight baked into training, for calibrating raw scores."""
    return float(load_bundle()["scale_pos_weight"])
