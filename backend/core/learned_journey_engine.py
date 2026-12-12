"""Data-trained first-order journey Markov engine for RetailRocket."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import duckdb
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
EXPERIMENT_LOG = ROOT / "backend" / "artifacts" / "journey_experiments.jsonl"
STATES = ("Browse", "Cart", "Purchase", "Exit")
EVENT_TO_STATE = {"view": "Browse", "addtocart": "Cart", "transaction": "Purchase"}


@dataclass(frozen=True)
class JourneyConfig:
    visitor_id: int
    num_runs: int = 100
    max_steps: int = 15
    seed: int | None = None
    session_gap_seconds: int = 1800
    train_cutoff: str = "2015-09-01"
    intervention: str = "NONE"

    def validate(self) -> None:
        if self.visitor_id <= 0:
            raise ValueError("visitor_id must be a positive integer")
        if not 1 <= self.num_runs <= 500:
            raise ValueError("num_runs must be between 1 and 500")
        if not 1 <= self.max_steps <= 50:
            raise ValueError("max_steps must be between 1 and 50")
        if self.session_gap_seconds not in (900, 1800, 3600):
            raise ValueError("session_gap_seconds must be 900, 1800, or 3600")
        if self.intervention not in ASSUMED_INTERVENTIONS:
            raise ValueError("unknown intervention")


ASSUMED_INTERVENTIONS = {
    "NONE": {
        "name": "No intervention",
        "description": "Observed/learned baseline only.",
        "provenance": "DERIVED",
        "parameters": {},
    },
    "RE_ENGAGEMENT": {
        "name": "Cart re-engagement",
        "description": "Assumed bounded reduction in Cart-to-Exit transitions.",
        "provenance": "ASSUMED",
        "parameters": {"Cart": {"Exit": 0.65}},
    },
    "DISCOVERY": {
        "name": "Discovery improvement",
        "description": "Assumed bounded increase in Browse-to-Cart transitions.",
        "provenance": "ASSUMED",
        "parameters": {"Browse": {"Cart": 1.25, "Exit": 0.90}},
    },
    "RECOMMENDATION": {
        "name": "Recommendation policy",
        "description": "Assumed bounded effect based on recommendation availability, not causal lift.",
        "provenance": "ASSUMED",
        "parameters": {"Browse": {"Cart": 1.15}},
    },
}


def load_training_events(
    cutoff: str = "2015-09-01",
    db_path: Path = DB_PATH,
) -> pd.DataFrame:
    con = duckdb.connect(str(db_path), read_only=True)
    df = con.execute(
        """
        SELECT e.timestamp, e.datetime, e.date, e.visitorid, e.event, e.itemid,
               d.customer_segment
        FROM events e
        LEFT JOIN digital_twins d USING (visitorid)
        WHERE e.date < ?
        ORDER BY e.visitorid, e.timestamp
        """,
        [cutoff],
    ).df()
    con.close()
    if df.empty:
        raise ValueError("No training events exist before the cutoff")
    df["customer_segment"] = df["customer_segment"].fillna("POPULATION")
    return df


def sessionize_events(
    events: pd.DataFrame,
    gap_seconds: int = 1800,
) -> pd.DataFrame:
    """Sessionize raw RetailRocket events whose ``timestamp`` is epoch milliseconds."""
    if "timestamp" not in events:
        raise ValueError("events require a timestamp column")
    if gap_seconds <= 0:
        raise ValueError("gap_seconds must be positive")

    data = events.sort_values(["visitorid", "timestamp"]).copy()
    data["gap_seconds"] = (
        data.groupby("visitorid")["timestamp"].diff().fillna(0) / 1000
    )
    data["new_session"] = (data["gap_seconds"] > gap_seconds).astype(int)
    data["session_id"] = data.groupby("visitorid")["new_session"].cumsum()
    data["journey_state"] = data["event"].map(EVENT_TO_STATE)
    return data


def derive_session_paths(
    sessions: pd.DataFrame,
) -> list[list[str]]:
    paths: list[list[str]] = []
    grouped = sessions.groupby(["visitorid", "session_id"], sort=False)
    for _, session in grouped:
        states = [str(state) for state in session["journey_state"].dropna()]
        if not states:
            continue
        if "Purchase" not in states:
            states.append("Exit")
        else:
            purchase_index = states.index("Purchase")
            states = states[: purchase_index + 1]
        paths.append(states)
    return paths


def _normalize(row: dict[str, int], alpha: float) -> dict[str, float]:
    denominator = sum(row.values()) + alpha * len(STATES)
    if denominator <= 0:
        return {state: 1.0 / len(STATES) for state in STATES}
    return {state: (row.get(state, 0) + alpha) / denominator for state in STATES}


def fit_markov_matrices(
    sessions: pd.DataFrame,
    alpha: float = 1.0,
    min_support: int = 10,
) -> tuple[dict[str, dict[str, dict[str, float]]], dict[str, dict[str, int]]]:
    if min_support < 1:
        raise ValueError("min_support must be positive")

    working = sessions.copy()
    working["journey_state"] = working["event"].map(EVENT_TO_STATE)

    matrices: dict[str, dict[str, dict[str, float]]] = {}
    support: dict[str, dict[str, int]] = {}

    for scope in ["POPULATION"] + sorted(
        str(value) for value in working["customer_segment"].dropna().unique()
    ):
        scoped = working if scope == "POPULATION" else working[working["customer_segment"] == scope]
        counts = {state: {next_state: 0 for next_state in STATES} for state in STATES}
        row_support = {state: 0 for state in STATES}
        grouped = scoped.groupby(["visitorid", "session_id"], sort=False)
        for _, session in grouped:
            states = [str(state) for state in session["journey_state"].dropna()]
            if not states:
                continue
            if "Purchase" not in states:
                states.append("Exit")
            else:
                purchase_index = states.index("Purchase")
                states = states[: purchase_index + 1]
            for from_state, to_state in zip(states, states[1:]):
                if from_state in counts and to_state in counts[from_state]:
                    counts[from_state][to_state] += 1

        matrix = {}
        for state in STATES:
            row_support[state] = sum(counts[state].values())
            if row_support[state] < min_support:
                matrix[state] = _normalize(counts[state], alpha)
            else:
                matrix[state] = _normalize(counts[state], alpha)
        matrices[scope] = matrix
        support[scope] = row_support

    population = matrices["POPULATION"]
    for scope, matrix in matrices.items():
        if scope == "POPULATION":
            continue
        for state in STATES:
            if support[scope][state] == 0:
                matrix[state] = dict(population[state])
    return matrices, support


def apply_assumed_intervention(
    matrix: dict[str, dict[str, float]],
    intervention: str,
) -> dict[str, dict[str, float]]:
    policy = ASSUMED_INTERVENTIONS.get(intervention, ASSUMED_INTERVENTIONS["NONE"])
    result = {state: dict(row) for state, row in matrix.items()}
    for from_state, modifications in policy["parameters"].items():
        if from_state not in result:
            continue
        for to_state, factor in modifications.items():
            if to_state in result[from_state]:
                result[from_state][to_state] = min(
                    1.0,
                    max(0.0, result[from_state][to_state] * float(factor)),
                )
        total = sum(result[from_state].values())
        if total > 0:
            for state in result[from_state]:
                result[from_state][state] = result[from_state][state] / total
    return result


def get_segment_and_matrix(
    visitor_id: int,
    matrices: dict[str, dict[str, dict[str, float]]],
    support: dict[str, dict[str, int]],
) -> tuple[str, dict[str, dict[str, float]], str]:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    row = con.execute(
        "SELECT customer_segment FROM digital_twins WHERE visitorid = ?",
        [visitor_id],
    ).fetchone()
    con.close()
    if row is None:
        segment = "POPULATION"
        source = "population-prior"
    else:
        segment = str(row[0])
        source = "segment-prior" if segment in matrices else "population-prior"
    if segment not in matrices:
        segment = "POPULATION"
    return segment, matrices[segment], source


def wilson_interval(successes: int, runs: int, z: float = 1.96) -> tuple[float, float]:
    if runs <= 0:
        return 0.0, 0.0
    p = successes / runs
    denominator = 1.0 + z * z / runs
    center = (p + z * z / (2.0 * runs)) / denominator
    half = z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * runs)) / runs) / denominator
    return max(0.0, float(center - half)), min(1.0, float(center + half))


@lru_cache(maxsize=6)
def load_fitted_matrices(
    cutoff: str,
    session_gap_seconds: int,
    db_path: str = str(DB_PATH),
) -> tuple[
    dict[str, dict[str, dict[str, float]]],
    dict[str, dict[str, int]],
]:
    con = duckdb.connect(str(db_path), read_only=True)
    con.execute("SET threads TO 4")
    rows = con.execute(
        """
        WITH base AS (
            SELECT e.visitorid, e.timestamp, e.event,
                   COALESCE(d.customer_segment, 'POPULATION') AS segment
            FROM events e
            LEFT JOIN digital_twins d USING (visitorid)
            WHERE e.date < ?
        ),
        gaps AS (
            SELECT *,
                   LAG(timestamp) OVER (
                       PARTITION BY visitorid ORDER BY timestamp
                   ) AS previous_timestamp
            FROM base
        ),
        sessioned AS (
            SELECT *,
                   SUM(
                       CASE
                           WHEN previous_timestamp IS NULL
                             OR timestamp - previous_timestamp > ?
                           THEN 1 ELSE 0
                       END
                   ) OVER (
                       PARTITION BY visitorid
                       ORDER BY timestamp
                       ROWS UNBOUNDED PRECEDING
                   ) AS session_id
            FROM gaps
        ),
        states AS (
            SELECT *,
                   CASE event
                       WHEN 'view' THEN 'Browse'
                       WHEN 'addtocart' THEN 'Cart'
                       WHEN 'transaction' THEN 'Purchase'
                   END AS state
            FROM sessioned
        ),
        bounds AS (
            SELECT *,
                   MIN(CASE WHEN state = 'Purchase' THEN timestamp END) OVER (
                       PARTITION BY visitorid, session_id
                   ) AS purchase_timestamp
            FROM states
        ),
        purged AS (
            SELECT *
            FROM bounds
            WHERE purchase_timestamp IS NULL OR timestamp <= purchase_timestamp
        ),
        ordered AS (
            SELECT *,
                   LAG(state) OVER (
                       PARTITION BY visitorid, session_id
                       ORDER BY timestamp
                   ) AS previous_state,
                   ROW_NUMBER() OVER (
                       PARTITION BY visitorid, session_id
                       ORDER BY timestamp DESC
                   ) AS reverse_order
            FROM purged
        ),
        transitions AS (
            SELECT segment, previous_state AS from_state, state AS to_state
            FROM ordered
            WHERE previous_state IS NOT NULL
              AND previous_state IN ('Browse', 'Cart', 'Purchase')
              AND state IN ('Browse', 'Cart', 'Purchase', 'Exit')
        ),
        exits AS (
            SELECT segment,
                   state AS from_state,
                   'Exit' AS to_state
            FROM ordered
            WHERE reverse_order = 1
              AND purchase_timestamp IS NULL
              AND state IN ('Browse', 'Cart')
        ),
        all_transitions AS (
            SELECT * FROM transitions
            UNION ALL
            SELECT * FROM exits
        ),
        segment_counts AS (
            SELECT segment, from_state, to_state, COUNT(*) AS support
            FROM all_transitions
            GROUP BY segment, from_state, to_state
        ),
        population_counts AS (
            SELECT 'POPULATION' AS segment,
                   from_state, to_state, COUNT(*) AS support
            FROM all_transitions
            GROUP BY from_state, to_state
        ),
        counts AS (
            SELECT * FROM segment_counts
            UNION ALL
            SELECT * FROM population_counts
        )
        SELECT segment, from_state, to_state, support
        FROM counts
        """,
        [cutoff, session_gap_seconds * 1000],
    ).fetchall()
    con.close()

    counts: dict[str, dict[str, dict[str, int]]] = {}
    support: dict[str, dict[str, int]] = {}
    for segment, from_state, to_state, count in rows:
        counts.setdefault(str(segment), {}).setdefault(str(from_state), {})[str(to_state)] = int(count)
        support.setdefault(str(segment), {})[str(from_state)] = (
            support.setdefault(str(segment), {}).get(str(from_state), 0) + int(count)
        )

    matrices: dict[str, dict[str, dict[str, float]]] = {}
    scopes = set(counts.keys())
    scopes.add("POPULATION")
    population_row_counts = counts.get("POPULATION", {})
    for scope in scopes:
        source_counts = counts.get(scope, population_row_counts)
        matrix: dict[str, dict[str, float]] = {}
        for state in STATES:
            row_counts = source_counts.get(state, {})
            if sum(row_counts.values()) == 0:
                row_counts = population_row_counts.get(state, {})
            matrix[state] = _normalize(row_counts, 1.0)
        matrices[scope] = matrix
    return matrices, support


def run_monte_carlo(
    config: JourneyConfig,
) -> dict:
    config.validate()
    matrices, support = load_fitted_matrices(
        config.train_cutoff,
        config.session_gap_seconds,
    )
    segment, base_matrix, backoff = get_segment_and_matrix(
        config.visitor_id,
        matrices,
        support,
    )
    active_matrix = apply_assumed_intervention(base_matrix, config.intervention)

    seed = config.seed if config.seed is not None else int(time.time() * 1000) % 2_147_483_647
    rng = np.random.default_rng(seed)
    converted = 0
    abandoned = 0
    horizon = 0
    step_lengths: list[int] = []
    path_counts: dict[str, int] = {}
    stage_counts = {state: 0 for state in STATES}
    sample_paths: list[list[str]] = []

    for run in range(config.num_runs):
        state = "Browse"
        path = [state]
        terminal = "HORIZON"
        for step in range(config.max_steps):
            row = active_matrix[state]
            states = list(row.keys())
            probabilities = np.array([row[state_name] for state_name in states], dtype=float)
            probabilities = probabilities / probabilities.sum()
            next_state = str(rng.choice(states, p=probabilities))
            path.append(next_state)
            if next_state == "Exit":
                terminal = "ABANDONED"
                abandoned += 1
                break
            if next_state == "Purchase":
                terminal = "CONVERTED"
                converted += 1
                break
            state = next_state
        if terminal == "HORIZON":
            horizon += 1
        step_lengths.append(len(path) - 1)
        for stage in path:
            stage_counts[stage] += 1
        path_key = " -> ".join(path)
        path_counts[path_key] = path_counts.get(path_key, 0) + 1
        if run < 5:
            sample_paths.append(path)

    ci_low, ci_high = wilson_interval(converted, config.num_runs)
    stage_total = sum(stage_counts.values())
    stage_distribution = {
        state: round(count / stage_total, 6) if stage_total else 0.0
        for state, count in stage_counts.items()
    }
    ordered_paths = sorted(path_counts.items(), key=lambda item: item[1], reverse=True)

    policy = ASSUMED_INTERVENTIONS[config.intervention]
    result = {
        "visitorId": f"C-{config.visitor_id}",
        "rawId": config.visitor_id,
        "customerSegment": segment,
        "seed": seed,
        "numRuns": config.num_runs,
        "maxSteps": config.max_steps,
        "sessionGapSeconds": config.session_gap_seconds,
        "trainCutoff": config.train_cutoff,
        "backoff": backoff,
        "outcomes": {
            "converted": converted,
            "abandoned": abandoned,
            "horizonReached": horizon,
        },
        "metrics": {
            "conversionProbability": converted / config.num_runs,
            "abandonmentProbability": abandoned / config.num_runs,
            "horizonProbability": horizon / config.num_runs,
            "conversionCiLow": ci_low,
            "conversionCiHigh": ci_high,
            "confidenceLevel": 0.95,
            "avgStepsToTerminal": round(float(np.mean(step_lengths)), 3),
            "medianStepsToTerminal": float(np.median(step_lengths)),
        },
        "stageDistribution": stage_distribution,
        "pathFrequency": [
            {"path": path, "count": count, "frequency": count / config.num_runs}
            for path, count in ordered_paths[:20]
        ],
        "samplePaths": sample_paths,
        "transitionMatrix": active_matrix,
        "intervention": {
            "key": config.intervention,
            "name": policy["name"],
            "description": policy["description"],
            "provenance": policy["provenance"],
            "parameters": policy["parameters"],
        },
        "provenance": {
            "method": "Derived",
            "simulation": "Simulated",
            "intervention": policy["provenance"],
        },
    }
    save_experiment_record(config, result)
    return result


def save_experiment_record(config: JourneyConfig, result: dict) -> None:
    EXPERIMENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "config": {
            "visitorId": config.visitor_id,
            "numRuns": config.num_runs,
            "maxSteps": config.max_steps,
            "seed": result["seed"],
            "sessionGapSeconds": config.session_gap_seconds,
            "trainCutoff": config.train_cutoff,
            "intervention": config.intervention,
        },
        "data": {
            "database": str(DB_PATH.relative_to(ROOT)).replace("\\", "/"),
        },
        "results": result,
        "createdAtEpochMs": int(time.time() * 1000),
    }
    with EXPERIMENT_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")
