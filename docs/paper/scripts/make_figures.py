"""Generate all vector PDF figures and LaTeX tables for docs/paper/ from repo artifacts.

Run from repository root:
    python docs/paper/scripts/make_figures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.models.bundle import load_bundle  # noqa: E402
from backend.models.calibration import calibrate  # noqa: E402
from backend.models.train_temporal import FEATURE_NAMES, extract_point_in_time_dataset  # noqa: E402

PAPER_DIR = ROOT / "docs" / "paper"
FIG_DIR = PAPER_DIR / "figures"
TAB_DIR = PAPER_DIR / "tables"
DATA_DIR = PAPER_DIR / "data"

DB_PATH = ROOT / "datasets" / "processed" / "retail_analytics.duckdb"
EVAL_JSON = ROOT / "backend" / "artifacts" / "evaluation_metrics.json"
VAL_JSON = ROOT / "docs" / "cycle5" / "03-validation.json"
CONF_JSON = ROOT / "docs" / "cycle5" / "CONFORMAL_PREDICTION.json"
BOOT_JSON = ROOT / "docs" / "cycle5" / "BOOTSTRAP_AND_RECOMMENDER_RESULTS.json"
SESS_JSON = ROOT / "docs" / "cycle5" / "SESSION_RECOMMENDER_EVAL.json"

STATES = ("Browse", "Cart", "Purchase", "Exit")
EVENT_TO_STATE = {"view": "Browse", "addtocart": "Cart", "transaction": "Purchase"}

ASSUMED_INTERVENTIONS = {
    "NONE": {"provenance": "DERIVED", "parameters": {}},
    "RE_ENGAGEMENT": {"provenance": "ASSUMED", "parameters": {"Cart": {"Exit": 0.65}}},
    "DISCOVERY": {"provenance": "ASSUMED", "parameters": {"Browse": {"Cart": 1.25, "Exit": 0.90}}},
    "RECOMMENDATION": {"provenance": "ASSUMED", "parameters": {"Browse": {"Cart": 1.15}}},
}

# Okabe-Ito color-blind-safe palette
PALETTE = {
    "blue": "#0072B2",
    "orange": "#D55E00",
    "teal": "#009E73",
    "purple": "#CC79A7",
    "amber": "#E69F00",
    "sky": "#56B4E9",
    "ink": "#1E293B",
    "slate": "#64748B",
    "grid": "#E2E8F0",
}

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.labelsize": 8.5,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5,
        "axes.edgecolor": "#475569",
        "axes.linewidth": 0.7,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)


def _normalize(row: dict[str, int], alpha: float = 1.0) -> dict[str, float]:
    denom = sum(row.values()) + alpha * len(STATES)
    if denom <= 0:
        return {s: 1.0 / len(STATES) for s in STATES}
    return {s: (row.get(s, 0) + alpha) / denom for s in STATES}


def load_fitted_markov(cutoff: str = "2015-09-01", gap_seconds: int = 1800):
    """Fit Laplace-smoothed Markov matrices from DuckDB pre-cutoff ms-sessionized events."""
    gap_ms = gap_seconds * 1000
    con = duckdb.connect(str(DB_PATH), read_only=True)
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
            SELECT *, LAG(timestamp) OVER (PARTITION BY visitorid ORDER BY timestamp) AS prev_ts
            FROM base
        ),
        sessioned AS (
            SELECT *,
                   SUM(CASE WHEN prev_ts IS NULL OR timestamp - prev_ts > ? THEN 1 ELSE 0 END)
                   OVER (PARTITION BY visitorid ORDER BY timestamp ROWS UNBOUNDED PRECEDING) AS session_id
            FROM gaps
        ),
        states AS (
            SELECT *,
                   CASE event WHEN 'view' THEN 'Browse' WHEN 'addtocart' THEN 'Cart' WHEN 'transaction' THEN 'Purchase' END AS state
            FROM sessioned
        ),
        bounds AS (
            SELECT *, MIN(CASE WHEN state = 'Purchase' THEN timestamp END) OVER (PARTITION BY visitorid, session_id) AS purchase_ts
            FROM states
        ),
        purged AS (
            SELECT * FROM bounds WHERE purchase_ts IS NULL OR timestamp <= purchase_ts
        ),
        ordered AS (
            SELECT *,
                   LAG(state) OVER (PARTITION BY visitorid, session_id ORDER BY timestamp) AS prev_state,
                   ROW_NUMBER() OVER (PARTITION BY visitorid, session_id ORDER BY timestamp DESC) AS rev_ord
            FROM purged
        ),
        transitions AS (
            SELECT segment, prev_state AS from_state, state AS to_state
            FROM ordered
            WHERE prev_state IS NOT NULL AND prev_state IN ('Browse', 'Cart', 'Purchase')
        ),
        exits AS (
            SELECT segment, state AS from_state, 'Exit' AS to_state
            FROM ordered
            WHERE rev_ord = 1 AND purchase_ts IS NULL AND state IN ('Browse', 'Cart')
        ),
        all_t AS (
            SELECT * FROM transitions UNION ALL SELECT * FROM exits
        )
        SELECT segment, from_state, to_state, COUNT(*) AS support FROM all_t GROUP BY segment, from_state, to_state
        UNION ALL
        SELECT 'POPULATION' AS segment, from_state, to_state, COUNT(*) AS support FROM all_t GROUP BY from_state, to_state
        """,
        [cutoff, gap_ms],
    ).fetchall()
    con.close()

    counts: dict[str, dict[str, dict[str, int]]] = {}
    support: dict[str, dict[str, int]] = {}
    for seg, f_st, t_st, cnt in rows:
        counts.setdefault(str(seg), {}).setdefault(str(f_st), {})[str(t_st)] = int(cnt)
        support.setdefault(str(seg), {})[str(f_st)] = support.setdefault(str(seg), {}).get(str(f_st), 0) + int(cnt)

    matrices: dict[str, dict[str, dict[str, float]]] = {}
    pop_counts = counts.get("POPULATION", {})
    for scope in set(counts.keys()) | {"POPULATION"}:
        src = counts.get(scope, pop_counts)
        mat = {}
        for st in STATES:
            rc = src.get(st, {})
            if sum(rc.values()) == 0:
                rc = pop_counts.get(st, {})
            mat[st] = _normalize(rc, 1.0)
        matrices[scope] = mat
    return matrices, support


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return max(0.0, float(center - half)), min(1.0, float(center + half))


def apply_intervention(matrix: dict[str, dict[str, float]], key: str) -> dict[str, dict[str, float]]:
    policy = ASSUMED_INTERVENTIONS[key]
    res = {s: dict(r) for s, r in matrix.items()}
    for f_st, mods in policy["parameters"].items():
        for t_st, factor in mods.items():
            res[f_st][t_st] = min(1.0, max(0.0, res[f_st][t_st] * float(factor)))
        tot = sum(res[f_st].values())
        for s in res[f_st]:
            res[f_st][s] /= tot
    return res


def simulate_mc(matrix: dict[str, dict[str, float]], num_runs: int = 500, max_steps: int = 15, seed: int = 2026) -> dict:
    rng = np.random.default_rng(seed)
    converted = abandoned = horizon = 0
    lengths = []
    stage_counts = {s: 0 for s in STATES}
    for _ in range(num_runs):
        st = "Browse"
        path = [st]
        term = "HORIZON"
        for _step in range(max_steps):
            row = matrix[st]
            keys = list(row.keys())
            probs = np.array([row[k] for k in keys], dtype=float)
            probs /= probs.sum()
            nxt = str(rng.choice(keys, p=probs))
            path.append(nxt)
            if nxt == "Exit":
                abandoned += 1
                term = "ABANDONED"
                break
            if nxt == "Purchase":
                converted += 1
                term = "CONVERTED"
                break
            st = nxt
        if term == "HORIZON":
            horizon += 1
        lengths.append(len(path) - 1)
        for s in path:
            stage_counts[s] += 1
    lo, hi = wilson_ci(converted, num_runs)
    return {
        "converted": converted,
        "abandoned": abandoned,
        "horizon": horizon,
        "conversionProb": converted / num_runs,
        "ciLow": lo,
        "ciHigh": hi,
        "lengths": lengths,
        "stageCounts": stage_counts,
    }


def make_fig1_architecture() -> dict:
    """Fig 1: End-to-end NEXORA AI architecture with explicit provenance labels."""
    fig, ax = plt.subplots(figsize=(7.16, 2.55))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.6)
    ax.axis("off")

    boxes = [
        (0.2, 1.35, 1.85, 1.45, "RetailRocket Log\n2,756,101 events\n1,407,580 visitors\n[OBSERVED]", "#E0F2FE", PALETTE["blue"]),
        (2.45, 1.35, 1.95, 1.45, "DuckDB + Sessionizer\n1,800 s (ms) gap\nPoint-in-time <Sep 1\n[DERIVED]", "#ECFDF5", PALETTE["teal"]),
        (4.85, 2.15, 2.25, 1.15, "XGBoost V2 + MAPIE\nAUC 0.7581 | Brier 0.000181\n90.52% conformal cov.\n[PREDICTED]", "#EFF6FF", PALETTE["blue"]),
        (4.85, 0.25, 2.25, 1.50, "Hybrid Recommender\n& Markov Simulator\nLaplace + seeded MC\n[DERIVED / SIMULATED]", "#FFF7ED", PALETTE["orange"]),
        (7.55, 1.35, 2.25, 1.45, "Flask API + SQLite Twin\nS(t+1)=U(S(t), e(t))\nProvenance UI + Ledger\n[ASSUMED policies]", "#FAF5FF", PALETTE["purple"]),
    ]

    for x, y, w, h, label, fc, ec in boxes:
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.10",
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7.4, color=PALETTE["ink"])

    arrows = [
        ((2.05, 2.08), (2.45, 2.08)),
        ((4.40, 2.30), (4.85, 2.65)),
        ((4.40, 1.80), (4.85, 1.05)),
        ((7.10, 2.65), (7.55, 2.25)),
        ((7.10, 1.05), (7.55, 1.85)),
    ]
    for start, end in arrows:
        ax.add_patch(
            FancyArrowPatch(
                start, end,
                arrowstyle="-|>,head_length=4,head_width=2.5",
                color=PALETTE["ink"], linewidth=1.0,
            )
        )

    ax.text(
        5.0, 3.42,
        "NEXORA AI Pipeline & Provenance Contract (Observed -> Derived -> Predicted / Simulated -> Assumed)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color=PALETTE["ink"],
    )
    out = FIG_DIR / "fig1_architecture.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {"file": out.name, "status": "DONE"}


def make_fig2_leakage_comparison(eval_meta: dict) -> dict:
    """Fig 2: Lifetime-split leakage inflation vs strict temporal holdout."""
    eng = eval_meta["engagement_model"]
    leak = eng["previous_lifetime_split"]["xgboost"]
    temp = eng["performance"]
    heur = eng["heuristic_baseline"]

    metrics = ["ROC-AUC", "PR-AUC", "Precision", "Recall", "F1"]
    leak_vals = [leak["rocAuc"], leak["averagePrecision"], leak["precision"], leak["recall"], leak["f1"]]
    temp_vals = [temp["rocAuc"], temp["averagePrecision"], temp["precision"], temp["recall"], temp["f1"]]
    heur_vals = [heur["rocAuc"], heur["prAuc"], heur["precision"], heur["recall"], heur["f1"]]

    x = np.arange(len(metrics))
    w = 0.26

    fig, ax = plt.subplots(figsize=(3.55, 2.45))
    b1 = ax.bar(x - w, leak_vals, width=w, color=PALETTE["orange"], label="Lifetime split (leaked, n=211,137)")
    b2 = ax.bar(x, temp_vals, width=w, color=PALETTE["blue"], label="Temporal XGBoost (n=1,250,856)")
    ax.bar(x + w, heur_vals, width=w, color=PALETTE["teal"], label="Temporal cart-flag heuristic")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.2f}", ha="center", va="bottom", fontsize=6.2)

    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Score (unitless, [0, 1])")
    ax.set_title("Lifetime-Split Leakage vs. Temporal Holdout", pad=6)
    ax.grid(axis="y", color=PALETTE["grid"], linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=6.4)

    out = FIG_DIR / "fig2_leakage_comparison.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {"file": out.name, "status": "DONE"}


def make_fig3_calibration_reliability() -> dict:
    """Fig 3: Reliability curves before and after closed-form prior-shift calibration."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    test_df = extract_point_in_time_dataset(con, "2015-09-01", "2015-09-01", None)
    con.close()

    bundle = load_bundle()
    X_test = test_df[FEATURE_NAMES]
    y_test = test_df["is_buyer"].to_numpy(dtype=int)

    raw_prob = bundle["model"].predict_proba(X_test)[:, 1]
    cal_prob = calibrate(raw_prob, float(bundle["scale_pos_weight"]))

    brier_raw = float(brier_score_loss(y_test, raw_prob))
    brier_cal = float(brier_score_loss(y_test, cal_prob))

    def bin_curve(probs: np.ndarray, y: np.ndarray, edges: np.ndarray):
        mean_p, obs_f, counts = [], [], []
        for i in range(len(edges) - 1):
            mask = (probs >= edges[i]) & (probs <= edges[i + 1]) if i == len(edges) - 2 else (probs >= edges[i]) & (probs < edges[i + 1])
            if int(mask.sum()) >= 10:
                mean_p.append(float(probs[mask].mean()))
                obs_f.append(float(y[mask].mean()))
                counts.append(int(mask.sum()))
        return np.array(mean_p), np.array(obs_f), counts

    raw_mp, raw_of, raw_cnt = bin_curve(raw_prob, y_test, np.linspace(0.0, 1.0, 11))
    cal_min = max(float(cal_prob.min()), 1e-6)
    cal_edges = np.concatenate([[0.0], np.geomspace(cal_min, float(cal_prob.max()), 10)])
    cal_mp, cal_of, cal_cnt = bin_curve(cal_prob, y_test, cal_edges)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 2.55))

    ax1.plot([0, 1], [0, 1], "--", color=PALETTE["slate"], linewidth=0.9, label="Perfect calibration")
    ax1.plot(raw_mp, raw_of, "o-", color=PALETTE["orange"], markersize=4, linewidth=1.3,
             label=f"Raw XGBoost (Brier={brier_raw:.4f})")
    ax1.set_title("Uncalibrated Reweighted Scores", pad=5)
    ax1.set_xlabel("Mean predicted probability")
    ax1.set_ylabel("Observed buyer frequency")
    ax1.set_xlim(-0.02, 1.02)
    ax1.set_ylim(-0.02, 0.25)
    ax1.grid(color=PALETTE["grid"], linewidth=0.6)
    ax1.legend(loc="upper left", fontsize=7.0)

    max_cal = max(float(cal_mp.max()), float(cal_of.max())) * 1.15
    ax2.plot([0, max_cal], [0, max_cal], "--", color=PALETTE["slate"], linewidth=0.9, label="Perfect calibration")
    ax2.plot(cal_mp, cal_of, "s-", color=PALETTE["blue"], markersize=4, linewidth=1.3,
             label=f"Prior-shift calibrated (Brier={brier_cal:.6f})")
    ax2.set_title("Calibrated Scores (Temporal Holdout, n=1,250,856)", pad=5)
    ax2.set_xlabel("Mean calibrated probability")
    ax2.set_ylabel("Observed buyer frequency")
    ax2.set_xlim(0, max_cal)
    ax2.set_ylim(0, max_cal)
    ax2.grid(color=PALETTE["grid"], linewidth=0.6)
    ax2.legend(loc="upper left", fontsize=7.0)

    out = FIG_DIR / "fig3_calibration_reliability.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {
        "file": out.name,
        "status": "DONE",
        "brierRaw": brier_raw,
        "brierCalibrated": brier_cal,
        "rawBins": len(raw_cnt),
        "calibratedBins": len(cal_cnt),
    }


def make_fig4_markov_transitions(matrices: dict, support: dict) -> dict:
    """Fig 4: Fitted 30-min Markov transition matrices (POPULATION vs Engaged Browser)."""
    scopes = [("POPULATION", "Global Population Prior"), ("Engaged Browser", "Engaged Browser Segment")]

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.7))
    state_list = list(STATES)

    for ax, (scope, title) in zip(axes, scopes):
        mat = np.array([[matrices[scope][s_from][s_to] for s_to in state_list] for s_from in state_list])
        im = ax.imshow(mat, cmap="Blues", vmin=0.0, vmax=1.0, aspect="auto")
        ax.set_xticks(range(len(state_list)))
        ax.set_yticks(range(len(state_list)))
        ax.set_xticklabels(state_list, rotation=20, ha="right")
        ax.set_yticklabels(state_list)
        ax.set_xlabel("Next state t+1")
        ax.set_ylabel("Current state t")
        ax.set_title(f"{title} (n={sum(support[scope].values()):,})", pad=5)
        for i in range(len(state_list)):
            for j in range(len(state_list)):
                val = mat[i, j]
                color = "white" if val > 0.52 else PALETTE["ink"]
                ax.text(j, i, f"{val:.3f}", ha="center", va="center", color=color, fontsize=7.0)

    cbar = fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.85, pad=0.02)
    cbar.set_label("Transition probability", fontsize=7.5)

    out = FIG_DIR / "fig4_markov_transitions.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {
        "file": out.name,
        "status": "DONE",
        "populationMatrix": matrices["POPULATION"],
        "engagedBrowserMatrix": matrices["Engaged Browser"],
    }


def make_fig5_occupancy_validation(matrices: dict) -> dict:
    """Fig 5: Held-out Sep 2015 observed session occupancy & path lengths vs seeded MC."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    sep_events = con.execute(
        """
        SELECT timestamp, visitorid, event
        FROM events
        WHERE date >= '2015-09-01'
        ORDER BY visitorid, timestamp
        """
    ).df()
    con.close()

    sep_events["gap_ms"] = sep_events.groupby("visitorid")["timestamp"].diff().fillna(0)
    sep_events["new_session"] = (sep_events["gap_ms"] > 1_800_000).astype(int)
    sep_events["session_id"] = sep_events.groupby("visitorid")["new_session"].cumsum()
    sep_events["journey_state"] = sep_events["event"].map(EVENT_TO_STATE)

    obs_lengths = []
    obs_stage_counts = {s: 0 for s in STATES}
    n_sessions = 0
    for _, grp in sep_events.groupby(["visitorid", "session_id"], sort=False):
        sts = [str(s) for s in grp["journey_state"].dropna()]
        if not sts:
            continue
        if "Purchase" not in sts:
            sts.append("Exit")
        else:
            sts = sts[: sts.index("Purchase") + 1]
        n_sessions += 1
        obs_lengths.append(min(15, len(sts) - 1))
        for st in sts[:16]:
            obs_stage_counts[st] += 1

    obs_total = sum(obs_stage_counts.values())
    obs_occ = {s: obs_stage_counts[s] / obs_total for s in STATES}
    obs_lengths_arr = np.array(obs_lengths, dtype=int)

    n_sim = 2000
    sim = simulate_mc(matrices["POPULATION"], num_runs=n_sim, max_steps=15, seed=2026)
    sim_total = sum(sim["stageCounts"].values())
    sim_occ = {s: sim["stageCounts"][s] / sim_total for s in STATES}
    sim_lengths_arr = np.array(sim["lengths"], dtype=int)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 2.45))

    x = np.arange(len(STATES))
    w = 0.36
    ax1.bar(x - w / 2, [obs_occ[s] for s in STATES], width=w, color=PALETTE["teal"],
            label=f"Held-out Sep observed (n={n_sessions:,} sessions)")
    ax1.bar(x + w / 2, [sim_occ[s] for s in STATES], width=w, color=PALETTE["blue"],
            label=f"Markov MC simulated (n={n_sim:,}, seed=2026)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(STATES)
    ax1.set_ylabel("State occupancy share")
    ax1.set_title("State Occupancy: Observed vs. Simulated", pad=5)
    ax1.grid(axis="y", color=PALETTE["grid"], linewidth=0.6)
    ax1.set_axisbelow(True)
    ax1.legend(loc="upper right", fontsize=6.5)

    bins = np.arange(1, 8)
    obs_hist = [float(np.mean(obs_lengths_arr == k)) for k in bins[:-1]] + [float(np.mean(obs_lengths_arr >= 7))]
    sim_hist = [float(np.mean(sim_lengths_arr == k)) for k in bins[:-1]] + [float(np.mean(sim_lengths_arr >= 7))]
    labels = [str(k) for k in bins[:-1]] + ["7+"]
    x2 = np.arange(len(labels))
    ax2.bar(x2 - w / 2, obs_hist, width=w, color=PALETTE["teal"], label="Observed Sep")
    ax2.bar(x2 + w / 2, sim_hist, width=w, color=PALETTE["blue"], label="Simulated MC")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels)
    ax2.set_xlabel("Transitions per session (step count)")
    ax2.set_ylabel("Session share")
    ax2.set_title("Session Path-Length Distribution", pad=5)
    ax2.grid(axis="y", color=PALETTE["grid"], linewidth=0.6)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper right", fontsize=6.5)

    out = FIG_DIR / "fig5_occupancy_validation.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {
        "file": out.name,
        "status": "DONE",
        "observedSessions": n_sessions,
        "observedOccupancy": obs_occ,
        "simulatedOccupancy": sim_occ,
        "observedMeanLength": float(obs_lengths_arr.mean()),
        "simulatedMeanLength": float(sim_lengths_arr.mean()),
    }


def make_fig6_interventions_assumed(matrices: dict) -> dict:
    """Fig 6: Baseline vs ASSUMED counterfactual policies with 95% Wilson CIs."""
    con = duckdb.connect(str(DB_PATH), read_only=True)
    seg_row = con.execute("SELECT customer_segment FROM digital_twins WHERE visitorid = 1150086").fetchone()
    con.close()
    segment = str(seg_row[0]) if seg_row else "POPULATION"
    base_matrix = matrices.get(segment, matrices["POPULATION"])

    policies = ["NONE", "RE_ENGAGEMENT", "DISCOVERY", "RECOMMENDATION"]
    labels = ["Baseline\n(DERIVED)", "Cart Re-eng.\n(ASSUMED)", "Discovery\n(ASSUMED)", "Rec. Policy\n(ASSUMED)"]
    results = [simulate_mc(apply_intervention(base_matrix, p), num_runs=500, max_steps=15, seed=2026) for p in policies]

    conv = np.array([r["conversionProb"] for r in results])
    ci_lo = np.array([r["ciLow"] for r in results])
    ci_hi = np.array([r["ciHigh"] for r in results])
    err = np.vstack([conv - ci_lo, ci_hi - conv])

    x = np.arange(len(policies))
    colors = [PALETTE["teal"], PALETTE["orange"], PALETTE["amber"], PALETTE["purple"]]

    fig, ax = plt.subplots(figsize=(3.55, 2.45))
    bars = ax.bar(x, conv * 100.0, yerr=err * 100.0, capsize=3.5, width=0.55, color=colors, ecolor=PALETTE["ink"])
    for bar, val in zip(bars, conv * 100.0):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 3.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=7.0)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.0)
    ax.set_ylim(0, max((ci_hi * 100.0).max() + 8.0, 45.0))
    ax.set_ylabel("Simulated conversion (%) ± 95% Wilson CI")
    ax.set_title(f"Counterfactual Policies (C-1150086, {segment}, ASSUMED)", pad=6, fontsize=8.5)
    ax.grid(axis="y", color=PALETTE["grid"], linewidth=0.6)
    ax.set_axisbelow(True)

    out = FIG_DIR / "fig6_interventions_assumed.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return {
        "file": out.name,
        "status": "DONE",
        "visitorId": 1150086,
        "segment": segment,
        "numRuns": 500,
        "seed": 2026,
        "policies": [
            {
                "key": p,
                "conversionProb": r["conversionProb"],
                "ciLow": r["ciLow"],
                "ciHigh": r["ciHigh"],
                "abandoned": r["abandoned"],
                "converted": r["converted"],
                "horizon": r["horizon"],
                "provenance": ASSUMED_INTERVENTIONS[p]["provenance"],
            }
            for p, r in zip(policies, results)
        ],
    }


def write_latex_tables(eval_meta: dict, val: dict, conf: dict, boot: dict, sess: dict) -> None:
    """Write reproducible IEEEtran booktabs LaTeX tables under docs/paper/tables/."""
    sens = val["sessionSensitivity"]
    t1 = r"""\begin{table}[t]
\centering
\caption{Sessionization Inactivity-Gap Sensitivity (Pre-2015-09-01 Training Transitions; Unix-ms Corrected)}
\label{tab:session_sensitivity}
\begin{tabular}{@{}rrrr@{}}
\toprule
Gap $g$ & Browse $\rightarrow$ Exit & Browse $\rightarrow$ Cart & Transitions \\
\midrule
"""
    for gap_s, label in [("900", "15 min (900 s)"), ("1800", "30 min (1800 s)"), ("3600", "60 min (3600 s)")]:
        row = sens[gap_s]
        b = row["Browse"]
        t1 += f"{label} & {b['Exit']:.6f} & {b['Cart']:.6f} & {row['trainingTransitions']:,} \\\\\n"
    t1 += r"""\bottomrule
\end{tabular}
\end{table}
"""
    (TAB_DIR / "tab_session_sensitivity.tex").write_text(t1, encoding="utf-8")

    eng = eval_meta["engagement_model"]
    leak = eng["previous_lifetime_split"]["xgboost"]
    heur = eng["heuristic_baseline"]
    model_boot = boot["model"]
    t2 = r"""\begin{table}[t]
\centering
\caption{Purchase Prediction: Quarantined Lifetime Split vs.\ Temporal Holdout ($n=1{,}250{,}856$, $227$ Buyers)}
\label{tab:model_metrics}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lrrrr@{}}
\toprule
Model / Protocol & ROC-AUC & PR-AUC & Precision & Recall \\
\midrule
"""
    t2 += f"XGBoost Lifetime (Leaked) & {leak['rocAuc']:.4f} & {leak['averagePrecision']:.4f} & {leak['precision']:.4f} & {leak['recall']:.4f} \\\\\n"
    t2 += r"\midrule" + "\n"
    t2 += f"Cart-Flag Heuristic (Temporal) & {heur['rocAuc']:.4f} & {heur['prAuc']:.4f} & {heur['precision']:.4f} & {heur['recall']:.4f} \\\\\n"
    for m in eng["model_comparison"]:
        tag = " (Champion)" if m.get("champion") else ""
        t2 += f"{m['model']}{tag} & {m['rocAuc']:.4f} & {m['prAuc']:.4f} & {m['precision']:.4f} & {m['recall']:.4f} \\\\\n"
    t2 += r"\midrule" + "\n"
    fv = model_boot["fullVsHeuristic"]
    t2 += (
        f"\\multicolumn{{5}}{{@{{}}l@{{\\hspace{{0pt}}}}}}{{\\footnotesize Paired $\\Delta$AUC vs.\\ Heuristic ($B=200$): "
        f"$+{fv['estimate']:.4f}$ (95\\% CI $[{fv['ciLow']:.4f}, {fv['ciHigh']:.4f}]$, $p={fv['pTwoSided']:.4f}$)}} \\\\\n"
    )
    mc = model_boot["pairedMcNemarAllRows"]
    t2 += (
        f"\\multicolumn{{5}}{{@{{}}l@{{\\hspace{{0pt}}}}}}{{\\footnotesize Exact McNemar (all rows): "
        f"{mc['modelOnlyCorrect']:,} vs.\\ {mc['baselineOnlyCorrect']:,}, $p={mc['pExactTwoSided']:.1e}$; "
        f"MAPIE 90\\% cov.: {conf['empiricalCoverage']*100:.2f}\\%}} \\\\\n"
    )
    t2 += r"""\bottomrule
\end{tabular}%
}
\end{table}
"""
    (TAB_DIR / "tab_model_metrics.tex").write_text(t2, encoding="utf-8")

    t3 = r"""\begin{table}[t]
\centering
\caption{Median-Imputation Feature Ablations ($B=200$ Paired Bootstraps, Stratified Temporal Sample $n=50{,}000$, $227$ Buyers)}
\label{tab:feature_ablations}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lrrr@{}}
\toprule
Ablated Feature & Ablated AUC & $\Delta$AUC & 95\% Paired CI \\
\midrule
"""
    for row in model_boot["featureAblations"]:
        fname = row["feature"].replace("_", r"\_")
        t3 += (
            f"\\texttt{{{fname}}} & {row['ablatedAuc']:.4f} & "
            f"{row['aucDecrease']:+.4f} & $[{row['differenceCiLow']:+.4f}, {row['differenceCiHigh']:+.4f}]$ \\\\\n"
        )
    t3 += r"""\bottomrule
\end{tabular}%
}
\end{table}
"""
    (TAB_DIR / "tab_feature_ablations.tex").write_text(t3, encoding="utf-8")

    rt = boot["recommenderTemporal"]
    rs = sess
    pop_s = rs["popularityMetrics"]
    t4 = r"""\begin{table}[t]
\centering
\caption{Hybrid Recommender vs.\ Popularity Under Two Non-Comparable Protocols (@10)}
\label{tab:recommender_metrics}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}llrrrrr@{}}
\toprule
Protocol & Model & HitRate & MRR & Coverage & ARP & McNemar $p$ \\
\midrule
"""
    t4 += (
        f"P1: Temp.\\ Tx ($n={rt['customersEvaluated']:,}$) & Hybrid & "
        f"{rt['hybridHitRateAt10']:.4f} & {rt['hybridMRRAt10']:.4f} & "
        f"{rt['hybridCatalogCoverage']:.5f} & {rt['hybridMeanRecommendationPopularity']:.1f} & "
        f"{rt['pairedMcNemarHits']['pExactTwoSided']:.4f} \\\\\n"
    )
    t4 += (
        f"P1: Temp.\\ Tx ($n={rt['customersEvaluated']:,}$) & Popularity & "
        f"{rt['popularityHitRateAt10']:.4f} & {rt['popularityMRRAt10']:.4f} & "
        f"{rt['popularityCatalogCoverage']:.5f} & {rt['popularityMeanRecommendationPopularity']:.1f} & --- \\\\\n"
    )
    t4 += r"\midrule" + "\n"
    t4 += (
        f"P2: Next-Sess.\\ ($n={rs['sessionPairsEvaluated']:,}$) & Hybrid & "
        f"{rs['hybridHitRateAt10']:.4f} & {rs['hybridMRRAt10']:.4f} & "
        f"{rs['hybridCatalogCoverage']:.5f} & {pop_s['hybridMeanItemPopularity']:.1f} & "
        f"{rs['pairedMcNemarHits']['pExactTwoSided']:.1e} \\\\\n"
    )
    t4 += (
        f"P2: Next-Sess.\\ ($n={rs['sessionPairsEvaluated']:,}$) & Popularity & "
        f"{rs['popularityHitRateAt10']:.4f} & {rs['popularityMRRAt10']:.4f} & "
        f"{rs['popularityCatalogCoverage']:.5f} & {pop_s['popularityMeanItemPopularity']:.1f} & --- \\\\\n"
    )
    t4 += r"""\bottomrule
\end{tabular}%
}
\end{table}
"""
    (TAB_DIR / "tab_recommender_metrics.tex").write_text(t4, encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    eval_meta = json.loads(EVAL_JSON.read_text(encoding="utf-8"))
    val = json.loads(VAL_JSON.read_text(encoding="utf-8"))
    conf = json.loads(CONF_JSON.read_text(encoding="utf-8"))
    boot = json.loads(BOOT_JSON.read_text(encoding="utf-8"))
    sess = json.loads(SESS_JSON.read_text(encoding="utf-8"))

    matrices, support = load_fitted_markov("2015-09-01", 1800)

    manifest = {
        "fig1": make_fig1_architecture(),
        "fig2": make_fig2_leakage_comparison(eval_meta),
        "fig3": make_fig3_calibration_reliability(),
        "fig4": make_fig4_markov_transitions(matrices, support),
        "fig5": make_fig5_occupancy_validation(matrices),
        "fig6": make_fig6_interventions_assumed(matrices),
    }
    write_latex_tables(eval_meta, val, conf, boot, sess)
    manifest["tables"] = [
        "tab_session_sensitivity.tex",
        "tab_model_metrics.tex",
        "tab_feature_ablations.tex",
        "tab_recommender_metrics.tex",
    ]
    out_json = DATA_DIR / "paper_metrics.json"
    out_json.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
