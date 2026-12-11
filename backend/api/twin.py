"""
API endpoint for the Digital Twin Explorer page.
Frontend consumer: src/routes/twin.tsx (via src/hooks/use-twin.ts)

Powered by high-performance DuckDB analytical engine.
"""
from flask import Blueprint, jsonify, request
from functools import lru_cache
import math

from backend.data.duckdb_engine import DuckDBEngine, get_db
from backend.core.recommender_cache import get_recommender
from backend.core.stateful_digital_twin import DigitalTwinStore
from backend.models.bundle import decision_threshold
from backend.utils.evaluation_metrics_loader import load_evaluation_metrics

twin_bp = Blueprint('twin', __name__)


def _get_global_feature_importance():
    """Load feature importance weights dynamically from evaluation_metrics.json."""
    eng_meta = load_evaluation_metrics().get("engagement_model", {})
    fi = eng_meta.get("feature_importance", [])
    return [{"feature": item["feature"], "weight": item["value"]} for item in fi]

FUNNEL_LABELS = {
    'AWARENESS': 'Awareness',
    'DISCOVERY': 'Discovery',
    'EVALUATION': 'Evaluation',
    'CONSIDERATION': 'Consideration',
    'INTENT': 'Cart Intent',
    'CHECKOUT': 'Checkout',
    'CONVERTED': 'Converted',
    'PURCHASE': 'Purchased',
    'CHURNED': 'Churned',
}

REASON_TEMPLATES = {
    'collaborative': "Frequently interacted with alongside items already in this customer's history (item co-occurrence).",
    'segment': "Popular among other customers in the same behavioral segment.",
    'popularity': "One of the most-purchased items across the entire RetailRocket catalog.",
}


def _percent(value: float) -> str:
    percentage = value * 100
    if percentage >= 10:
        return f"{percentage:.1f}%"
    if percentage >= 1:
        return f"{percentage:.2f}%"
    if percentage >= 0.1:
        return f"{percentage:.3f}%"
    return f"{percentage:.4f}%"


@lru_cache(maxsize=1)
def _population_reference():
    con = get_db()
    row = con.execute("""
        SELECT 
            AVG(CASE WHEN is_buyer THEN 1.0 ELSE 0.0 END) as buy_rate,
            MAX(total_views) as max_views,
            MAX(total_addtocarts) as max_carts,
            MAX(total_purchases) as max_purchases,
            MAX(engagement_score) as max_eng,
            COUNT(*) as pop
        FROM digital_twins
    """).fetchone()
    con.close()

    return {
        'buy_rate': float(row[0]),
        'max_views': float(row[1]),
        'max_carts': float(row[2]),
        'max_purchases': float(row[3]),
        'max_engagement': float(row[4]),
        'population': int(row[5]),
    }


def _get_activity_rank(total_events: int) -> int:
    con = get_db()
    rank = con.execute("SELECT COUNT(*) + 1 FROM digital_twins WHERE total_events > ?", [total_events]).fetchone()[0]
    con.close()
    return int(rank)


def _intensity(value: float, reference: float) -> float:
    if value <= 0 or reference <= 0:
        return 0.0
    scaled = 100.0 * math.log1p(value) / math.log1p(reference)
    return round(min(100.0, scaled), 1)


def _get_engine():
    return get_recommender()


@twin_bp.route('/api/twin/<int:visitor_id>', methods=['GET'])
def get_twin(visitor_id: int):
    eng = DuckDBEngine.get_instance()
    profile = eng.get_twin_profile(visitor_id)
    if profile is None:
        return jsonify({'error': f'Customer {visitor_id} not found'}), 404

    timeline, time_meta = eng.get_twin_timeline(visitor_id, limit=8)
    first_seen = time_meta['firstSeen']
    last_seen = time_meta['lastSeen']
    active_days = time_meta['activeDays']

    ref = _population_reference()
    activity_rank = _get_activity_rank(int(profile['total_events']))

    # Operational Stateful Digital Twin Store
    twin_store = DigitalTwinStore.get_instance()
    twin = twin_store.get_twin(visitor_id)

    total_views = int(twin.memory.total_views if twin else profile['total_views'])
    total_carts = int(twin.memory.total_carts if twin else profile['total_addtocarts'])
    total_purchases = int(twin.memory.total_purchases if twin else profile['total_purchases'])
    buy_prob = float(twin.prediction.buy_probability if twin else profile['buy_probability'])
    pred_buyer = int(twin.prediction.predicted_buyer if twin else profile['predicted_buyer'])
    funnel_stage = twin.journey.current_stage if twin else profile['funnel_position']
    eng_score = float(twin.memory.total_views + twin.memory.total_carts * 3 if twin else profile['engagement_score'])
    v2c_rate = (total_carts / total_views * 100.0) if total_views > 0 else 0.0

    radar = [
        {'trait': 'Engagement', 'value': _intensity(eng_score, ref['max_engagement'])},
        {'trait': 'Browsing Activity', 'value': _intensity(float(total_views), ref['max_views'])},
        {'trait': 'Cart Activity', 'value': _intensity(float(total_carts), ref['max_carts'])},
        {'trait': 'Purchase History', 'value': _intensity(float(total_purchases), ref['max_purchases'])},
        {'trait': 'Buy Intent', 'value': round(float(profile['purchase_intent_score']) * 100, 1)},
        {'trait': 'Conversion Rate', 'value': round(min(float(v2c_rate), 100), 1)},
    ]

    # Recommendations from Hybrid Recommender
    rec_engine = _get_engine()
    if twin:
        twin_ctx = {
            'segment': twin.identity.customer_segment,
            'buy_probability': buy_prob,
            'stage': funnel_stage,
            'cart_items': twin.session.cart_items,
            'channel': twin.session.channel,
            'category_affinity': twin.memory.category_affinity,
            'price_sensitivity': twin.memory.price_sensitivity,
        }
        rec_result = rec_engine.recommend_with_context(visitor_id, n=3, twin_context=twin_ctx)
    else:
        rec_result = rec_engine.recommend(visitor_id, n=3)

    recommendations = [
        {
            'itemId': f"ITEM-{int(r['itemid'])}",
            'source': r['source'],
            'tag': r['source'].capitalize(),
            'reason': r.get('reason') or REASON_TEMPLATES.get(r['source'], ''),
            'rank': r['rank'],
        }
        for r in rec_result['recommendations']
    ]

    narrative = (
        f"This customer added {total_carts} items to cart "
        f"across {total_views} product views "
        f"(cart addition is the single strongest signal in our model, "
        f"weighted 90% by the trained XGBoost classifier). "
        f"Combined, these push the predicted purchase probability to "
        f"{_percent(buy_prob)}"
    )

    return jsonify({
        'visitorId': f"C-{visitor_id}",
        'rawId': int(visitor_id),
        'segment': profile['customer_segment'],
        'clvTier': profile['clv_tier'],
        'behaviorType': profile['behavior_type'],
        'funnelPosition': FUNNEL_LABELS.get(funnel_stage, funnel_stage),
        'roiPotential': profile['roi_potential'],
        'engagementLevel': profile['engagement_level'],
        'firstSeen': first_seen,
        'lastSeen': last_seen,
        'activeDays': active_days,
        'totalViews': total_views,
        'totalAddToCarts': total_carts,
        'totalPurchases': total_purchases,
        'buyProbability': buy_prob,
        'predictedBuyer': pred_buyer,
        'decisionThreshold': decision_threshold(),
        'populationBuyRate': ref['buy_rate'],
        'engagementPercentile': round(float(profile['engagement_percentile']), 1),
        'activityRank': activity_rank,
        'population': ref['population'],
        'radar': radar,
        'timeline': timeline,
        'recommendations': recommendations,
        'featureImportance': _get_global_feature_importance(),
        'narrative': narrative,
        'state': twin.to_dict() if twin else None,
    })


@twin_bp.route('/api/twin/<int:visitor_id>/state', methods=['GET'])
def get_twin_state(visitor_id: int):
    """
    Return the live operational state vector S_t = <I, M, C, J, P> for one customer twin.
    """
    twin_store = DigitalTwinStore.get_instance()
    twin = twin_store.get_twin(visitor_id)
    if twin is None:
        return jsonify({'error': f'Customer {visitor_id} not found'}), 404

    return jsonify({
        'visitorId': f'C-{visitor_id}',
        'rawId': int(visitor_id),
        'state': twin.to_dict(),
    })


from backend.api.auth import require_admin


@twin_bp.route('/api/twin/<int:visitor_id>/event', methods=['POST'])
@twin_bp.route('/api/twin/<int:visitor_id>/events', methods=['POST'])
@require_admin
def apply_twin_event(visitor_id: int):
    """
    Apply an incoming omnichannel event to the stateful twin, mutating its state:
    S_(t+1) = U(S_t, e_t)
    """
    twin_store = DigitalTwinStore.get_instance()
    twin = twin_store.get_twin(visitor_id)
    if twin is None:
        return jsonify({'error': f'Customer {visitor_id} not found'}), 404

    event_payload = request.get_json(silent=True) or {}
    twin.apply_event(event_payload)
    twin_store.save_twin(twin)

    return jsonify({
        'status': 'success',
        'visitorId': f'C-{visitor_id}',
        'rawId': int(visitor_id),
        'appliedEvent': event_payload,
        'state': twin.to_dict(),
    })


@twin_bp.route('/api/twin/<int:visitor_id>/reset', methods=['POST'])
@require_admin
def reset_twin_state(visitor_id: int):
    """
    Reset a customer twin back to their empirical ground-truth baseline state.
    """
    twin_store = DigitalTwinStore.get_instance()
    twin = twin_store.reset_twin(visitor_id)
    if twin is None:
        return jsonify({'error': f'Customer {visitor_id} not found'}), 404

    return jsonify({
        'status': 'reset',
        'visitorId': f'C-{visitor_id}',
        'rawId': int(visitor_id),
        'state': twin.to_dict(),
    })