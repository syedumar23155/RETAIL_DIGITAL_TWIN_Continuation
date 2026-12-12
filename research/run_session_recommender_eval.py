"""Session-based next-session recommender evaluation on September 2015 events.

IMPORTANT PROTOCOL SEPARATION:
This script evaluates next-session any-event (view/addtocart/transaction) hits
for multi-session visitors on or after 2015-09-01 using a 30-minute (1,800,000 ms)
inactivity boundary. Its metrics MUST NOT be compared directly with the
September transaction-only temporal holdout.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.core.recommender_cache import get_recommender  # noqa: E402
from research.run_research_statistics import bootstrap_ci, exact_mcnemar  # noqa: E402

DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
OUT_JSON = ROOT / "docs" / "cycle5" / "SESSION_RECOMMENDER_EVAL.json"
OUT_MD = ROOT / "docs" / "cycle5" / "SESSION_RECOMMENDER_EVAL.md"
SESSION_GAP_MS = 1_800_000
BOOTSTRAPS = 500
RANDOM_SEED = 2026


def evaluate_session_recommender() -> dict:
    """Evaluate HybridRecommender vs Popularity on next-session September interactions."""
    np.random.seed(RANDOM_SEED)
    recommender = get_recommender()

    con = duckdb.connect(str(DB_PATH), read_only=True)
    events = con.execute(
        """
        SELECT visitorid, timestamp, itemid
        FROM events
        WHERE date >= '2015-09-01'
        ORDER BY visitorid, timestamp
        """
    ).df()
    catalog_size = int(con.execute("SELECT COUNT(DISTINCT itemid) FROM events").fetchone()[0])
    con.close()

    events["gap_ms"] = events.groupby("visitorid")["timestamp"].diff().fillna(0)
    events["new_session"] = (events["gap_ms"] > SESSION_GAP_MS).astype(int)
    events["session_id"] = events.groupby("visitorid")["new_session"].cumsum()

    # Aggregate items per (visitor, session_id) in chronological order
    session_items = (
        events.groupby(["visitorid", "session_id"], sort=False)["itemid"]
        .apply(lambda s: set(int(x) for x in s))
        .reset_index()
    )

    # Filter to visitors with >= 2 sessions so there is at least one prior -> next pair
    session_counts = session_items["visitorid"].value_counts()
    multi_visitors = set(int(v) for v in session_counts[session_counts >= 2].index)
    multi_df = session_items[session_items["visitorid"].isin(multi_visitors)]

    top_popular = [int(x) for x in recommender.popularity.popular_items[:10]]
    top_100_popular = set(int(x) for x in recommender.popularity.popular_items[:100])
    item_pop_scores = recommender.popularity.item_scores

    pop_item_scores_baseline = [float(item_pop_scores.get(item, 0.0)) for item in top_popular]
    pop_mean_arp = float(np.mean(pop_item_scores_baseline))
    pop_median_arp = float(np.median(pop_item_scores_baseline))
    pop_tail_share = float(np.mean([item not in top_100_popular for item in top_popular]))

    # Cache per-visitor recommendation list (pre-Sep fitted recommender depends only on visitorid)
    visitor_recs_cache: dict[int, list[int]] = {}
    recommended_catalog: set[int] = set()

    hybrid_hits: list[int] = []
    hybrid_rr: list[float] = []
    popular_hits: list[int] = []
    popular_rr: list[float] = []
    hybrid_slot_pops: list[float] = []
    hybrid_tail_flags: list[int] = []

    current_visitor = None
    seen_prior = False
    for row in multi_df.itertuples(index=False):
        visitor = int(row.visitorid)
        relevant: set[int] = row.itemid
        if visitor != current_visitor:
            current_visitor = visitor
            seen_prior = True
            continue
        if not seen_prior or not relevant:
            continue

        if visitor not in visitor_recs_cache:
            result = recommender.recommend(visitor, n=10)
            recs = [int(item["itemid"]) for item in result["recommendations"]]
            visitor_recs_cache[visitor] = recs
            recommended_catalog.update(recs)
        else:
            recs = visitor_recs_cache[visitor]

        h_hit = int(any(item in relevant for item in recs))
        h_rank = next((r for r, item in enumerate(recs, start=1) if item in relevant), None)
        hybrid_hits.append(h_hit)
        hybrid_rr.append(1.0 / h_rank if h_rank else 0.0)
        for item in recs:
            hybrid_slot_pops.append(float(item_pop_scores.get(item, 0.0)))
            hybrid_tail_flags.append(int(item not in top_100_popular))

        p_hit = int(any(item in relevant for item in top_popular))
        p_rank = next((r for r, item in enumerate(top_popular, start=1) if item in relevant), None)
        popular_hits.append(p_hit)
        popular_rr.append(1.0 / p_rank if p_rank else 0.0)

    h_hits = np.asarray(hybrid_hits, dtype=float)
    p_hits = np.asarray(popular_hits, dtype=float)
    h_rr = np.asarray(hybrid_rr, dtype=float)
    p_rr = np.asarray(popular_rr, dtype=float)

    n = len(h_hits)
    rng = np.random.default_rng(RANDOM_SEED)
    hit_diffs = np.empty(BOOTSTRAPS)
    rr_diffs = np.empty(BOOTSTRAPS)
    for i in range(BOOTSTRAPS):
        idx = rng.integers(0, n, size=n)
        hit_diffs[i] = h_hits[idx].mean() - p_hits[idx].mean()
        rr_diffs[i] = h_rr[idx].mean() - p_rr[idx].mean()

    hybrid_mean_arp = float(np.mean(hybrid_slot_pops)) if hybrid_slot_pops else 0.0
    hybrid_median_arp = float(np.median(hybrid_slot_pops)) if hybrid_slot_pops else 0.0
    hybrid_tail_share = float(np.mean(hybrid_tail_flags)) if hybrid_tail_flags else 0.0
    bias_reduction_pct = (
        float((pop_mean_arp - hybrid_mean_arp) / pop_mean_arp * 100.0)
        if pop_mean_arp > 0
        else 0.0
    )

    return {
        "protocol": "Session-based next-session holdout (30-minute inactivity gap, events >= 2015-09-01)",
        "directComparisonWarning": (
            "SEPARATE PROTOCOL: Evaluates next-session any-event (view/addtocart/transaction) "
            "interactions across multi-session September visitors; MUST NOT be compared directly "
            "with the September transaction-only temporal holdout."
        ),
        "sessionGapSeconds": 1800,
        "septemberEvents": int(len(events)),
        "multiSessionVisitors": len(visitor_recs_cache),
        "sessionPairsEvaluated": int(n),
        "catalogItemsTotal": catalog_size,
        "bootstraps": BOOTSTRAPS,
        "seed": RANDOM_SEED,
        "hybridHitRateAt10": float(h_hits.mean()) if n else 0.0,
        "popularityHitRateAt10": float(p_hits.mean()) if n else 0.0,
        "hybridMRRAt10": float(h_rr.mean()) if n else 0.0,
        "popularityMRRAt10": float(p_rr.mean()) if n else 0.0,
        "hybridCatalogCoverage": float(len(recommended_catalog) / catalog_size),
        "popularityCatalogCoverage": float(len(top_popular) / catalog_size),
        "uniqueItemsRecommended": len(recommended_catalog),
        "popularityMetrics": {
            "hybridMeanItemPopularity": hybrid_mean_arp,
            "popularityMeanItemPopularity": pop_mean_arp,
            "hybridMedianItemPopularity": hybrid_median_arp,
            "popularityMedianItemPopularity": pop_median_arp,
            "popularityBiasReductionPct": bias_reduction_pct,
            "hybridNonTop100Share": hybrid_tail_share,
            "popularityNonTop100Share": pop_tail_share,
        },
        "hitDifferenceBootstrap": bootstrap_ci(hit_diffs),
        "mrrDifferenceBootstrap": bootstrap_ci(rr_diffs),
        "pairedMcNemarHits": exact_mcnemar(h_hits.astype(bool), p_hits.astype(bool)),
    }


def write_markdown(report: dict) -> None:
    pop = report["popularityMetrics"]
    text = f"""# Session-Based Recommender Evaluation (Separate Protocol)

> **Protocol Separation Warning:** {report["directComparisonWarning"]}

## Scope

- Protocol: {report["protocol"]}
- Session inactivity boundary: `{report["sessionGapSeconds"]} s` (`30 minutes`, `1,800,000 ms`)
- September 2015 events analyzed: `{report["septemberEvents"]:,}`
- Multi-session visitors evaluated: `{report["multiSessionVisitors"]:,}`
- Next-session pairs evaluated: `{report["sessionPairsEvaluated"]:,}`
- Total distinct catalog items: `{report["catalogItemsTotal"]:,}`

## Accuracy, Coverage & Popularity Metrics (@10)

| Metric | Hybrid Recommender | Popularity Baseline | Paired Difference / Ratio |
|---|---:|---:|---|
| HitRate@10 | `{report["hybridHitRateAt10"]:.6f}` | `{report["popularityHitRateAt10"]:.6f}` | `{report["hitDifferenceBootstrap"]["estimate"]:+.6f}` (95% CI `[{report["hitDifferenceBootstrap"]["ciLow"]:+.6f}, {report["hitDifferenceBootstrap"]["ciHigh"]:+.6f}]`, `p={report["hitDifferenceBootstrap"]["pTwoSided"]:.4f}`) |
| MRR@10 | `{report["hybridMRRAt10"]:.6f}` | `{report["popularityMRRAt10"]:.6f}` | `{report["mrrDifferenceBootstrap"]["estimate"]:+.6f}` (95% CI `[{report["mrrDifferenceBootstrap"]["ciLow"]:+.6f}, {report["mrrDifferenceBootstrap"]["ciHigh"]:+.6f}]`, `p={report["mrrDifferenceBootstrap"]["pTwoSided"]:.4f}`) |
| Catalog Coverage | `{report["hybridCatalogCoverage"]:.6f}` (`{report["uniqueItemsRecommended"]:,}` items) | `{report["popularityCatalogCoverage"]:.6f}` (`10` items) | `{report["hybridCatalogCoverage"] / report["popularityCatalogCoverage"]:.1f}x` catalog breadth |
| Mean Item Popularity (ARP) | `{pop["hybridMeanItemPopularity"]:.1f}` | `{pop["popularityMeanItemPopularity"]:.1f}` | `{pop["popularityBiasReductionPct"]:.1f}%` lower popularity concentration |
| Median Item Popularity | `{pop["hybridMedianItemPopularity"]:.1f}` | `{pop["popularityMedianItemPopularity"]:.1f}` | — |
| Non-Top-100 Share | `{pop["hybridNonTop100Share"]:.4f}` | `{pop["popularityNonTop100Share"]:.4f}` | Tail diversification above baseline |

## Paired Significance (Exact McNemar on Session Pairs)

- Hybrid-only session hits: `{report["pairedMcNemarHits"]["modelOnlyCorrect"]:,}`
- Popularity-only session hits: `{report["pairedMcNemarHits"]["baselineOnlyCorrect"]:,}`
- Total discordant pairs: `{report["pairedMcNemarHits"]["disagreements"]:,}`
- Exact two-sided McNemar `p`: `{report["pairedMcNemarHits"]["pExactTwoSided"]:.4e}`
"""
    OUT_MD.write_text(text, encoding="utf-8")


def main() -> None:
    report = evaluate_session_recommender()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_markdown(report)
    print(f"Wrote {OUT_JSON} and {OUT_MD}")


if __name__ == "__main__":
    main()
