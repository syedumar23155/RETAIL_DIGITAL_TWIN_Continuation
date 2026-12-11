"""
Retail Digital Twin — Leakage-Free Temporal Engagement Model Training & Evaluation.

Eliminates same-window lifetime leakage by computing point-in-time features
strictly before a cutoff date and predicting future transactions after that cutoff:
  - Train/Val Observation: date < 2015-08-15  -> Target: transaction in [2015-08-15, 2015-09-01)
  - Test Observation:      date < 2015-09-01  -> Target: transaction >= 2015-09-01

Preserves the 8-feature bundle contract (`xgb_v2_model.pkl`) and updates
`datasets/processed/evaluation_metrics.json` with both the new temporal
benchmarks and the old lifetime-split benchmarks for transparent comparison.

Run from project root:
    python -m backend.models.train_temporal
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler

from backend.models.calibration import (
    CALIBRATION_ID,
    calibrate,
    implied_positive_weight,
)

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
ARTIFACTS_DIR = ROOT / "backend" / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "xgb_temporal_model.pkl"
BASE_METRICS_PATH = ROOT / "datasets" / "processed" / "evaluation_metrics.json"
METRICS_PATH = ARTIFACTS_DIR / "evaluation_metrics.json"

FEATURE_NAMES = [
    "total_views",
    "total_addtocarts",
    "view_to_cart_rate",
    "cart_rate_flag",
    "engagement_score_clean",
    "total_events_clean",
    "activity_ratio",
    "engagement_percentile_clean",
]


def extract_point_in_time_dataset(
    con: duckdb.DuckDBPyConnection,
    obs_end: str,
    tgt_start: str,
    tgt_end: str | None = None,
) -> pd.DataFrame:
    """Build point-in-time features strictly before `obs_end` and future target in [tgt_start, tgt_end)."""
    tgt_filter = f"date >= '{tgt_start}'" + (f" AND date < '{tgt_end}'" if tgt_end else "")
    query = f"""
        WITH obs AS (
            SELECT
                visitorid,
                SUM(CASE WHEN event = 'view' THEN 1 ELSE 0 END) AS total_views,
                SUM(CASE WHEN event = 'addtocart' THEN 1 ELSE 0 END) AS total_addtocarts
            FROM events
            WHERE date < '{obs_end}'
            GROUP BY visitorid
        ),
        tgt AS (
            SELECT DISTINCT visitorid, 1 AS is_buyer
            FROM events
            WHERE event = 'transaction' AND {tgt_filter}
        )
        SELECT
            obs.visitorid,
            obs.total_views,
            obs.total_addtocarts,
            COALESCE(tgt.is_buyer, 0) AS is_buyer
        FROM obs
        LEFT JOIN tgt USING (visitorid)
    """
    df = con.execute(query).df()

    feat = pd.DataFrame()
    feat["visitorid"] = df["visitorid"]
    feat["total_views"] = df["total_views"].astype(float)
    feat["total_addtocarts"] = df["total_addtocarts"].astype(float)
    feat["view_to_cart_rate"] = np.where(
        feat["total_views"] > 0,
        np.round(feat["total_addtocarts"] / feat["total_views"] * 100.0, 2),
        0.0,
    )
    feat["cart_rate_flag"] = (feat["total_addtocarts"] > 0).astype(int)
    feat["engagement_score_clean"] = feat["total_views"] * 1.0 + feat["total_addtocarts"] * 3.0
    feat["total_events_clean"] = feat["total_views"] + feat["total_addtocarts"]
    feat["activity_ratio"] = np.round(feat["total_addtocarts"] / (feat["total_views"] + 1.0), 4)
    feat["engagement_percentile_clean"] = np.round(
        feat["engagement_score_clean"].rank(pct=True) * 100.0, 1
    )
    feat["is_buyer"] = df["is_buyer"].astype(int)
    return feat


def optimize_threshold(y_true: np.ndarray, raw_probs: np.ndarray) -> tuple[float, float]:
    best_t, best_f1 = 0.5, 0.0
    for t in np.arange(0.05, 0.99, 0.01):
        preds = (raw_probs >= t).astype(int)
        score = f1_score(y_true, preds, zero_division=0)
        if score > best_f1:
            best_f1 = float(score)
            best_t = float(round(t, 2))
    return best_t, best_f1


def eval_binary(y_true: np.ndarray, probs: np.ndarray, preds: np.ndarray) -> dict:
    return {
        "rocAuc": round(float(roc_auc_score(y_true, probs)), 4),
        "prAuc": round(float(average_precision_score(y_true, probs)), 4),
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
    }


def main():
    print("=" * 72)
    print("LEAKAGE-FREE TEMPORAL RETRAINING (Point-in-Time Features)")
    print("=" * 72)

    con = duckdb.connect(str(DB_PATH), read_only=True)
    bounds = con.execute("""
        SELECT
            MIN(date) AS first_date,
            MAX(date) AS last_date,
            COUNT(*) AS event_count
        FROM events
    """).fetchone()
    con.close()
    print(
        f"Dataset bounds: {bounds[0]} to {bounds[1]} "
        f"({bounds[2]:,} observed events)"
    )

    con = duckdb.connect(str(DB_PATH), read_only=True)
    train_full = extract_point_in_time_dataset(con, "2015-08-15", "2015-08-15", "2015-09-01")
    test_df = extract_point_in_time_dataset(con, "2015-09-01", "2015-09-01", None)
    con.close()

    assert len(train_full) > 0, "Temporal training pool is empty"
    assert len(test_df) > 0, "Temporal test set is empty"
    assert int(train_full["is_buyer"].sum()) > 0, "Temporal training target has no positives"
    assert int(test_df["is_buyer"].sum()) > 0, "Temporal test target has no positives"
    assert set(train_full.columns) == set(FEATURE_NAMES + ["visitorid", "is_buyer"])
    assert set(test_df.columns) == set(FEATURE_NAMES + ["visitorid", "is_buyer"])

    print(
        f"Train/Val pool (obs < 2015-08-15 -> buy Aug 15-31): "
        f"N={len(train_full):,}, positives={int(train_full['is_buyer'].sum()):,}"
    )
    print(
        f"Test set       (obs < 2015-09-01 -> buy >= Sep 1):   "
        f"N={len(test_df):,}, positives={int(test_df['is_buyer'].sum()):,}"
    )

    X_pool = train_full[FEATURE_NAMES]
    y_pool = train_full["is_buyer"].values
    X_train, X_val, y_train, y_val = train_test_split(
        X_pool, y_pool, test_size=0.20, random_state=42, stratify=y_pool
    )
    X_test = test_df[FEATURE_NAMES]
    y_test = test_df["is_buyer"].values

    scale_pos_weight = float((y_train == 0).sum() / max((y_train == 1).sum(), 1))
    print(f"Train={len(X_train):,} (pos={int(y_train.sum())}), Val={len(X_val):,} (pos={int(y_val.sum())}), scale_pos_weight={scale_pos_weight:.2f}")

    # 1. Heuristic Baseline on exact same temporal test set
    heur_preds = (X_test["cart_rate_flag"].values == 1).astype(int)
    heuristic_metrics = {
        "rule": "cart_rate_flag == 1 (addtocart > 0 in observation window)",
        "accuracy": round(float(accuracy_score(y_test, heur_preds)), 4),
        "precision": round(float(precision_score(y_test, heur_preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, heur_preds, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, heur_preds, zero_division=0)), 4),
        "rocAuc": round(float(roc_auc_score(y_test, heur_preds)), 4),
        "prAuc": round(float(average_precision_score(y_test, heur_preds)), 4),
    }
    print(f"\n[Heuristic Baseline] Test F1={heuristic_metrics['f1']:.4f}, Precision={heuristic_metrics['precision']:.4f}, Recall={heuristic_metrics['recall']:.4f}, ROC-AUC={heuristic_metrics['rocAuc']:.4f}, PR-AUC={heuristic_metrics['prAuc']:.4f}")

    # 2. Train 4 models on temporal train set
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_val_s = scaler.transform(X_val)
    X_test_s = scaler.transform(X_test)

    lr = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
    lr.fit(X_train_s, y_train)
    lr_t, _ = optimize_threshold(y_val, lr.predict_proba(X_val_s)[:, 1])
    lr_probs = lr.predict_proba(X_test_s)[:, 1]
    lr_res = eval_binary(y_test, lr_probs, (lr_probs >= lr_t).astype(int))

    rf = RandomForestClassifier(
        n_estimators=100, max_depth=8, class_weight="balanced", random_state=42, n_jobs=-1
    )
    rf.fit(X_train, y_train)
    rf_t, _ = optimize_threshold(y_val, rf.predict_proba(X_val)[:, 1])
    rf_probs = rf.predict_proba(X_test)[:, 1]
    rf_res = eval_binary(y_test, rf_probs, (rf_probs >= rf_t).astype(int))

    gb = GradientBoostingClassifier(n_estimators=50, max_depth=4, learning_rate=0.08, random_state=42)
    gb.fit(X_train, y_train)
    gb_t, _ = optimize_threshold(y_val, gb.predict_proba(X_val)[:, 1])
    gb_probs = gb.predict_proba(X_test)[:, 1]
    gb_res = eval_binary(y_test, gb_probs, (gb_probs >= gb_t).astype(int))

    xgb_model = xgb.XGBClassifier(
        n_estimators=100,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        eval_metric="logloss",
        verbosity=0,
        max_depth=3,
        min_child_weight=10,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_lambda=10.0,
        learning_rate=0.05,
        n_jobs=-1,
    )
    xgb_model.fit(X_train, y_train)
    xgb_val_raw = xgb_model.predict_proba(X_val)[:, 1]
    xgb_t_raw, _ = optimize_threshold(y_val, xgb_val_raw)
    xgb_t_cal = float(calibrate(xgb_t_raw, scale_pos_weight))

    xgb_test_raw = xgb_model.predict_proba(X_test)[:, 1]
    xgb_test_cal = calibrate(xgb_test_raw, scale_pos_weight)
    xgb_preds = (xgb_test_cal >= xgb_t_cal).astype(int)
    xgb_res = eval_binary(y_test, xgb_test_cal, xgb_preds)

    # 5-fold CV on train_full
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_aucs = cross_val_score(
        xgb.XGBClassifier(
            n_estimators=100,
            scale_pos_weight=scale_pos_weight,
            random_state=42,
            eval_metric="logloss",
            verbosity=0,
            max_depth=3,
            min_child_weight=10,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=10.0,
            learning_rate=0.05,
            n_jobs=-1,
        ),
        X_pool,
        y_pool,
        cv=cv,
        scoring="roc_auc",
    )

    brier_raw = float(brier_score_loss(y_test, xgb_test_raw))
    brier_cal = float(brier_score_loss(y_test, xgb_test_cal))
    logloss_cal = float(log_loss(y_test, np.clip(xgb_test_cal, 1e-6, 1 - 1e-6)))

    print("\n[Temporal Test Results (obs < Sep 1 -> buy >= Sep 1)]")
    for name, res in [
        ("XGBoost", xgb_res),
        ("Gradient Boosting", gb_res),
        ("Random Forest", rf_res),
        ("Logistic Regression", lr_res),
    ]:
        print(
            f"  {name:20s} | ROC-AUC={res['rocAuc']:.4f} | PR-AUC={res['prAuc']:.4f} "
            f"| F1={res['f1']:.4f} | P={res['precision']:.4f} | R={res['recall']:.4f}"
        )
    print(f"  5-Fold CV ROC-AUC: {cv_aucs.mean():.4f} +/- {cv_aucs.std():.4f}")
    print(f"  XGBoost Brier: raw={brier_raw:.6f} -> calibrated={brier_cal:.6f}, LogLoss={logloss_cal:.6f}")
    print(f"  Thresholds: raw={xgb_t_raw:.4f}, calibrated={xgb_t_cal:.4f}")

    # Save updated xgb_v2_model.pkl bundle
    percentile_reference = np.sort(
        (test_df["total_views"].values * 1.0 + test_df["total_addtocarts"].values * 3.0).astype(float)
    )
    bundle = {
        "model": xgb_model,
        "feature_names": FEATURE_NAMES,
        "threshold": xgb_t_cal,
        "threshold_raw": xgb_t_raw,
        "scale_pos_weight": float(scale_pos_weight),
        "calibration": CALIBRATION_ID,
        "percentile_reference": percentile_reference,
        "model_name": "XGBoost V2 (Temporal)",
        "feature_version": "point_in_time_temporal_v3",
    }
    assert abs(implied_positive_weight(xgb_model) - scale_pos_weight) < 1e-6
    with MODEL_PATH.open("wb") as f:
        pickle.dump(bundle, f, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"\nSaved temporal model bundle to {MODEL_PATH}")

    # Feature importance
    importances = xgb_model.feature_importances_
    fi_labels = {
        "total_addtocarts": "Cart Additions (total_addtocarts)",
        "total_views": "Total Views (total_views)",
        "engagement_score_clean": "Engagement Score",
        "view_to_cart_rate": "View-to-Cart Rate",
        "activity_ratio": "Activity Ratio",
        "total_events_clean": "Total Pre-Purchase Events",
        "cart_rate_flag": "Cart Activity Flag",
        "engagement_percentile_clean": "Engagement Percentile",
    }
    fi_list = sorted(
        [
            {"feature": fi_labels[f], "value": round(float(v), 4)}
            for f, v in zip(FEATURE_NAMES, importances)
        ],
        key=lambda x: x["value"],
        reverse=True,
    )

    # Update evaluation_metrics.json, preserving previous leaky split for comparison
    src_metrics = METRICS_PATH if METRICS_PATH.exists() else BASE_METRICS_PATH
    with src_metrics.open("r", encoding="utf-8") as f:
        metrics = json.load(f)

    with BASE_METRICS_PATH.open("r", encoding="utf-8") as f:
        original_metrics = json.load(f)
    legacy_engagement = original_metrics["engagement_model"]
    legacy_xgb = legacy_engagement.get("champion_metrics") or legacy_engagement.get("performance") or {}
    previous_leaky = {
        "split_type": "random_70_15_15_lifetime_leakage",
        "test_set_size": original_metrics["dataset"].get("test_set_size"),
        "test_set_buyers": original_metrics["dataset"].get("test_set_buyers"),
        "xgboost": legacy_xgb,
        "heuristic_baseline": legacy_engagement.get("heuristic_baseline", {}),
    }

    metrics["version"] = "3.0.0"
    metrics["generated_at"] = "2026-11-27"
    metrics["dataset"]["split_protocol"] = (
        "Temporal point-in-time split: Train/Val obs < 2015-08-15 (target Aug 15-31); "
        "Test obs < 2015-09-01 (target >= 2015-09-01)"
    )
    metrics["dataset"]["test_set_size"] = int(len(test_df))
    metrics["dataset"]["test_set_buyers"] = int(y_test.sum())
    metrics["dataset"]["train_set_size"] = int(len(X_train))
    metrics["dataset"]["train_set_buyers"] = int(y_train.sum())
    metrics["dataset"]["validation_set_size"] = int(len(X_val))
    metrics["dataset"]["validation_set_buyers"] = int(y_val.sum())

    metrics["engagement_model"]["model_name"] = "XGBoost V2 (Temporal Point-in-Time)"
    metrics["engagement_model"]["previous_lifetime_split"] = previous_leaky
    temporal_champion = {
        **xgb_res,
        "averagePrecision": xgb_res["prAuc"],
        "threshold": round(xgb_t_cal, 4),
        "threshold_raw": round(xgb_t_raw, 4),
        "scale_pos_weight": round(scale_pos_weight, 4),
        "brier_raw": round(brier_raw, 6),
        "brier_calibrated": round(brier_cal, 6),
        "log_loss": round(logloss_cal, 6),
    }
    metrics["engagement_model"]["champion_metrics"] = temporal_champion
    metrics["engagement_model"]["champion"] = "XGBoost"
    metrics["engagement_model"]["decision_threshold_calibrated"] = round(xgb_t_cal, 4)
    metrics["engagement_model"]["decision_threshold_raw"] = round(xgb_t_raw, 4)
    metrics["engagement_model"]["scale_pos_weight"] = round(scale_pos_weight, 4)
    metrics["engagement_model"]["performance"] = {
        "model": "XGBoost",
        "accuracy": temporal_champion["accuracy"],
        "precision": temporal_champion["precision"],
        "recall": temporal_champion["recall"],
        "f1": temporal_champion["f1"],
        "rocAuc": temporal_champion["rocAuc"],
        "averagePrecision": temporal_champion["averagePrecision"],
        "threshold": temporal_champion["threshold"],
        "brierRaw": temporal_champion["brier_raw"],
        "brierCalibrated": temporal_champion["brier_calibrated"],
        "logLoss": temporal_champion["log_loss"],
    }
    metrics["engagement_model"]["cross_validation"] = {
        "model": "XGBoost",
        "folds": 5,
        "foldAuc": [round(float(value), 4) for value in cv_aucs],
        "mean_auc": round(float(cv_aucs.mean()), 4),
        "std_auc": round(float(cv_aucs.std()), 4),
        "meanAuc": round(float(cv_aucs.mean()), 4),
        "stdAuc": round(float(cv_aucs.std()), 4),
    }
    metrics["engagement_model"]["heuristic_baseline"] = {
        "label": "Heuristic (addtocart > 0 in observation window)",
        **heuristic_metrics,
    }
    metrics["engagement_model"]["model_comparison"] = [
        {"model": "XGBoost", **xgb_res, "avgPrecision": xgb_res["prAuc"], "threshold": round(xgb_t_cal, 4), "champion": True, "status": "Champion (Temporal)"},
        {"model": "Gradient Boosting", **gb_res, "avgPrecision": gb_res["prAuc"], "threshold": round(gb_t, 4), "champion": False, "status": "Evaluated"},
        {"model": "Random Forest", **rf_res, "avgPrecision": rf_res["prAuc"], "threshold": round(rf_t, 4), "champion": False, "status": "Evaluated"},
        {"model": "Logistic Regression", **lr_res, "avgPrecision": lr_res["prAuc"], "threshold": round(lr_t, 4), "champion": False, "status": "Baseline"},
    ]
    metrics["engagement_model"]["feature_importance"] = fi_list

    with METRICS_PATH.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print(f"Updated evaluation metrics at {METRICS_PATH}")


if __name__ == "__main__":
    main()
