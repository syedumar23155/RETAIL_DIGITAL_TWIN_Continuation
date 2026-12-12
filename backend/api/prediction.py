"""
Retail Digital Twin — Prediction Lab API

Serves real Module 3 V2 prediction results to the frontend.

The model itself is trained/evaluated in the Module 3 pipeline.
This API reads the already-generated prediction results rather than
retraining XGBoost for every request.
"""

from flask import Blueprint, jsonify
from functools import lru_cache
from pathlib import Path
import json
import pickle
import pandas as pd
from backend.data.duckdb_engine import DuckDBEngine
from backend.models.bundle import decision_threshold
from backend.models.train_temporal import FEATURE_NAMES


prediction_bp = Blueprint("prediction", __name__)

ROOT = Path(__file__).resolve().parents[2]
CONFORMAL_CLASSIFIER_PATH = ROOT / "backend" / "artifacts" / "conformal_xgb_temporal.pkl"
CONFORMAL_REPORT_PATH = ROOT / "docs" / "cycle5" / "CONFORMAL_PREDICTION.json"


@lru_cache(maxsize=1)
def load_conformal_artifact():
    if not CONFORMAL_CLASSIFIER_PATH.exists():
        raise FileNotFoundError("Conformal classifier artifact not found")
    if not CONFORMAL_REPORT_PATH.exists():
        raise FileNotFoundError("Conformal prediction report not found")
    with CONFORMAL_CLASSIFIER_PATH.open("rb") as handle:
        classifier = pickle.load(handle)
    report = json.loads(CONFORMAL_REPORT_PATH.read_text(encoding="utf-8"))
    return classifier, report


@prediction_bp.route("/api/prediction/<int:visitor_id>", methods=["GET"])
def get_prediction(visitor_id: int):
    """
    Return the real prediction and behavioral features for one customer.
    """

    profile = DuckDBEngine.get_instance().get_twin_profile(visitor_id)

    if not profile:
        return jsonify({
            "error": f"Customer {visitor_id} not found",
            "code": "CUSTOMER_NOT_FOUND",
        }), 404

    # ---------------------------------------------------------
    # Real behavioral inputs used by Module 3 V2
    # ---------------------------------------------------------

    total_views = int(profile["total_views"])
    total_addtocarts = int(profile["total_addtocarts"])

    view_to_cart_rate = (
        (total_addtocarts / total_views) * 100
        if total_views > 0
        else 0.0
    )

    cart_rate_flag = int(total_addtocarts > 0)

    engagement_score = (
        total_views + (total_addtocarts * 3)
    )

    total_events = total_views + total_addtocarts

    activity_ratio = (
        total_addtocarts / (total_views + 1)
    )

    engagement_percentile = float(
        profile["engagement_percentile"]
    )

    buy_probability = float(
        profile["buy_probability"]
    )

    # The decision threshold comes from the trained bundle, never a literal.
    # It lives in the calibrated probability space the dataset now stores
    # (0.2135), not the reweighted score space the old 0.97 belonged to.
    threshold = decision_threshold()

    predicted_buyer = int(
        profile["predicted_buyer"]
    ) if "predicted_buyer" in profile else int(
        buy_probability >= threshold
    )

    # ---------------------------------------------------------
    # Real customer information
    # ---------------------------------------------------------

    segment = profile.get(
        "customer_segment",
        "Unknown"
    )

    clv_tier = profile.get(
        "clv_tier",
        "Unknown"
    )

    behavior_type = profile.get(
        "behavior_type",
        "Unknown"
    )

    engagement_level = profile.get(
        "engagement_level",
        "Unknown"
    )

    # ---------------------------------------------------------
    # Module 3 V2 feature importance
    #
    # These are the actual XGBoost feature importances used
    # by the project, not SHAP values.
    # ---------------------------------------------------------

    from backend.utils.evaluation_metrics_loader import load_evaluation_metrics
    eval_meta = load_evaluation_metrics()
    eng_model_meta = eval_meta.get("engagement_model", {})

    feature_importance = eng_model_meta.get("feature_importance", [])

    conformal_set = []
    conformal_report = None
    try:
        conformal, conformal_report = load_conformal_artifact()
        X_conformal = pd.DataFrame(
            [[
                float(total_views),
                float(total_addtocarts),
                float(view_to_cart_rate),
                float(cart_rate_flag),
                float(engagement_score),
                float(total_events),
                float(activity_ratio),
                float(engagement_percentile),
            ]],
            columns=FEATURE_NAMES,
        )
        _, prediction_sets = conformal.predict_set(X_conformal)
        set_mask = prediction_sets[0, :, 0]
        if set_mask[0]:
            conformal_set.append("Non-buyer")
        if set_mask[1]:
            conformal_set.append("Buyer")
    except FileNotFoundError as exc:
        return jsonify({
            "error": str(exc),
            "code": "CONFORMAL_ARTIFACT_MISSING",
        }), 503

    return jsonify({
        "visitorId": f"C-{visitor_id}",
        "rawId": visitor_id,

        # Real model output
        # Served unrounded — calibrated probabilities reach down to
        # 0.000014, which round(..., 4) would flatten to zero.
        "buyProbability": buy_probability,
        "predictedBuyer": predicted_buyer,
        "threshold": threshold,

        # Real customer state
        "segment": segment,
        "clvTier": clv_tier,
        "behaviorType": behavior_type,
        "engagementLevel": engagement_level,

        # Real model input features
        "features": {
            "totalViews": total_views,
            "totalAddToCarts": total_addtocarts,
            "viewToCartRate": round(view_to_cart_rate, 2),
            "cartRateFlag": cart_rate_flag,
            "engagementScore": engagement_score,
            "totalEvents": total_events,
            "activityRatio": round(activity_ratio, 4),
            "engagementPercentile": round(
                engagement_percentile, 1
            ),
        },

        # Feature importance
        "featureImportance": feature_importance,

        # Module 3 V2 evaluation results
        "modelPerformance": eng_model_meta.get("performance", {}),

        # Five-fold stability result
        "crossValidation": eng_model_meta.get("cross_validation", {}),

        # Other models from the actual Module 3 comparison
        "modelComparison": eng_model_meta.get("model_comparison", []),
        "conformal": {
            "confidenceLevel": conformal_report["confidenceLevel"],
            "empiricalCoverage": conformal_report["empiricalCoverage"],
            "testRows": conformal_report["testRows"],
            "testBuyers": conformal_report["testBuyers"],
            "predictionSet": conformal_set,
            "predictionSetLabels": conformal_set,
            "conformityScore": conformal_report["conformityScore"],
            "method": conformal_report["method"],
            "status": conformal_report["status"],
        },
    })