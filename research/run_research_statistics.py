"""Bootstrap confidence intervals, feature ablations, and paired significance tests.

Evaluates the saved temporal XGBoost champion against the cart-activity heuristic
baseline on the post-2015-09-01 temporal holdout, and evaluates the temporal
HybridRecommender against the Popularity baseline on September 2015 transactions.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.core.recommender_cache import get_recommender  # noqa: E402
from backend.models.bundle import load_bundle  # noqa: E402
from backend.models.calibration import calibrate  # noqa: E402
from backend.models.train_temporal import FEATURE_NAMES, extract_point_in_time_dataset  # noqa: E402

DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
OUT_JSON = ROOT / "docs" / "cycle5" / "BOOTSTRAP_AND_RECOMMENDER_RESULTS.json"
OUT_MD = ROOT / "docs" / "cycle5" / "BOOTSTRAP_AND_RECOMMENDER_RESULTS.md"
MODEL_BOOTSTRAPS = 200
RECOMMENDER_BOOTSTRAPS = 1000
RANDOM_SEED = 2026


def bootstrap_ci(differences: np.ndarray) -> dict[str, float]:
    """Return mean and percentile 95% CI plus two-sided bootstrap p-value."""
    values = np.asarray(differences, dtype=float)
    if len(values) == 0:
        return {"estimate": 0.0, "ciLow": 0.0, "ciHigh": 0.0, "pTwoSided": 1.0}
    estimate = float(values.mean())
    low, high = np.quantile(values, [0.025, 0.975])
    positive = float(np.mean(values >= 0))
    negative = float(np.mean(values <= 0))
    p_value = min(1.0, 2.0 * min(positive, negative))
    return {
        "estimate": estimate,
        "ciLow": float(low),
        "ciHigh": float(high),
        "pTwoSided": p_value,
    }


def exact_mcnemar(a: np.ndarray, b: np.ndarray) -> dict[str, float | int]:
    """Exact two-sided McNemar binomial test over paired binary outcomes."""
    first = np.asarray(a, dtype=bool)
    second = np.asarray(b, dtype=bool)
    first_only = int(np.sum(first & ~second))
    second_only = int(np.sum(second & ~first))
    disagreements = first_only + second_only
    if disagreements == 0:
        p_value = 1.0
    else:
        p_value = float(
            binomtest(first_only, n=disagreements, p=0.5, alternative="two-sided").pvalue
        )
    return {
        "modelOnlyCorrect": first_only,
        "baselineOnlyCorrect": second_only,
        "disagreements": disagreements,
        "pExactTwoSided": float(p_value),
    }


def model_results() -> dict:
    """Compute full-holdout McNemar and paired bootstrap ROC-AUC / ablation CIs."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    test_df = extract_point_in_time_dataset(con, "2015-09-01", "2015-09-01", None)
    con.close()

    bundle = load_bundle()
    model = bundle["model"]
    threshold_cal = float(bundle["threshold"])
    scale_pos_weight = float(bundle["scale_pos_weight"])

    X_full = test_df[FEATURE_NAMES]
    y_full = test_df["is_buyer"].to_numpy(dtype=int)

    raw_full = model.predict_proba(X_full)[:, 1]
    cal_full = calibrate(raw_full, scale_pos_weight)
    full_auc_exact = float(roc_auc_score(y_full, cal_full))

    heur_full = X_full["cart_rate_flag"].to_numpy(dtype=float)
    heur_auc_exact = float(roc_auc_score(y_full, heur_full))

    # Exact McNemar over the complete 1,250,856-row temporal holdout
    full_preds = cal_full >= threshold_cal
    heur_preds = heur_full >= 1.0
    y_bool = y_full.astype(bool)
    mcnemar_all = exact_mcnemar(full_preds == y_bool, heur_preds == y_bool)
    mcnemar_buyers = exact_mcnemar(
        full_preds[y_bool],
        heur_preds[y_bool],
    )

    # Stratified sample (all buyers + 49,773 non-buyers = 50,000 rows) for 200 paired bootstraps
    rng = np.random.default_rng(RANDOM_SEED)
    positives = np.flatnonzero(y_full == 1)
    negatives = np.flatnonzero(y_full == 0)
    keep_negatives = rng.choice(negatives, size=min(49_773, len(negatives)), replace=False)
    keep = np.sort(np.concatenate([positives, keep_negatives]))

    X_sample = X_full.iloc[keep].copy()
    y_sample = y_full[keep]
    cal_sample = cal_full[keep]
    heur_sample = heur_full[keep]

    sample_full_auc = float(roc_auc_score(y_sample, cal_sample))
    sample_heur_auc = float(roc_auc_score(y_sample, heur_sample))

    # Pre-draw paired bootstrap indices so every comparison shares identical resamples
    n = len(X_sample)
    boot_indices: list[np.ndarray] = []
    boot_rng = np.random.default_rng(RANDOM_SEED)
    while len(boot_indices) < MODEL_BOOTSTRAPS:
        idx = boot_rng.integers(0, n, size=n)
        if len(np.unique(y_sample[idx])) == 2:
            boot_indices.append(idx)

    full_boot = np.array([roc_auc_score(y_sample[idx], cal_sample[idx]) for idx in boot_indices])
    heur_boot = np.array([roc_auc_score(y_sample[idx], heur_sample[idx]) for idx in boot_indices])

    full_ci = bootstrap_ci(full_boot)
    heur_ci = bootstrap_ci(heur_boot)
    full_vs_heur = bootstrap_ci(full_boot - heur_boot)

    ablations = []
    for feature in FEATURE_NAMES:
        X_ablated = X_sample.copy()
        X_ablated[feature] = X_ablated[feature].median()
        ablated_cal = calibrate(model.predict_proba(X_ablated)[:, 1], scale_pos_weight)
        ablated_auc = float(roc_auc_score(y_sample, ablated_cal))
        ablated_boot = np.array(
            [roc_auc_score(y_sample[idx], ablated_cal[idx]) for idx in boot_indices]
        )
        diff_ci = bootstrap_ci(full_boot - ablated_boot)
        ablations.append({
            "feature": feature,
            "medianImputedValue": float(X_sample[feature].median()),
            "ablatedAuc": ablated_auc,
            "aucDecrease": sample_full_auc - ablated_auc,
            "differenceCiLow": diff_ci["ciLow"],
            "differenceCiHigh": diff_ci["ciHigh"],
            "pTwoSided": diff_ci["pTwoSided"],
        })

    ablations.sort(key=lambda row: row["aucDecrease"], reverse=True)

    return {
        "protocol": "Temporal point-in-time holdout (obs < 2015-09-01 -> purchase >= 2015-09-01)",
        "fullHoldoutRows": int(len(test_df)),
        "fullHoldoutBuyers": int(y_full.sum()),
        "bootstrapSampleRows": int(n),
        "bootstrapSampleBuyers": int(y_sample.sum()),
        "bootstraps": MODEL_BOOTSTRAPS,
        "seed": RANDOM_SEED,
        "fullHoldoutAuc": full_auc_exact,
        "heuristicHoldoutAuc": heur_auc_exact,
        "sampleFullAuc": sample_full_auc,
        "sampleHeuristicAuc": sample_heur_auc,
        "fullAucBootstrapCi": {"ciLow": full_ci["ciLow"], "ciHigh": full_ci["ciHigh"]},
        "heuristicAucBootstrapCi": {"ciLow": heur_ci["ciLow"], "ciHigh": heur_ci["ciHigh"]},
        "fullVsHeuristic": full_vs_heur,
        "pairedMcNemarAllRows": mcnemar_all,
        "pairedMcNemarBuyersOnly": mcnemar_buyers,
        "featureAblations": ablations,
    }


def recommender_temporal_results(recommender) -> dict:
    """Compute paired bootstrap CIs and exact McNemar for temporal recommender vs popularity."""
    np.random.seed(RANDOM_SEED)

    con = duckdb.connect(str(DB_PATH), read_only=True)
    events = con.execute(
        """
        SELECT visitorid, itemid
        FROM events
        WHERE date >= '2015-09-01' AND event = 'transaction'
        """
    ).df()
    catalog_size = int(con.execute("SELECT COUNT(DISTINCT itemid) FROM events").fetchone()[0])
    con.close()

    ground_truth = events.groupby("visitorid")["itemid"].apply(set).to_dict()
    top_popular = [int(x) for x in recommender.popularity.popular_items[:10]]
    item_pop_scores = recommender.popularity.item_scores

    hybrid_hits: list[int] = []
    hybrid_rr: list[float] = []
    popular_hits: list[int] = []
    popular_rr: list[float] = []
    hybrid_pop_means: list[float] = []
    popular_pop_means: list[float] = []
    recommended_catalog: set[int] = set()

    pop_mean_baseline = float(np.mean([item_pop_scores.get(item, 0.0) for item in top_popular]))

    for visitorid, relevant in ground_truth.items():
        result = recommender.recommend(int(visitorid), n=10)
        hybrid = [int(row["itemid"]) for row in result["recommendations"]]
        recommended_catalog.update(hybrid)

        hybrid_hits.append(int(any(item in relevant for item in hybrid)))
        h_rank = next((r for r, item in enumerate(hybrid, start=1) if item in relevant), None)
        hybrid_rr.append(1.0 / h_rank if h_rank else 0.0)
        hybrid_pop_means.append(
            float(np.mean([item_pop_scores.get(item, 0.0) for item in hybrid])) if hybrid else 0.0
        )

        popular_hits.append(int(any(item in relevant for item in top_popular)))
        p_rank = next((r for r, item in enumerate(top_popular, start=1) if item in relevant), None)
        popular_rr.append(1.0 / p_rank if p_rank else 0.0)
        popular_pop_means.append(pop_mean_baseline)

    h_hits = np.asarray(hybrid_hits, dtype=float)
    p_hits = np.asarray(popular_hits, dtype=float)
    h_rr = np.asarray(hybrid_rr, dtype=float)
    p_rr = np.asarray(popular_rr, dtype=float)

    rng = np.random.default_rng(RANDOM_SEED)
    n = len(h_hits)
    hit_diffs = np.empty(RECOMMENDER_BOOTSTRAPS)
    rr_diffs = np.empty(RECOMMENDER_BOOTSTRAPS)
    for i in range(RECOMMENDER_BOOTSTRAPS):
        idx = rng.integers(0, n, size=n)
        hit_diffs[i] = h_hits[idx].mean() - p_hits[idx].mean()
        rr_diffs[i] = h_rr[idx].mean() - p_rr[idx].mean()

    mcnemar = exact_mcnemar(h_hits.astype(bool), p_hits.astype(bool))

    return {
        "protocol": "Temporal transaction holdout (train < 2015-09-01, test transactions >= 2015-09-01)",
        "trainBoundary": "2015-09-01",
        "testTransactionRows": int(len(events)),
        "customersEvaluated": int(n),
        "bootstraps": RECOMMENDER_BOOTSTRAPS,
        "seed": RANDOM_SEED,
        "hybridHitRateAt10": float(h_hits.mean()),
        "popularityHitRateAt10": float(p_hits.mean()),
        "hybridMRRAt10": float(h_rr.mean()),
        "popularityMRRAt10": float(p_rr.mean()),
        "hybridCatalogCoverage": float(len(recommended_catalog) / catalog_size),
        "popularityCatalogCoverage": float(len(top_popular) / catalog_size),
        "hybridMeanRecommendationPopularity": float(np.mean(hybrid_pop_means)),
        "popularityMeanRecommendationPopularity": pop_mean_baseline,
        "hitDifferenceBootstrap": bootstrap_ci(hit_diffs),
        "mrrDifferenceBootstrap": bootstrap_ci(rr_diffs),
        "pairedMcNemarHits": mcnemar,
        "directComparisonWarning": "Separate protocol: do not compare directly with session-based next-session metrics.",
    }


def write_markdown(report: dict) -> None:
    model = report["model"]
    temporal = report["recommenderTemporal"]
    text = f"""# Bootstrap Confidence Intervals, Feature Ablation, and Paired Significance

## 1. Purchase Model — Temporal Holdout

- Protocol: {model["protocol"]}
- Complete holdout: `{model["fullHoldoutRows"]:,}` visitors (`{model["fullHoldoutBuyers"]:,}` buyers)
- Full-holdout XGBoost ROC-AUC: `{model["fullHoldoutAuc"]:.6f}` vs Heuristic (`cart_rate_flag == 1`) ROC-AUC: `{model["heuristicHoldoutAuc"]:.6f}`
- Exact McNemar (all `{model["fullHoldoutRows"]:,}` rows, calibrated cutoff): XGBoost-only correct `{model["pairedMcNemarAllRows"]["modelOnlyCorrect"]:,}`, Heuristic-only correct `{model["pairedMcNemarAllRows"]["baselineOnlyCorrect"]:,}`, two-sided exact `p = {model["pairedMcNemarAllRows"]["pExactTwoSided"]:.3e}`
- Exact McNemar (buyers only, `n={model["fullHoldoutBuyers"]}`): XGBoost-only hits `{model["pairedMcNemarBuyersOnly"]["modelOnlyCorrect"]}`, Heuristic-only hits `{model["pairedMcNemarBuyersOnly"]["baselineOnlyCorrect"]}`, two-sided exact `p = {model["pairedMcNemarBuyersOnly"]["pExactTwoSided"]:.3e}`
- Paired bootstrap (`B={model["bootstraps"]}`, stratified sample `n={model["bootstrapSampleRows"]:,}` with all `{model["bootstrapSampleBuyers"]}` buyers):
  - Sampled XGBoost ROC-AUC: `{model["sampleFullAuc"]:.6f}` (95% CI `[{model["fullAucBootstrapCi"]["ciLow"]:.6f}, {model["fullAucBootstrapCi"]["ciHigh"]:.6f}]`)
  - Sampled Heuristic ROC-AUC: `{model["sampleHeuristicAuc"]:.6f}` (95% CI `[{model["heuristicAucBootstrapCi"]["ciLow"]:.6f}, {model["heuristicAucBootstrapCi"]["ciHigh"]:.6f}]`)
  - Difference (XGBoost − Heuristic): `{model["fullVsHeuristic"]["estimate"]:.6f}` (95% CI `[{model["fullVsHeuristic"]["ciLow"]:.6f}, {model["fullVsHeuristic"]["ciHigh"]:.6f}]`, `p = {model["fullVsHeuristic"]["pTwoSided"]:.6f}`)

### Feature Ablation Table (Median Imputation on Stratified Temporal Sample)

| Feature | Median Imputed | Ablated ROC-AUC | AUC Decrease | 95% Paired Bootstrap CI | Two-Sided p |
|---|---:|---:|---:|---:|---:|
"""
    for row in model["featureAblations"]:
        text += (
            f"| `{row['feature']}` | {row['medianImputedValue']:.4f} | {row['ablatedAuc']:.6f} | "
            f"{row['aucDecrease']:+.6f} | [{row['differenceCiLow']:+.6f}, {row['differenceCiHigh']:+.6f}] | "
            f"{row['pTwoSided']:.4f} |\n"
        )

    text += f"""
## 2. Recommender — Temporal Transaction Holdout

- Protocol: {temporal["protocol"]}
- Customers evaluated: `{temporal["customersEvaluated"]:,}` (`{temporal["testTransactionRows"]:,}` September transaction rows)
- Hybrid HitRate@10: `{temporal["hybridHitRateAt10"]:.6f}` vs Popularity HitRate@10: `{temporal["popularityHitRateAt10"]:.6f}`
- HitRate@10 paired bootstrap difference (`B={temporal["bootstraps"]}`): `{temporal["hitDifferenceBootstrap"]["estimate"]:+.6f}` (95% CI `[{temporal["hitDifferenceBootstrap"]["ciLow"]:+.6f}, {temporal["hitDifferenceBootstrap"]["ciHigh"]:+.6f}]`, `p = {temporal["hitDifferenceBootstrap"]["pTwoSided"]:.4f}`)
- Hybrid MRR@10: `{temporal["hybridMRRAt10"]:.6f}` vs Popularity MRR@10: `{temporal["popularityMRRAt10"]:.6f}`
- MRR@10 paired bootstrap difference: `{temporal["mrrDifferenceBootstrap"]["estimate"]:+.6f}` (95% CI `[{temporal["mrrDifferenceBootstrap"]["ciLow"]:+.6f}, {temporal["mrrDifferenceBootstrap"]["ciHigh"]:+.6f}]`, `p = {temporal["mrrDifferenceBootstrap"]["pTwoSided"]:.4f}`)
- Exact McNemar on per-customer hits: Hybrid-only hits `{temporal["pairedMcNemarHits"]["modelOnlyCorrect"]}`, Popularity-only hits `{temporal["pairedMcNemarHits"]["baselineOnlyCorrect"]}`, two-sided exact `p = {temporal["pairedMcNemarHits"]["pExactTwoSided"]:.4f}`
- Catalog coverage: Hybrid `{temporal["hybridCatalogCoverage"]:.6f}` vs Popularity `{temporal["popularityCatalogCoverage"]:.6f}`
- Mean recommendation popularity (weighted pre-Sep interaction score): Hybrid `{temporal["hybridMeanRecommendationPopularity"]:.1f}` vs Popularity `{temporal["popularityMeanRecommendationPopularity"]:.1f}`

> **Protocol Boundary:** {temporal["directComparisonWarning"]}
"""
    OUT_MD.write_text(text, encoding="utf-8")


def main() -> None:
    recommender = get_recommender()
    report = {
        "model": model_results(),
        "recommenderTemporal": recommender_temporal_results(recommender),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_markdown(report)
    print(f"Wrote {OUT_JSON} and {OUT_MD}")


if __name__ == "__main__":
    main()
