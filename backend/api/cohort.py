"""
Retail Digital Twin — Cohort Explorer API
Frontend consumer: src/routes/cohort.tsx (via src/hooks/use-cohort.ts)

Powered by high-performance DuckDB analytical engine.
"""

from __future__ import annotations
from flask import Blueprint, jsonify, request
from backend.data.duckdb_engine import DuckDBEngine

cohort_bp = Blueprint("cohort", __name__)


def _arg(name: str) -> str | None:
    value = request.args.get(name)
    if value is None:
        return None
    value = value.strip()
    if value == "" or value.lower() == "all":
        return None
    return value


def _float_arg(name: str, default: float) -> float:
    try:
        return float(request.args.get(name, default))
    except (TypeError, ValueError):
        return default


@cohort_bp.route("/api/cohort/options", methods=["GET"])
def cohort_options():
    engine = DuckDBEngine.get_instance()
    return jsonify(engine.get_cohort_options())


@cohort_bp.route("/api/cohort", methods=["GET"])
def cohort():
    """
    Filter the twin population and return live cohort analytics.
    """
    segment = _arg("segment")
    clv_tier = _arg("clvTier")
    behavior = _arg("behavior")
    min_prob = max(0.0, _float_arg("minProb", 0.0))
    max_prob = min(1.0, _float_arg("maxProb", 1.0))
    if min_prob > max_prob:
        min_prob, max_prob = max_prob, min_prob

    engine = DuckDBEngine.get_instance()
    res = engine.filter_cohort(
        segment=segment,
        clv_tier=clv_tier,
        behavior=behavior,
        min_prob=min_prob,
        max_prob=max_prob,
    )
    return jsonify(res)
