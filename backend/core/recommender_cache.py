"""
Recommender Engine Singleton Cache.

Serializes a fitted HybridRecommender to disk so the API can load
it once at startup (zero per-request training overhead).

Usage:
    # Build once (offline, ~60s):
    python -m backend.core.recommender_cache

    # Then in API code:
    from backend.core.recommender_cache import get_recommender
    rec = get_recommender()
    result = rec.recommend(visitor_id, n=10)

Provenance: OBSERVED (trained on RetailRocket event data)
"""

from __future__ import annotations

import os
import pickle
import pathlib
import threading

import pandas as pd

from backend.core.recommendation_engine import HybridRecommender

# ─────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────
_BASE = pathlib.Path(__file__).resolve().parents[2]
_EVENTS_CSV = _BASE / "datasets" / "raw" / "events.csv"
_TWINS_CSV = _BASE / "datasets" / "processed" / "digital_twins_with_predictions_v2.csv"
_PICKLE_PATH = _BASE / "datasets" / "processed" / "recommender_engine.pkl"


# ─────────────────────────────────────────────────────────────────
# Build & Persist
# ─────────────────────────────────────────────────────────────────
def build_and_save() -> HybridRecommender:
    """
    Load raw data, fit HybridRecommender, save to disk.
    ~60 s on first run; subsequent loads take < 2 s.
    """
    print("[recommender_cache] Loading RetailRocket events …")
    events_df = pd.read_csv(_EVENTS_CSV)

    print("[recommender_cache] Loading digital-twin profiles …")
    twins_df = pd.read_csv(_TWINS_CSV)

    rec = HybridRecommender()
    rec.fit(events_df, twins_df, train_before="2015-09-01")

    _PICKLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(_PICKLE_PATH, "wb") as fh:
        pickle.dump(rec, fh, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"[recommender_cache] Saved fitted engine → {_PICKLE_PATH}")
    return rec


def load_saved() -> HybridRecommender:
    """Load a previously pickled recommender from disk."""
    with open(_PICKLE_PATH, "rb") as fh:
        return pickle.load(fh)


# ─────────────────────────────────────────────────────────────────
# Thread-safe Singleton
# ─────────────────────────────────────────────────────────────────
_lock = threading.Lock()
_instance: HybridRecommender | None = None


def get_recommender() -> HybridRecommender:
    """
    Return the singleton fitted HybridRecommender.
    - If the pickle exists on disk → loads it (fast, ~1-2 s).
    - If not → builds and saves it (slow, ~60 s; only ever happens once).
    """
    global _instance
    if _instance is not None:
        return _instance

    with _lock:
        if _instance is not None:
            return _instance

        if _PICKLE_PATH.exists():
            print("[recommender_cache] Loading pre-fitted engine from disk …")
            _instance = load_saved()
            print("[recommender_cache] Engine ready (loaded from pickle).")
        else:
            print("[recommender_cache] No pickle found — fitting from scratch …")
            _instance = build_and_save()
            print("[recommender_cache] Engine ready (newly fitted).")

    return _instance


# ─────────────────────────────────────────────────────────────────
# CLI entry-point:  python -m backend.core.recommender_cache
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Offline HybridRecommender Training ===")
    rec = build_and_save()
    print("Done. Pickle written to:", _PICKLE_PATH)
