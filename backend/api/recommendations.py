"""
Retail Digital Twin — Recommendation Intelligence API

Exposes the real Module 4 Hybrid Recommendation Engine
to the frontend.

No product names or prices are fabricated because the
RetailRocket dataset only provides anonymous item IDs.
"""

from functools import lru_cache

from flask import Blueprint, jsonify

from backend.core.recommender_cache import get_recommender
from backend.core.stateful_digital_twin import DigitalTwinStore
from backend.utils.data_loader import load_twins


recommendations_bp = Blueprint("recommendations", __name__)


def _get_engine():
    """
    Return the pre-fitted cached HybridRecommender singleton.
    """
    return get_recommender()



@recommendations_bp.route(
    "/api/recommendations/<int:visitor_id>",
    methods=["GET"],
)
def get_recommendations(visitor_id: int):
    """
    Return real personalized recommendations for one customer,
    incorporating live Digital Twin state and explainable reasons.
    """

    twins = load_twins()

    row = twins[twins["visitorid"] == visitor_id]

    if row.empty:
        return jsonify(
            {
                "error": f"Customer {visitor_id} not found"
            }
        ), 404

    engine = _get_engine()

    # Retrieve live Digital Twin state if active
    store = DigitalTwinStore.get_instance()
    twin = store.get_twin(visitor_id)
    
    twin_ctx = None
    if twin:
        twin_ctx = {
            "segment": twin.identity.customer_segment,
            "buy_probability": twin.prediction.buy_probability,
            "stage": twin.journey.current_stage,
            "cart_items": twin.session.cart_items,
            "channel": twin.session.channel,
            "category_affinity": twin.memory.category_affinity,
            "price_sensitivity": twin.memory.price_sensitivity,
        }

    # Use context-aware recommendation if twin state is available, otherwise baseline recommend
    if twin_ctx:
        result = engine.recommend_with_context(
            visitor_id,
            n=10,
            twin_context=twin_ctx,
        )
    else:
        result = engine.recommend(
            visitor_id,
            n=10,
        )

    recommendations = [
        {
            "itemId": f"ITEM-{int(rec['itemid'])}",
            "rank": int(rec["rank"]),
            "source": rec["source"],
            "tag": rec["source"].capitalize(),
            "reason": rec.get("reason", f"Selected via {rec['source']} recommendation logic"),
        }
        for rec in result["recommendations"]
    ]

    return jsonify(
        {
            "visitorId": f"C-{visitor_id}",
            "rawId": int(visitor_id),
            "segment": result["segment"],
            "buyProbability": result["buy_probability"],
            "strategy": result["strategy"],
            "interactionCount": result["n_interactions"],
            "nextBestAction": twin.prediction.next_best_action if twin else "STANDARD_BROWSING",
            "nbaReason": getattr(twin.prediction, "nba_reason", "Standard customer browsing state") if twin else "Standard customer browsing state",
            "recommendations": recommendations,
            "provenance": "DERIVED",
            "dataSource": "RetailRocket",
            "catalogNote": (
                "RetailRocket provides anonymous item IDs only; "
                "product names, categories and prices are unavailable."
            ),
        }
    )