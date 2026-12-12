"""Tests for Cycle 5 research statistics helpers and generated evidence artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from research.run_research_statistics import bootstrap_ci, exact_mcnemar

ROOT = Path(__file__).resolve().parents[1]


def test_bootstrap_ci_bounds_and_p_value():
    diffs = np.array([0.02, 0.03, 0.04, 0.05, 0.06])
    res = bootstrap_ci(diffs)
    assert abs(res["estimate"] - 0.04) < 1e-9
    assert res["ciLow"] <= res["estimate"] <= res["ciHigh"]
    assert 0.0 <= res["pTwoSided"] <= 1.0
    assert res["pTwoSided"] == 0.0


def test_exact_mcnemar_handles_large_disagreements_without_overflow():
    a = np.array([True] * 2500 + [False] * 100)
    b = np.array([False] * 2500 + [True] * 100)
    res = exact_mcnemar(a, b)
    assert res["modelOnlyCorrect"] == 2500
    assert res["baselineOnlyCorrect"] == 100
    assert res["disagreements"] == 2600
    assert 0.0 <= res["pExactTwoSided"] < 1e-12


def test_bootstrap_and_ablation_artifact_contract():
    path = ROOT / "docs" / "cycle5" / "BOOTSTRAP_AND_RECOMMENDER_RESULTS.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    model = data["model"]
    assert model["fullHoldoutRows"] == 1_250_856
    assert model["fullHoldoutBuyers"] == 227
    assert len(model["featureAblations"]) == 8
    assert model["fullVsHeuristic"]["ciLow"] > 0.0

    rec = data["recommenderTemporal"]
    assert rec["customersEvaluated"] == 1_290
    assert "do not compare directly" in rec["directComparisonWarning"].lower()


def test_session_recommender_eval_artifact_contract():
    path = ROOT / "docs" / "cycle5" / "SESSION_RECOMMENDER_EVAL.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["sessionGapSeconds"] == 1800
    assert data["sessionPairsEvaluated"] == 28_023
    assert data["multiSessionVisitors"] == 16_281
    assert "must not be compared directly" in data["directComparisonWarning"].lower()
    assert 0.0 <= data["hybridHitRateAt10"] <= 1.0
    assert 0.0 <= data["hybridMRRAt10"] <= 1.0
    assert data["hybridCatalogCoverage"] > data["popularityCatalogCoverage"]
    assert data["popularityMetrics"]["popularityBiasReductionPct"] > 0.0
