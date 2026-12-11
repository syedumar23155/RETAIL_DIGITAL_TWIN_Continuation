"""
Retail Digital Twin — Page 5 Simulation API

Scenario simulation for the Journey Simulator.

Architecture:

    Current Digital Twin
            ↓
      Scenario Inputs
            ↓
      Leakage-free features
            ↓
        XGBoost V2
            ↓
     Scenario prediction
            ↓
     Hybrid Recommender
            ↓
       Strategy output

Important:
- Historical customer data comes from RetailRocket.
- Scenario controls are hypothetical inputs.
- Purchase history is NEVER used as an XGBoost input feature.
"""

from __future__ import annotations

from functools import lru_cache
import json

import numpy as np
import pandas as pd
from flask import Blueprint, jsonify, request

from backend.utils.data_loader import load_twins
from backend.core.recommender_cache import get_recommender
from backend.core.journey_engine import MarkovJourneyEngine
from backend.core.learned_journey_engine import (
    JourneyConfig,
    EXPERIMENT_LOG,
    run_monte_carlo,
)
from backend.models.calibration import calibrate
from backend.models.bundle import load_bundle, positive_weight


simulator_bp = Blueprint("simulator", __name__)


# ============================================================
# MODEL LOADING
# ============================================================

def _load_model_bundle():
    """
    The persisted Module 3 V2 XGBoost bundle (model, feature order, calibrated
    threshold, calibration weight). Cached in backend.models.bundle so every
    endpoint reads the same object.
    """
    return load_bundle()


# ============================================================
# RECOMMENDER
# ============================================================

def _get_recommender():
    """
    Return the pre-fitted cached HybridRecommender singleton.
    """
    return get_recommender()


# ============================================================
# PERCENTILE CALCULATION
# ============================================================

@lru_cache(maxsize=1)
def _get_engagement_reference():
    """
    Return the population engagement-score reference used by
    Module 3 V2.

    V2 engagement score:

        views + 3 × carts
    """

    twins = load_twins()

    scores = (
        twins["total_views"].astype(float)
        + twins["total_addtocarts"].astype(float) * 3
    )

    return np.sort(scores.to_numpy())


def _percentile_from_reference(
    score: float,
    reference: np.ndarray,
) -> float:
    """
    Calculate the percentile of a scenario engagement score
    against the real customer population.
    """

    if len(reference) == 0:
        return 0.0

    position = np.searchsorted(
        reference,
        score,
        side="right",
    )

    percentile = (
        position / len(reference)
    ) * 100.0

    return round(
        float(np.clip(percentile, 0.0, 100.0)),
        1,
    )


# ============================================================
# FEATURE CONSTRUCTION
# ============================================================

def _build_scenario_features(
    total_views: int,
    total_addtocarts: int,
):
    """
    Build exactly the same 8 leakage-free features used by
    Module 3 V2.

    Purchase count is intentionally NOT used.
    """

    total_views = max(
        0,
        int(total_views),
    )

    total_addtocarts = max(
        0,
        int(total_addtocarts),
    )

    view_to_cart_rate = (
        total_addtocarts / total_views * 100.0
        if total_views > 0
        else 0.0
    )

    cart_rate_flag = int(
        total_addtocarts > 0
    )

    engagement_score = (
        total_views
        + total_addtocarts * 3
    )

    total_events = (
        total_views
        + total_addtocarts
    )

    activity_ratio = (
        total_addtocarts
        / (total_views + 1)
    )

    engagement_reference = (
        _get_engagement_reference()
    )

    engagement_percentile = (
        _percentile_from_reference(
            engagement_score,
            engagement_reference,
        )
    )

    return pd.DataFrame(
        [
            {
                "total_views": total_views,
                "total_addtocarts": total_addtocarts,
                "view_to_cart_rate": round(
                    view_to_cart_rate,
                    2,
                ),
                "cart_rate_flag": cart_rate_flag,
                "engagement_score_clean": engagement_score,
                "total_events_clean": total_events,
                "activity_ratio": round(
                    activity_ratio,
                    4,
                ),
                "engagement_percentile_clean":
                    engagement_percentile,
            }
        ]
    )


# ============================================================
# BASIC VALIDATION
# ============================================================

def _number(
    payload: dict,
    key: str,
    default: int,
) -> int:
    """
    Safely read a non-negative integer from scenario JSON.
    """

    value = payload.get(
        key,
        default,
    )

    try:
        value = int(value)
    except (
        TypeError,
        ValueError,
    ):
        value = default

    return max(
        0,
        value,
    )


# ============================================================
# CUSTOMER LOOKUP
# ============================================================

def _get_customer(visitor_id: int):
    """
    Return the real Digital Twin row for one customer.
    """

    twins = load_twins()

    row = twins[
        twins["visitorid"] == visitor_id
    ]

    if row.empty:
        return None

    return row.iloc[0]


# ============================================================
# SEGMENT / STRATEGY HELPERS
# ============================================================

def _scenario_state(
    views: int,
    carts: int,
    purchases: int,
) -> str:
    """
    Human-readable funnel state for the scenario.
    """

    if purchases > 0:
        return "PURCHASE"

    if carts > 0:
        return "INTENT"

    if views > 3:
        return "CONSIDERATION"

    return "AWARENESS"


def _strategy_from_probability(
    probability: float,
    carts: int,
    views: int,
) -> str:
    """
    Determine the scenario strategy.

    This intentionally mirrors the state-aware strategy concept
    used by the project's recommendation engine, whose 0.50 / 0.20
    cut-points were tuned against the model's raw reweighted score.
    Probabilities are now served calibrated, so the cut-points are
    put through the same monotone map rather than left as literals —
    that keeps every strategy assignment identical instead of
    silently retiring HIGH_INTENT.
    """

    high_intent, medium_intent = _strategy_cutpoints()

    if carts > 0 and probability >= high_intent:
        return "HIGH_INTENT"

    if carts > 0 or probability >= medium_intent:
        return "MEDIUM_INTENT"

    if views <= 1:
        return "COLD_START"

    return "DISCOVERY"


@lru_cache(maxsize=1)
def _strategy_cutpoints() -> tuple[float, float]:
    """The recommender's raw-space 0.50 / 0.20 cut-points, calibrated."""

    weight = positive_weight()

    return (
        calibrate(0.50, weight),
        calibrate(0.20, weight),
    )


# ============================================================
# OMNICHANNEL TOUCHPOINTS
# ============================================================

CHANNELS = [
    {
        "key": "web",
        "label": "Online Store",
        "medium": "Digital",
        "description":
            "Desktop and mobile web sessions - the real RetailRocket event stream.",
    },
    {
        "key": "app",
        "label": "Mobile App",
        "medium": "Digital",
        "description":
            "In-app browsing and basket activity.",
    },
    {
        "key": "store",
        "label": "In-Store",
        "medium": "Physical",
        "description":
            "Shelf and kiosk product interactions plus associate-assisted basket adds.",
    },
]

CHANNEL_KEYS = [
    channel["key"]
    for channel in CHANNELS
]


def _read_channels(
    payload: dict,
    baseline_views: int,
    baseline_carts: int,
):
    """
    Read the per-channel scenario from the request.

    RetailRocket is a web-only event dataset, so a customer's observed
    baseline activity is attributed entirely to the `web` channel. The
    `app` and `store` channels start empty and are filled in by the
    operator in the UI - those are explicitly simulated touchpoints
    rather than observed data, and the response flags them as such.
    """

    raw = payload.get("channels")

    if isinstance(raw, dict):
        channels = {}

        for key in CHANNEL_KEYS:
            entry = raw.get(key)

            if not isinstance(entry, dict):
                entry = {}

            channels[key] = {
                "views": _number(entry, "views", 0),
                "carts": _number(entry, "carts", 0),
            }

        return channels

    # Legacy flat payload ({"views": .., "carts": ..}) or an empty body:
    # everything sits on the real web channel.
    return {
        "web": {
            "views": _number(
                payload,
                "views",
                baseline_views,
            ),
            "carts": _number(
                payload,
                "carts",
                baseline_carts,
            ),
        },
        "app": {"views": 0, "carts": 0},
        "store": {"views": 0, "carts": 0},
    }


def _score_totals(
    model,
    feature_names,
    total_views: int,
    total_addtocarts: int,
):
    """
    Score one unified interaction total with the real XGBoost V2 model.

    The returned probability is calibrated onto the real buyer base rate with
    the same correction applied when the prediction dataset was generated, so a
    scenario left at the customer's observed activity reproduces the
    `buy_probability` stored for them in digital_twins_with_predictions_v2.csv.
    Without it the simulator would report a score ~119x too high and disagree
    with Page 2 for the very same customer.
    """

    features = _build_scenario_features(
        total_views,
        total_addtocarts,
    )

    raw = float(
        model.predict_proba(
            features[feature_names]
        )[0, 1]
    )

    probability = calibrate(
        raw,
        positive_weight(),
    )

    return features, probability


def _build_journey(
    channels: dict,
    limit: int = 14,
):
    """
    Build a cross-channel journey sequence for the scenario.

    The unified twin stores interaction *counts* per channel, not real
    timestamps, so the ordering here is a deterministic round-robin
    interleave for visualisation only. The response marks it simulated.
    """

    queues = []

    for spec in CHANNELS:
        channel = channels[spec["key"]]

        actions = (
            ["Product view"] * channel["views"]
            + ["Added to basket"] * channel["carts"]
        )

        if actions:
            queues.append((spec, actions))

    journey = []
    index = 0

    while (
        any(actions for _, actions in queues)
        and len(journey) < limit
    ):
        spec, actions = queues[
            index % len(queues)
        ]

        if actions:
            journey.append(
                {
                    "step": len(journey) + 1,
                    "channel": spec["key"],
                    "label": spec["label"],
                    "medium": spec["medium"],
                    "action": actions.pop(0),
                }
            )

        index += 1

    return journey


# ============================================================
# MAIN ENDPOINT
# ============================================================

@simulator_bp.route(
    "/api/simulator/<int:visitor_id>",
    methods=["POST"],
)
def simulate(visitor_id: int):
    """
    Run a hypothetical journey scenario for one real customer.

    Example:

    POST /api/simulator/1150086

    {
        "views": 20,
        "carts": 3,
        "purchases": 0
    }
    """

    # --------------------------------------------------------
    # Customer
    # --------------------------------------------------------

    profile = _get_customer(
        visitor_id
    )

    if profile is None:
        return jsonify(
            {
                "error":
                    f"Customer {visitor_id} not found"
            }
        ), 404

    # --------------------------------------------------------
    # Request payload
    # --------------------------------------------------------

    payload = request.get_json(
        silent=True
    ) or {}

    # --------------------------------------------------------
    # Baseline
    # --------------------------------------------------------

    baseline_views = int(
        profile["total_views"]
    )

    baseline_carts = int(
        profile["total_addtocarts"]
    )

    baseline_purchases = int(
        profile["total_purchases"]
    )

    baseline_probability = float(
        profile["buy_probability"]
    )

    # --------------------------------------------------------
    # Scenario
    #
    # The scenario is expressed per channel. Totals sent by the
    # frontend are scenario totals for that channel; an empty
    # payload falls back to the customer's real baseline sitting
    # entirely on the web channel.
    # --------------------------------------------------------

    channels = _read_channels(
        payload,
        baseline_views,
        baseline_carts,
    )

    # The digital twin unifies every channel into one interaction
    # profile - this is what the model actually scores.
    scenario_views = sum(
        channel["views"]
        for channel in channels.values()
    )

    scenario_carts = sum(
        channel["carts"]
        for channel in channels.values()
    )

    scenario_purchases = _number(
        payload,
        "purchases",
        0,
    )

    # --------------------------------------------------------
    # XGBoost scenario features
    # --------------------------------------------------------

    bundle = _load_model_bundle()

    model = bundle["model"]

    feature_names = bundle[
        "feature_names"
    ]

    threshold = float(
        bundle["threshold"]
    )

    scenario_features, scenario_probability = _score_totals(
        model,
        feature_names,
        scenario_views,
        scenario_carts,
    )

    scenario_predicted_buyer = int(
        scenario_probability >= threshold
    )

    # --------------------------------------------------------
    # Per-channel attribution
    #
    # The trained model is channel-agnostic: it scores the
    # unified twin's interaction volume. So a channel's
    # contribution is measured by re-scoring the twin with that
    # channel's interactions removed - a real leave-one-channel-out
    # measurement against the actual model, not an assumed weight.
    # --------------------------------------------------------

    total_channel_events = sum(
        channel["views"] + channel["carts"]
        for channel in channels.values()
    )

    channel_payload = []

    for spec in CHANNELS:
        channel = channels[spec["key"]]

        channel_events = (
            channel["views"]
            + channel["carts"]
        )

        if channel_events > 0:
            _, probability_without = _score_totals(
                model,
                feature_names,
                scenario_views - channel["views"],
                scenario_carts - channel["carts"],
            )

            attribution_points = (
                scenario_probability
                - probability_without
            ) * 100.0
        else:
            probability_without = scenario_probability
            attribution_points = 0.0

        channel_payload.append(
            {
                "key": spec["key"],
                "label": spec["label"],
                "medium": spec["medium"],
                "description": spec["description"],
                "views": channel["views"],
                "carts": channel["carts"],
                "events": channel_events,
                "sharePct": round(
                    channel_events
                    / total_channel_events
                    * 100.0,
                    1,
                ) if total_channel_events > 0 else 0.0,
                "probabilityWithout": round(
                    probability_without,
                    4,
                ),
                "attributionPoints": round(
                    attribution_points,
                    2,
                ),
                "observed": spec["key"] == "web",
            }
        )

    digital_events = sum(
        entry["events"]
        for entry in channel_payload
        if entry["medium"] == "Digital"
    )

    physical_events = sum(
        entry["events"]
        for entry in channel_payload
        if entry["medium"] == "Physical"
    )

    channels_used = sum(
        1
        for entry in channel_payload
        if entry["events"] > 0
    )

    journey = _build_journey(channels)

    # --------------------------------------------------------
    # Baseline vs scenario delta
    # --------------------------------------------------------

    probability_delta = (
        scenario_probability
        - baseline_probability
    )

    probability_delta_points = (
        probability_delta * 100.0
    )

    # --------------------------------------------------------
    # Scenario strategy
    # --------------------------------------------------------

    strategy = _strategy_from_probability(
        scenario_probability,
        scenario_carts,
        scenario_views,
    )

    funnel_position = _scenario_state(
        scenario_views,
        scenario_carts,
        scenario_purchases,
    )

    # --------------------------------------------------------
    # Real recommender
    #
    # Recommendations are based on the real customer's
    # interaction history.
    # --------------------------------------------------------

    recommender = _get_recommender()

    recommendation_result = recommender.recommend(
        visitor_id,
        n=5,
    )

    recommendations = []

    for item in recommendation_result.get(
        "recommendations",
        [],
    ):
        source = item.get(
            "source",
            "popularity",
        )

        tag_map = {
            "collaborative": "Collaborative",
            "segment": "Segment",
            "popularity": "Popularity",
        }

        recommendations.append(
            {
                "itemId":
                    f"ITEM-{int(item['itemid'])}",
                "rank":
                    int(item["rank"]),
                "source":
                    source,
                "tag":
                    tag_map.get(
                        source,
                        source.capitalize(),
                    ),
            }
        )

    # --------------------------------------------------------
    # Scenario explanation
    # --------------------------------------------------------

    if probability_delta_points > 5:
        impact = "Strong positive impact"
    elif probability_delta_points > 0:
        impact = "Positive impact"
    elif probability_delta_points < -5:
        impact = "Strong negative impact"
    elif probability_delta_points < 0:
        impact = "Negative impact"
    else:
        impact = "Minimal impact"

    narrative = (
        f"Scenario changes move the customer's "
        f"predicted purchase probability from "
        f"{baseline_probability * 100:.2f}% to "
        f"{scenario_probability * 100:.2f}%. "
        f"This is a "
        f"{probability_delta_points:+.2f} percentage-point "
        f"change. "
        f"The resulting journey state is "
        f"{funnel_position.lower()}."
    )

    if channels_used > 1:
        narrative += (
            f" The journey spans {channels_used} channels "
            f"({digital_events} digital and "
            f"{physical_events} in-store interactions), "
            f"unified into a single twin before scoring."
        )

    # --------------------------------------------------------
    # Response
    # --------------------------------------------------------

    return jsonify(
        {
            "visitorId":
                f"C-{visitor_id}",

            "rawId":
                int(visitor_id),

            "segment":
                profile["customer_segment"],

            "behaviorType":
                profile["behavior_type"],

            "baseline": {
                "views":
                    baseline_views,
                "carts":
                    baseline_carts,
                "purchases":
                    baseline_purchases,
                "buyProbability":
                    round(
                        baseline_probability,
                        4,
                    ),
            },

            "scenario": {
                "views":
                    scenario_views,
                "carts":
                    scenario_carts,
                "purchases":
                    scenario_purchases,
                "features":
                    scenario_features.iloc[
                        0
                    ].to_dict(),
            },

            "prediction": {
                "buyProbability":
                    round(
                        scenario_probability,
                        4,
                    ),
                "predictedBuyer":
                    scenario_predicted_buyer,
                "threshold":
                    threshold,
            },

            "delta": {
                "probability":
                    round(
                        probability_delta,
                        4,
                    ),
                "percentagePoints":
                    round(
                        probability_delta_points,
                        2,
                    ),
                "impact":
                    impact,
            },

            "strategy":
                strategy,

            "funnelPosition":
                funnel_position,

            "channels":
                channel_payload,

            "omnichannel": {
                "channelsUsed":
                    channels_used,
                "isOmnichannel":
                    channels_used > 1,
                "totalEvents":
                    total_channel_events,
                "digitalEvents":
                    digital_events,
                "physicalEvents":
                    physical_events,
                "digitalSharePct":
                    round(
                        digital_events
                        / total_channel_events
                        * 100.0,
                        1,
                    ) if total_channel_events > 0 else 0.0,
                "physicalSharePct":
                    round(
                        physical_events
                        / total_channel_events
                        * 100.0,
                        1,
                    ) if total_channel_events > 0 else 0.0,
                "simulatedChannels":
                    ["app", "store"],
                "modelNote":
                    "The trained XGBoost V2 model is channel-agnostic: it scores the unified twin's total interaction volume. Each channel's contribution below is measured by re-scoring the twin with that channel's interactions removed.",
                "dataNote":
                    "RetailRocket is a web-only event dataset, so observed baseline activity is attributed to the Online Store channel. Mobile App and In-Store touchpoints are operator-simulated inputs.",
            },

            "journey":
                journey,

            "journeySimulated":
                True,

            "recommendations":
                recommendations,

            "narrative":
                narrative,

            "model": {
                "name":
                    "XGBoost V2",
                "type":
                    "Leakage-free behavioral prediction",
                "threshold":
                    threshold,
                "features":
                    feature_names,
            },

            "dataSource":
                "RetailRocket",

            "catalogNote":
                "RetailRocket provides anonymous item IDs only; product names, categories and prices are unavailable.",
        }
    )


# ============================================================
# MARKOV JOURNEY SIMULATION & COUNTERFACTUAL POLICY API
# ============================================================

@simulator_bp.route(
    "/api/simulator/<int:visitor_id>/journey/v2",
    methods=["POST"],
)
def simulate_journey_v2(visitor_id: int):
    """Run the data-trained sessionized first-order Markov journey engine."""
    payload = request.get_json(silent=True) or {}
    try:
        num_runs = int(payload.get("numRuns", payload.get("numSimulations", 100)))
        max_steps = int(payload.get("maxSteps", 15))
        seed = payload.get("seed")
        seed = int(seed) if seed is not None else None
        session_gap = int(payload.get("sessionGapSeconds", 1800))
        train_cutoff = str(payload.get("trainCutoff", "2015-09-01"))
        intervention = str(payload.get("intervention", "NONE")).upper()
        config = JourneyConfig(
            visitor_id=visitor_id,
            num_runs=num_runs,
            max_steps=max_steps,
            seed=seed,
            session_gap_seconds=session_gap,
            train_cutoff=train_cutoff,
            intervention=intervention,
        )
        return jsonify(run_monte_carlo(config))
    except (TypeError, ValueError) as exc:
        return jsonify({
            "error": str(exc),
            "code": "INVALID_SIMULATION_CONFIG",
        }), 400


@simulator_bp.route("/api/simulator/experiments", methods=["GET"])
def simulation_experiment_history():
    """Return the latest local experiment records for reproducibility."""
    limit = min(100, max(1, int(request.args.get("limit", 25))))
    records = []
    if EXPERIMENT_LOG.exists():
        with EXPERIMENT_LOG.open("r", encoding="utf-8") as handle:
            lines = handle.readlines()
        for line in reversed(lines[-limit:]):
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return jsonify({"count": len(records), "experiments": records})


@simulator_bp.route(
    "/api/simulator/<int:visitor_id>/journey",
    methods=["POST"],
)
@simulator_bp.route(
    "/api/simulator/journey/<int:visitor_id>",
    methods=["POST"],
)
def simulate_journey(visitor_id: int):
    """
    Run stochastic Markov journey simulation driven by customer Digital Twin state.
    Accepts:
        - numSimulations: int (default: 50, max: 500)
        - maxSteps: int (default: 15, max: 50)
        - intervention: str ('NONE', 'FREE_SHIPPING_NUDGE', 'DISCOUNT_10PCT', 'PERSONALIZED_RECOMMENDATION')
        - seed: int (optional)
    """
    payload = request.get_json(silent=True) or {}
    num_simulations = min(500, max(1, int(payload.get("numSimulations", 50))))
    max_steps = min(50, max(2, int(payload.get("maxSteps", 15))))
    intervention = str(payload.get("intervention", "NONE")).upper()
    seed = payload.get("seed")
    if seed is not None:
        try:
            seed = int(seed)
        except (ValueError, TypeError):
            seed = None

    try:
        result = MarkovJourneyEngine.simulate_monte_carlo(
            visitor_id=visitor_id,
            num_simulations=num_simulations,
            max_steps=max_steps,
            intervention=intervention,
            seed=seed,
        )
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@simulator_bp.route(
    "/api/simulator/<int:visitor_id>/interventions",
    methods=["GET"],
)
def compare_policies(visitor_id: int):
    """
    Return comparative counterfactual policy evaluation: Baseline vs Policy Interventions.
    """
    try:
        comparison = MarkovJourneyEngine.compare_interventions(visitor_id=visitor_id)
        return jsonify(comparison)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404



# ============================================================
# SAMPLE CUSTOMERS (presets for the Journey Simulator UI)
# ============================================================

_SEGMENT_ORDER = [
    "Power Buyer",
    "Buyer",
    "Engaged Browser",
    "Window Shopper",
    "Passive Visitor",
]


@lru_cache(maxsize=1)
def _sample_customers():
    """
    One representative real customer per segment — the median
    buy-probability row within each segment — so the UI can offer
    meaningful presets without hardcoding visitor IDs.
    """

    twins = load_twins()
    samples = []

    for segment in _SEGMENT_ORDER:
        subset = twins[twins["customer_segment"] == segment]

        if subset.empty:
            continue

        subset = subset.sort_values("buy_probability")
        row = subset.iloc[len(subset) // 2]

        samples.append(
            {
                "visitorId": f"C-{int(row.visitorid)}",
                "rawId": int(row.visitorid),
                "segment": segment,
                "buyProbability": round(float(row.buy_probability), 4),
                "views": int(row.total_views),
                "carts": int(row.total_addtocarts),
                "purchases": int(row.total_purchases),
            }
        )

    return samples


@simulator_bp.route("/api/simulator/samples", methods=["GET"])
def simulator_samples():
    """Return one representative real customer per segment for UI presets."""
    return jsonify({"samples": _sample_customers()})