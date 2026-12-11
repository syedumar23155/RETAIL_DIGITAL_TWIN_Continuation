"""
Loader and cache for datasets/processed/evaluation_metrics.json.

Provides a versioned, centralized source of truth for offline benchmark
and evaluation metrics across the application.
"""

from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[2]
TEMPORAL_METRICS_PATH = ROOT / "backend" / "artifacts" / "evaluation_metrics.json"
LEGACY_METRICS_PATH = ROOT / "datasets" / "processed" / "evaluation_metrics.json"
METRICS_PATH = TEMPORAL_METRICS_PATH if TEMPORAL_METRICS_PATH.exists() else LEGACY_METRICS_PATH


@lru_cache(maxsize=1)
def load_evaluation_metrics() -> Dict[str, Any]:
    """Load and cache the versioned evaluation metrics JSON."""
    path = TEMPORAL_METRICS_PATH if TEMPORAL_METRICS_PATH.exists() else LEGACY_METRICS_PATH
    if not path.exists():
        raise FileNotFoundError(f"Evaluation metrics file not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def reload_evaluation_metrics() -> Dict[str, Any]:
    """Clear cache and reload metrics from disk."""
    load_evaluation_metrics.cache_clear()
    return load_evaluation_metrics()
