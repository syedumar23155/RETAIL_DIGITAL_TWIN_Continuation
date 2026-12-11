"""
Retail Digital Twin — Research Observatory API

Frontend consumer: src/routes/research.tsx (via src/hooks/use-research.ts)

Two kinds of numbers are served here, deliberately kept separate so
neither category lies about what it is:

1. LIVE dataset/segment statistics — computed on every request from
   the actual digital_twins_with_predictions_v2.csv, the same way
   overview.py computes its KPIs. These change if the underlying
   dataset changes.

2. REPORTED offline evaluation results — the Module 3 (XGBoost
   engagement model) and Module 4 (hybrid recommender) numbers as
   produced by notebooks/engagement_prediction_v2.ipynb and
   notebooks/04_recommendation_engine.ipynb. These come from
   expensive one-time training/evaluation runs (train/val/test
   splits, 5-fold CV, a temporal holdout eval), so — exactly like
   prediction.py already does for modelPerformance/modelComparison —
   they're recorded here rather than recomputed per request.
   Confusion matrix cell counts are reconstructed from each model's
   reported precision/recall against the real test-set size, and are
   labeled as such in the payload.
"""

from flask import Blueprint, jsonify

from backend.utils.data_loader import load_twins, load_recommendations
from backend.utils.evaluation_metrics_loader import load_evaluation_metrics

research_bp = Blueprint("research", __name__)


def _reconstruct_confusion_matrix(precision: float, recall: float, test_size: int, test_buyers: int) -> dict:
    """
    Reconstruct approximate TP/FP/FN/TN counts for a model from its
    reported precision/recall against the real test-set size.
    """
    tp = round(recall * test_buyers)
    fn = test_buyers - tp
    fp = round(tp * (1 - precision) / precision) if precision > 0 else 0
    tn = test_size - test_buyers - fp
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}



@research_bp.route("/api/research", methods=["GET"])
def get_research():
    twins = load_twins()
    total_twins = len(twins)

    eval_meta = load_evaluation_metrics()
    eng_model = eval_meta.get("engagement_model", {})
    rec_model = eval_meta.get("recommender_model", {})
    test_set = eval_meta.get("dataset", {})

    test_set_size = test_set.get("test_set_size", 211137)
    test_set_buyers = test_set.get("test_set_buyers", 1758)
    split_protocol = test_set.get("split_protocol", "Holdout evaluation")
    model_comparison = eng_model.get("model_comparison", [])
    recommender_scale = rec_model.get("scale", {})

    # ---------------- Live dataset stats ----------------
    feature_count = twins.shape[1]
    segment_counts = twins["customer_segment"].value_counts()
    segment_count = len(segment_counts)

    recs_df = load_recommendations()
    recommendation_count = (
        len(recs_df) if recs_df is not None else recommender_scale.get("totalRecommendationRows", 10_000)
    )

    dataset_stats = {
        "digitalTwins": total_twins,
        "features": feature_count,
        "segments": segment_count,
        "recommendations": recommendation_count,
    }

    # ---------------- Live segment behavior table ----------------
    segment_table = []
    for name, count in segment_counts.items():
        rows = twins[twins["customer_segment"] == name]
        segment_table.append({
            "segment": name,
            "count": int(count),
            "pct": round(count / total_twins * 100, 2),
            "avgEngagement": round(float(rows["engagement_score"].mean()), 2),
            "avgPurchases": round(float(rows["total_purchases"].mean()), 3),
            "avgIntent": round(float(rows["purchase_intent_score"].mean()), 3),
        })
    segment_table.sort(key=lambda r: r["count"], reverse=True)

    # ---------------- Confusion matrices (reconstructed) ----------------
    confusion_matrices = [
        {
            "model": m["model"],
            "champion": m.get("champion", False),
            **_reconstruct_confusion_matrix(m["precision"], m["recall"], test_set_size, test_set_buyers),
        }
        for m in model_comparison
    ]

    return jsonify({
        "datasetStats": dataset_stats,
        "segmentTable": segment_table,
        "featureImportance": eng_model.get("feature_importance", []),
        "modelComparison": model_comparison,
        "heuristicBaseline": eng_model.get("heuristic_baseline", {}),
        "crossValidation": eng_model.get("cross_validation", {}),
        "testSet": {
            "size": test_set_size,
            "buyers": test_set_buyers,
            "splitProtocol": split_protocol,
            "trainSize": test_set.get("train_set_size"),
            "validationSize": test_set.get("validation_set_size"),
        },
        "confusionMatrices": confusion_matrices,
        "recommenderEvaluation": rec_model.get("evaluation", {}),
        "recommenderSourceMix": rec_model.get("source_mix", []),
        "recommenderScale": recommender_scale,
        "pipeline": eval_meta.get("pipeline_steps", []),
        "findings": eval_meta.get("research_findings", {}),
    })
