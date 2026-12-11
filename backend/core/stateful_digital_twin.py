"""
Stateful Customer Digital Twin Core (S_t) & Dynamic Mutation Engine.

Represents a living, stateful virtual customer agent capable of receiving
omnichannel events (Web, Mobile, Physical Store) and evolving its state vector
through the transition operator: S_(t+1) = U(S_t, e_t).

Mathematical Formulation:
    S_t = < I, M, C, J, P >
    - I: Identity & Segment
    - M: Behavioral Memory & Category Affinity Vectors
    - C: Session Context, Cart Basket & Fatigue
    - J: Probabilistic Journey State (Awareness -> Intent -> Checkout -> Converted/Churned)
    - P: Real-Time Propensity & Next-Best-Action (NBA) Policy
"""

from __future__ import annotations
import math
import time
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any

import pandas as pd

from backend.data.duckdb_engine import DuckDBEngine
from backend.models.calibration import calibrate
from backend.models.bundle import load_bundle


# Canonical Journey States
JOURNEY_STATES = [
    "AWARENESS",
    "DISCOVERY",
    "EVALUATION",
    "INTENT",
    "CHECKOUT",
    "CONVERTED",
    "CHURNED",
]

# Next Best Action Policies
NBA_POLICIES = [
    "SHOW_POPULAR_DISCOVERY",
    "RECOMMEND_CATEGORY_AFFINITY",
    "URGENCY_LOW_STOCK_BADGE",
    "OFFER_10PCT_EXIT_COUPON",
    "FREE_SHIPPING_NUDGE",
    "ASSIST_POS_CHECKOUT",
    "REENGAGE_EMAIL_CART",
    "STANDARD_BROWSING",
]


@dataclass
class IdentityProfile:
    customer_id: int
    customer_segment: str          # Power Buyer / Buyer / Engaged Browser / Window Shopper / Passive Visitor
    clv_tier: str                  # PREMIUM / HIGH / MEDIUM / LOW
    behavior_type: str             # LOYAL / RESEARCHER / IMPULSE / EXPLORER / CASUAL
    engagement_level: str          # POWER / HIGH / MEDIUM / LOW


@dataclass
class BehavioralMemory:
    total_views: int = 0
    total_carts: int = 0
    total_purchases: int = 0
    total_events: int = 0
    channel_distribution: Dict[str, int] = field(default_factory=lambda: {"web": 0, "mobile": 0, "store": 0})
    category_affinity: Dict[str, float] = field(default_factory=dict)   # category_id -> weight (0.0 to 1.0)
    price_sensitivity: float = 0.50                                      # 0.0 (unconscious) to 1.0 (bargain hunter)
    total_spend_estimate: float = 0.0


@dataclass
class ActiveSessionContext:
    session_id: str
    channel: str                                         # web / mobile / store
    start_timestamp: int
    last_timestamp: int
    dwell_time_seconds: float = 0.0
    cart_items: List[int] = field(default_factory=list)  # active items in basket
    cart_value: float = 0.0
    session_event_count: int = 0
    fatigue_score: float = 0.0                           # 0.0 to 1.0 (inactivity or high browsing without action)


@dataclass
class JourneyState:
    current_stage: str = "AWARENESS"                     # One of JOURNEY_STATES
    step_number: int = 0
    churn_risk: float = 0.05                             # 0.0 to 1.0
    stage_history: List[str] = field(default_factory=list)


@dataclass
class PredictiveState:
    buy_probability: float = 0.0083
    predicted_buyer: int = 0
    next_best_action: str = "STANDARD_BROWSING"
    nba_reason: str = "Default browsing state without active intent signals"
    confidence_score: float = 0.50
    recommended_items: List[int] = field(default_factory=list)


class StatefulCustomerTwin:
    """
    A living Customer Digital Twin maintaining full state S_t.
    """

    def __init__(
        self,
        identity: IdentityProfile,
        memory: BehavioralMemory,
        session: ActiveSessionContext,
        journey: JourneyState,
        prediction: PredictiveState,
    ):
        self.identity = identity
        self.memory = memory
        self.session = session
        self.journey = journey
        self.prediction = prediction
        self.history_events: List[Dict[str, Any]] = []

    @classmethod
    def from_baseline(cls, visitor_id: int) -> Optional["StatefulCustomerTwin"]:
        """Construct a stateful twin initialized from DuckDB ground truth baseline."""
        eng = DuckDBEngine.get_instance()
        profile = eng.get_twin_profile(visitor_id)
        if not profile:
            return None

        # Identity
        identity = IdentityProfile(
            customer_id=visitor_id,
            customer_segment=profile["customer_segment"],
            clv_tier=profile["clv_tier"],
            behavior_type=profile["behavior_type"],
            engagement_level=profile["engagement_level"],
        )

        # Memory
        views = int(profile["total_views"])
        carts = int(profile["total_addtocarts"])
        purchases = int(profile["total_purchases"])
        total_ev = int(profile["total_events"])

        memory = BehavioralMemory(
            total_views=views,
            total_carts=carts,
            total_purchases=purchases,
            total_events=total_ev,
            channel_distribution={"web": total_ev, "mobile": 0, "store": 0},
            category_affinity={},
            price_sensitivity=0.45 if profile["clv_tier"] in ["HIGH", "PREMIUM"] else 0.70,
            total_spend_estimate=purchases * 85.0,
        )

        now_ms = int(time.time() * 1000)
        session = ActiveSessionContext(
            session_id=f"sess_{visitor_id}_{now_ms}",
            channel="web",
            start_timestamp=now_ms,
            last_timestamp=now_ms,
            dwell_time_seconds=0.0,
            cart_items=[],
            cart_value=0.0,
            session_event_count=0,
            fatigue_score=0.0,
        )

        funnel_pos = profile.get("funnel_position", "AWARENESS")
        stage_map = {
            "PURCHASE": "CONVERTED",
            "INTENT": "INTENT",
            "CONSIDERATION": "EVALUATION",
            "AWARENESS": "AWARENESS",
        }
        init_stage = stage_map.get(funnel_pos, "AWARENESS")

        journey = JourneyState(
            current_stage=init_stage,
            step_number=0,
            churn_risk=0.10 if purchases > 0 else 0.40,
            stage_history=[init_stage],
        )

        prediction = PredictiveState(
            buy_probability=float(profile["buy_probability"]),
            predicted_buyer=int(profile["predicted_buyer"]),
            next_best_action="STANDARD_BROWSING",
            confidence_score=0.85,
            recommended_items=[],
        )

        twin = cls(identity, memory, session, journey, prediction)
        return twin

    def apply_event(self, event: Dict[str, Any]) -> "StatefulCustomerTwin":
        """
        Transition Operator: S_(t+1) = U(S_t, e_t).
        Accepts any omnichannel event and mutates internal state vector.
        """
        channel = str(event.get("channel", "web")).lower()
        event_type = str(event.get("event", event.get("eventType", "view"))).lower()
        item_id = int(event.get("itemid", event.get("itemId", 0)))
        category_id = str(event.get("categoryid", event.get("categoryId", "")))
        price = float(event.get("price", 49.99))
        timestamp = int(event.get("timestamp", time.time() * 1000))
        provenance = str(event.get("provenance", "DERIVED"))

        # 1. Update Session Context
        self.session.session_event_count += 1
        time_diff_sec = max(0.0, (timestamp - self.session.last_timestamp) / 1000.0)
        self.session.dwell_time_seconds += min(300.0, time_diff_sec)
        self.session.last_timestamp = timestamp
        self.session.channel = channel

        # Fatigue scoring: high browsing without cart increases fatigue
        if event_type == "view":
            self.session.fatigue_score = min(1.0, self.session.fatigue_score + 0.05)
        elif event_type in ["addtocart", "cart_add"]:
            self.session.fatigue_score = max(0.0, self.session.fatigue_score - 0.20)

        # 2. Update Behavioral Memory
        self.memory.total_events += 1
        self.memory.channel_distribution[channel] = self.memory.channel_distribution.get(channel, 0) + 1

        if event_type in ["view", "shelf_scan"]:
            self.memory.total_views += 1
        elif event_type in ["addtocart", "cart_add"]:
            self.memory.total_carts += 1
            if item_id > 0 and item_id not in self.session.cart_items:
                self.session.cart_items.append(item_id)
                self.session.cart_value += price
        elif event_type in ["cart_remove", "removefromcart"]:
            if item_id in self.session.cart_items:
                self.session.cart_items.remove(item_id)
                self.session.cart_value = max(0.0, self.session.cart_value - price)
        elif event_type in ["transaction", "purchase", "pos_checkout"]:
            self.memory.total_purchases += 1
            self.memory.total_spend_estimate += max(price, self.session.cart_value or price)
            self.session.cart_items.clear()
            self.session.cart_value = 0.0

        # Category Affinity with exponential recency decay (alpha = 0.85)
        if category_id:
            alpha = 0.85
            for cat in list(self.memory.category_affinity.keys()):
                self.memory.category_affinity[cat] *= alpha
            self.memory.category_affinity[category_id] = self.memory.category_affinity.get(category_id, 0.0) + (1.0 - alpha)

        # 3. Journey State Transition (Deterministic Micro-State Rules)
        old_stage = self.journey.current_stage
        self.journey.step_number += 1

        if event_type in ["transaction", "purchase", "pos_checkout"]:
            new_stage = "CONVERTED"
            self.journey.churn_risk = 0.02
        elif event_type in ["checkout_step", "checkout"]:
            new_stage = "CHECKOUT"
            self.journey.churn_risk = 0.25
        elif event_type in ["addtocart", "cart_add"]:
            new_stage = "INTENT"
            self.journey.churn_risk = 0.20
        elif self.session.session_event_count > 3:
            new_stage = "EVALUATION"
            self.journey.churn_risk = 0.35
        elif self.session.session_event_count > 1:
            new_stage = "DISCOVERY"
            self.journey.churn_risk = 0.50
        else:
            new_stage = "AWARENESS"
            self.journey.churn_risk = 0.65

        self.journey.current_stage = new_stage
        self.journey.stage_history.append(new_stage)

        # 4. Re-calculate Real-Time Purchase Propensity (Calibrated XGBoost Model)
        self._recompute_propensity()

        # 5. Next-Best-Action Policy Evaluation
        self._evaluate_nba_policy()

        # 6. Append to Event History
        self.history_events.append({
            "step": self.journey.step_number,
            "timestamp": timestamp,
            "channel": channel,
            "eventType": event_type,
            "itemId": item_id,
            "stage": new_stage,
            "propensity": round(self.prediction.buy_probability, 4),
            "provenance": provenance,
        })

        return self

    def _recompute_propensity(self):
        """Scoring update using the trained leakage-free XGBoost V2 model bundle."""
        try:
            bundle = load_bundle()
            model = bundle["model"]
            threshold = float(bundle["threshold"])
            weight = float(bundle["scale_pos_weight"])
            feature_names = bundle["feature_names"]

            views = self.memory.total_views
            carts = self.memory.total_carts
            view_to_cart_rate = (carts / views * 100.0) if views > 0 else 0.0
            cart_rate_flag = int(carts > 0)
            engagement_score = views + carts * 3
            total_events = views + carts
            activity_ratio = carts / (views + 1)
            engagement_percentile = min(99.9, math.log1p(engagement_score) / math.log1p(11431) * 100)

            feats = pd.DataFrame([{
                "total_views": views,
                "total_addtocarts": carts,
                "view_to_cart_rate": round(view_to_cart_rate, 2),
                "cart_rate_flag": cart_rate_flag,
                "engagement_score_clean": engagement_score,
                "total_events_clean": total_events,
                "activity_ratio": round(activity_ratio, 4),
                "engagement_percentile_clean": round(engagement_percentile, 1),
            }])

            raw_prob = float(model.predict_proba(feats[feature_names])[0, 1])
            calibrated_prob = calibrate(raw_prob, weight)

            self.prediction.buy_probability = float(calibrated_prob)
            self.prediction.predicted_buyer = int(calibrated_prob >= threshold)
        except Exception:
            # Fallback heuristic if bundle unavailable in context
            carts = self.memory.total_carts
            self.prediction.buy_probability = min(0.95, 0.0083 + carts * 0.15)
            self.prediction.predicted_buyer = int(carts > 0)

    def _evaluate_nba_policy(self):
        """Prescriptive Engine: determine optimal intervention and explainable reason given current S_t."""
        stage = self.journey.current_stage
        carts = len(self.session.cart_items)
        fatigue = self.session.fatigue_score
        prob = self.prediction.buy_probability
        channel = self.session.channel.upper()
        affinities = self.memory.category_affinity

        if stage == "CHECKOUT":
            if channel in ["STORE", "POS"]:
                self.prediction.next_best_action = "ASSIST_POS_CHECKOUT"
                self.prediction.nba_reason = "Customer reached store checkout line; provide POS cashier assistance"
            else:
                self.prediction.next_best_action = "ASSIST_POS_CHECKOUT"
                self.prediction.nba_reason = "Customer initiated checkout flow; offer expedited 1-click payment assistance"
        elif stage == "INTENT" and carts > 0:
            if self.identity.clv_tier in ["HIGH", "PREMIUM"]:
                self.prediction.next_best_action = "FREE_SHIPPING_NUDGE"
                self.prediction.nba_reason = f"High CLV customer ({self.identity.clv_tier}) with {carts} active cart items; offer free expedited shipping nudge"
            elif self.memory.price_sensitivity >= 0.60:
                self.prediction.next_best_action = "OFFER_10PCT_EXIT_COUPON"
                self.prediction.nba_reason = f"Price-sensitive customer ({self.memory.price_sensitivity:.2f}) with {carts} cart items; present 10% conversion incentive"
            else:
                self.prediction.next_best_action = "FREE_SHIPPING_NUDGE"
                self.prediction.nba_reason = f"Active cart detected ({carts} items); nudge towards order completion"
        elif stage == "EVALUATION":
            if fatigue > 0.60:
                self.prediction.next_best_action = "URGENCY_LOW_STOCK_BADGE"
                self.prediction.nba_reason = f"High browsing fatigue detected ({fatigue:.2f}) without cart addition; surface low-stock urgency badge"
            elif affinities:
                top_cat = max(affinities.items(), key=lambda x: x[1])[0]
                self.prediction.next_best_action = "RECOMMEND_CATEGORY_AFFINITY"
                self.prediction.nba_reason = f"Customer shows repeated affinity for Category {top_cat}; recommend top items in that category"
            else:
                self.prediction.next_best_action = "RECOMMEND_CATEGORY_AFFINITY"
                self.prediction.nba_reason = "Customer actively evaluating options; recommend category affinity matches"
        elif stage == "DISCOVERY":
            self.prediction.next_best_action = "SHOW_POPULAR_DISCOVERY"
            self.prediction.nba_reason = "Early discovery stage; showcase catalog-wide trending items to stimulate interest"
        elif stage == "CONVERTED":
            self.prediction.next_best_action = "STANDARD_BROWSING"
            self.prediction.nba_reason = "Customer recently completed purchase; allow standard post-purchase exploration"
        else:
            self.prediction.next_best_action = "STANDARD_BROWSING"
            self.prediction.nba_reason = f"Customer in {stage} stage; standard non-intrusive browsing recommended"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StatefulCustomerTwin":
        """Restore a StatefulCustomerTwin from a serialized state dict."""
        twin = cls(
            identity=IdentityProfile(**data["identity"]),
            memory=BehavioralMemory(**data["memory"]),
            session=ActiveSessionContext(**data["session"]),
            journey=JourneyState(**data["journey"]),
            prediction=PredictiveState(**data["prediction"]),
        )
        twin.history_events = list(data.get("eventHistory", []))
        return twin

    def to_dict(self) -> Dict[str, Any]:
        """Serialize full state vector S_t for API endpoints."""
        return {
            "identity": asdict(self.identity),
            "memory": asdict(self.memory),
            "session": asdict(self.session),
            "journey": asdict(self.journey),
            "prediction": asdict(self.prediction),
            "eventHistory": self.history_events[-15:],  # last 15 steps
        }


# ============================================================
# Operational Twin Store (In-Memory Cache + SQLite Persistence)
# ============================================================

class DigitalTwinStore:
    """
    Singleton cache holding stateful customer twins in memory,
    backed by SQLite (`twin_state.db`) for durability across restarts.
    """
    _instance = None
    _cache: Dict[int, StatefulCustomerTwin] = {}

    @classmethod
    def get_instance(cls) -> "DigitalTwinStore":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_twin(self, customer_id: int) -> Optional[StatefulCustomerTwin]:
        if customer_id not in self._cache:
            from backend.data.sqlite_state_store import SQLiteStateStore
            saved = SQLiteStateStore.get_instance().load_twin_state(customer_id)
            if saved:
                self._cache[customer_id] = StatefulCustomerTwin.from_dict(saved)
            else:
                twin = StatefulCustomerTwin.from_baseline(customer_id)
                if twin:
                    self._cache[customer_id] = twin
        return self._cache.get(customer_id)

    def save_twin(self, twin: StatefulCustomerTwin) -> None:
        from backend.data.sqlite_state_store import SQLiteStateStore
        self._cache[twin.identity.customer_id] = twin
        SQLiteStateStore.get_instance().save_twin_state(twin.identity.customer_id, twin.to_dict())

    def reset_twin(self, customer_id: int) -> Optional[StatefulCustomerTwin]:
        from backend.data.sqlite_state_store import SQLiteStateStore
        SQLiteStateStore.get_instance().delete_twin_state(customer_id)
        twin = StatefulCustomerTwin.from_baseline(customer_id)
        if twin:
            self._cache[customer_id] = twin
        return twin
