"""Recompute the Cycle 5 journey methodology evidence from DuckDB.

Run from the repository root with ``python docs/cycle5/revalidate.py``.
The RetailRocket ``timestamp`` column is epoch milliseconds; the engine API
accepts session-gap controls in seconds and converts them before comparison.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import duckdb

from backend.core.learned_journey_engine import JourneyConfig, load_fitted_matrices, run_monte_carlo


DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
OUT_JSON = Path(__file__).with_name("03-validation.json")
OUT_MD = Path(__file__).with_name("03-validation.md")
CUTOFF = "2015-09-01"


def main() -> None:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    split = con.execute(
        """
        SELECT
            COUNT(*) FILTER (WHERE date >= ?) AS test_events,
            COUNT(DISTINCT visitorid) FILTER (
                WHERE date >= ? AND event = 'transaction'
            ) AS test_purchasers,
            MIN(timestamp), MAX(timestamp), MIN(datetime), MAX(datetime)
        FROM events
        """,
        [CUTOFF, CUTOFF],
    ).fetchone()
    brier, population, buyers = con.execute(
        """
        SELECT AVG(POWER(buy_probability - CAST(is_buyer AS DOUBLE), 2)),
               COUNT(*), SUM(CAST(is_buyer AS INTEGER))
        FROM digital_twins
        """
    ).fetchone()
    con.close()

    sensitivity = {}
    matrices_by_gap = {}
    for gap in (900, 1800, 3600):
        matrices, support = load_fitted_matrices(CUTOFF, gap)
        matrices_by_gap[gap] = (matrices, support)
        sensitivity[str(gap)] = {
            "Browse": {
                "Browse": matrices["POPULATION"]["Browse"]["Browse"],
                "Cart": matrices["POPULATION"]["Browse"]["Cart"],
                "Purchase": matrices["POPULATION"]["Browse"]["Purchase"],
                "Exit": matrices["POPULATION"]["Browse"]["Exit"],
            },
            "trainingTransitions": sum(support["POPULATION"].values()),
        }

    default_matrices, _ = matrices_by_gap[1800]
    population_exit = default_matrices["POPULATION"]["Browse"]["Exit"]
    engaged_exit = default_matrices.get("Engaged Browser", default_matrices["POPULATION"])[
        "Browse"
    ]["Exit"]

    started = time.perf_counter()
    benchmark = run_monte_carlo(
        JourneyConfig(
            visitor_id=1150086,
            num_runs=100,
            max_steps=15,
            seed=2026,
            session_gap_seconds=1800,
            train_cutoff=CUTOFF,
        )
    )
    benchmark_seconds = time.perf_counter() - started

    output = {
        "chronologicalSplit": {
            "trainCutoffExclusive": CUTOFF,
            "testEvents": int(split[0]),
            "testPurchasers": int(split[1]),
            "timestampUnit": "Unix milliseconds",
            "minTimestamp": int(split[2]),
            "maxTimestamp": int(split[3]),
            "minDatetime": str(split[4]),
            "maxDatetime": str(split[5]),
        },
        "sessionSensitivity": sensitivity,
        "baselineVsConditioned": {
            "globalBrowseExit": population_exit,
            "engagedBrowserBrowseExit": engaged_exit,
        },
        "purchaseCalibration": {
            "brierScore": float(brier),
            "population": int(population),
            "buyers": int(buyers),
            "interpretation": "Full-population diagnostic; not a held-out calibration estimate.",
        },
        "benchmark": {
            "numRuns": benchmark["numRuns"],
            "maxSteps": benchmark["maxSteps"],
            "seed": benchmark["seed"],
            "elapsedSeconds": round(benchmark_seconds, 6),
            "runsPerSecond": round(benchmark["numRuns"] / benchmark_seconds, 2),
            "outcomes": benchmark["outcomes"],
        },
        "limitations": [
            "Timestamp gaps are computed in milliseconds; session thresholds are converted from seconds.",
            "Sessions and Exit/abandonment are inferred from event sequences.",
            "The conversion interval is a Wilson interval over simulated runs, not a causal-effect interval.",
            "Intervention parameters remain assumed and do not estimate causal effects.",
            "Full held-out path-distance, occupancy, and dwell-time validation remains open.",
            "The Brier score is an overall diagnostic, not a time-separated calibration evaluation.",
            "RetailRocket contains no checkout state or item prices.",
        ],
    }
    OUT_JSON.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(output), encoding="utf-8")


def render_markdown(data: dict) -> str:
    split = data["chronologicalSplit"]
    rows = []
    for gap, values in data["sessionSensitivity"].items():
        browse = values["Browse"]
        rows.append(
            f"| {int(gap) // 60} minutes | {browse['Exit']:.6f} | "
            f"{browse['Cart']:.6f} | {values['trainingTransitions']:,} |"
        )
    benchmark = data["benchmark"]
    limitations = "\n".join(f"- {item}" for item in data["limitations"])
    return f"""# M2 — Journey Engine Validation (recomputed)

Generated by `python docs/cycle5/revalidate.py` from `{DB_PATH.relative_to(ROOT).as_posix()}`.

## Chronological split and timestamp units

Training includes only rows where `date < {split['trainCutoffExclusive']}`. The holdout contains {split['testEvents']:,} events and {split['testPurchasers']:,} distinct visitors with transaction events. Raw event timestamps are Unix milliseconds; configured session gaps are seconds and are multiplied by 1,000 before comparison.

## Session sensitivity

| Gap | Population Browse→Exit | Population Browse→Cart | Training transitions |
|---:|---:|---:|---:|
{chr(10).join(rows)}

## Population and segment comparison

- Population Browse→Exit: {data['baselineVsConditioned']['globalBrowseExit']:.6f}
- Engaged Browser Browse→Exit: {data['baselineVsConditioned']['engagedBrowserBrowseExit']:.6f}

These are fitted transition probabilities after Laplace smoothing, not empirical conversion rates.

## Calibration diagnostic

- Brier score: {data['purchaseCalibration']['brierScore']:.6f}
- Population: {data['purchaseCalibration']['population']:,}
- Buyers: {data['purchaseCalibration']['buyers']:,}
- Interpretation: {data['purchaseCalibration']['interpretation']}

## Seeded runtime benchmark

- {benchmark['numRuns']} paths, up to {benchmark['maxSteps']} transitions, seed {benchmark['seed']}
- Elapsed: {benchmark['elapsedSeconds']:.6f} seconds ({benchmark['runsPerSecond']:.2f} paths/second)
- Outcomes: {json.dumps(benchmark['outcomes'], sort_keys=True)}

## Limitations

{limitations}
"""


if __name__ == "__main__":
    main()
