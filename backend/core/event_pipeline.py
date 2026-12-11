"""
Omnichannel Event Processing Pipeline, Historical Replay Worker & Synthetic Generator.

Fulfills Phase 5 architecture:
- Unified Event Schema (OBSERVED, SYNTHETIC, DERIVED, SIMULATED)
- Historical RetailRocket Replay Worker (configurable 1x, 10x, 50x speed)
- Parametric Synthetic Omnichannel Generator (MOBILE_APP, PHYSICAL_STORE, POS)
- Common event processing gateway updating DigitalTwinStore S_t
- Server-Sent Events (SSE) broadcaster for frontend real-time updates
"""

from __future__ import annotations

import collections
import dataclasses
from dataclasses import dataclass, asdict, field
import json
import queue
import random
import threading
import time
from typing import Any, Dict, List, Optional, Generator

from backend.core.stateful_digital_twin import DigitalTwinStore, StatefulCustomerTwin
from backend.data.duckdb_engine import DuckDBEngine


# =====================================================================
# 1. UNIFIED OMNICHANNEL EVENT SCHEMA
# =====================================================================

@dataclass
class UnifiedEvent:
    eventId: str
    customerId: int
    sessionId: str
    timestamp: int  # epoch milliseconds
    channel: str    # WEB, MOBILE_APP, PHYSICAL_STORE
    eventType: str  # VIEW, CART_ADD, CART_REMOVE, SHELF_SCAN, POS_CHECKOUT, CHECKOUT, PURCHASE
    itemId: Optional[int] = None
    categoryId: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    provenance: str = "OBSERVED"  # OBSERVED, SYNTHETIC, DERIVED, SIMULATED

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_twin_dict(self) -> Dict[str, Any]:
        """Convert to format consumed by StatefulCustomerTwin.apply_event()."""
        channel_map = {
            "WEB": "web",
            "MOBILE_APP": "mobile",
            "PHYSICAL_STORE": "store",
        }
        event_map = {
            "VIEW": "view",
            "CART_ADD": "addtocart",
            "CART_REMOVE": "cart_remove",
            "SHELF_SCAN": "shelf_scan",
            "CHECKOUT": "checkout",
            "PURCHASE": "transaction",
            "POS_CHECKOUT": "pos_checkout",
        }
        return {
            "channel": channel_map.get(self.channel.upper(), self.channel.lower()),
            "event": event_map.get(self.eventType.upper(), self.eventType.lower()),
            "itemid": self.itemId or 0,
            "categoryid": str(self.categoryId or ""),
            "price": float(self.context.get("price", 49.99)),
            "timestamp": self.timestamp,
            "provenance": self.provenance,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UnifiedEvent":
        now_ms = int(time.time() * 1000)
        cid = int(data.get("customerId", data.get("visitorId", data.get("visitorid", 0))))
        return cls(
            eventId=str(data.get("eventId", f"evt_{cid}_{now_ms}_{random.randint(100, 999)}")),
            customerId=cid,
            sessionId=str(data.get("sessionId", f"sess_{cid}_{now_ms // 1800000}")),
            timestamp=int(data.get("timestamp", now_ms)),
            channel=str(data.get("channel", "WEB")).upper(),
            eventType=str(data.get("eventType", data.get("event", "VIEW"))).upper(),
            itemId=int(data["itemId"]) if data.get("itemId") is not None else (int(data["itemid"]) if data.get("itemid") is not None else None),
            categoryId=str(data["categoryId"]) if data.get("categoryId") is not None else (str(data["categoryid"]) if data.get("categoryid") is not None else None),
            context=dict(data.get("context", {})),
            provenance=str(data.get("provenance", "OBSERVED")).upper(),
        )


# =====================================================================
# 2. EVENT INGESTION GATEWAY & SSE BROADCASTER
# =====================================================================

class EventPipeline:
    _instance = None
    _lock = threading.Lock()

    def __init__(self, max_buffer_size: int = 200):
        self._buffer: collections.deque = collections.deque(maxlen=max_buffer_size)
        self._subscribers: List[queue.Queue] = []
        self._subscribers_lock = threading.Lock()
        self.total_processed: int = 0
        self.total_observed: int = 0
        self.total_synthetic: int = 0
        self.last_latency_ms: float = 0.0
        self._restore_from_sqlite(max_buffer_size)

    def _restore_from_sqlite(self, limit: int) -> None:
        try:
            from backend.data.sqlite_state_store import SQLiteStateStore
            store = SQLiteStateStore.get_instance()
            for item in store.load_recent_events(limit=limit):
                self._buffer.append(item)
            total, obs, syn = store.get_event_counts()
            self.total_processed = total
            self.total_observed = obs
            self.total_synthetic = syn
        except Exception:
            pass

    @classmethod
    def get_instance(cls) -> "EventPipeline":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def process_event(self, event: UnifiedEvent) -> Dict[str, Any]:
        """
        Unified ingestion path for both historical replay and synthetic events.
        Mutates the target customer's StatefulCustomerTwin S_t -> S_(t+1),
        records the event, and pushes an SSE update.
        """
        t0 = time.perf_counter()

        # 1. Look up / instantiate operational twin
        twin_store = DigitalTwinStore.get_instance()
        twin = twin_store.get_twin(event.customerId)

        twin_state = None
        if twin:
            # 2. State transition operator: S_(t+1) = U(S_t, e_t)
            twin.apply_event(event.to_twin_dict())
            twin_store.save_twin(twin)
            twin_state = {
                "visitorId": f"C-{twin.identity.customer_id}",
                "segment": twin.identity.customer_segment,
                "stage": twin.journey.current_stage,
                "buyProbability": round(twin.prediction.buy_probability, 4),
                "nextBestAction": twin.prediction.next_best_action,
                "cartCount": len(twin.session.cart_items),
                "cartValue": round(twin.session.cart_value, 2),
                "totalEvents": twin.memory.total_events,
            }

        latency_ms = (time.perf_counter() - t0) * 1000.0
        self.last_latency_ms = round(latency_ms, 3)

        # 3. Bookkeeping
        self.total_processed += 1
        if event.provenance == "SYNTHETIC":
            self.total_synthetic += 1
        else:
            self.total_observed += 1

        payload = {
            "event": event.to_dict(),
            "twinState": twin_state,
            "processingLatencyMs": self.last_latency_ms,
        }

        # 4. Record to ring buffer & durable SQLite event log
        self._buffer.append(payload)
        try:
            from backend.data.sqlite_state_store import SQLiteStateStore
            SQLiteStateStore.get_instance().append_event(payload)
        except Exception:
            pass

        # 5. Broadcast to all active SSE subscribers
        self._broadcast(payload)

        return payload

    def get_recent_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Return the most recent processed events from memory ring buffer."""
        items = list(self._buffer)
        return items[-limit:]

    def subscribe(self) -> queue.Queue:
        """Register a new SSE stream client."""
        q = queue.Queue(maxsize=100)
        with self._subscribers_lock:
            self._subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue):
        """Remove disconnected SSE stream client."""
        with self._subscribers_lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    def _broadcast(self, item: Dict[str, Any]):
        """Non-blocking broadcast to all connected SSE clients."""
        with self._subscribers_lock:
            for q in list(self._subscribers):
                try:
                    q.put_nowait(item)
                except queue.Full:
                    # Drop slow client if queue is backlogged
                    pass


# =====================================================================
# 3. HISTORICAL EVENT REPLAY WORKER
# =====================================================================

class HistoricalReplayWorker:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self.is_running: bool = False
        self.speed: float = 10.0  # 1x, 10x, 50x
        self.current_index: int = 0
        self.events_replayed: int = 0
        self.target_visitor_id: Optional[int] = None
        self.max_events: int = 100

    @classmethod
    def get_instance(cls) -> "HistoricalReplayWorker":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def start(
        self,
        visitor_id: Optional[int] = None,
        speed: float = 10.0,
        limit: int = 100,
    ) -> Dict[str, Any]:
        """Start the background historical event replay worker."""
        if self.is_running:
            return self.get_status()

        self.speed = max(0.5, float(speed))
        self.target_visitor_id = visitor_id
        self.max_events = limit
        self.events_replayed = 0
        self._stop_event.clear()
        self.is_running = True

        self._thread = threading.Thread(target=self._run_replay, daemon=True)
        self._thread.start()

        return self.get_status()

    def stop(self) -> Dict[str, Any]:
        """Stop the running background replay."""
        self._stop_event.set()
        self.is_running = False
        return self.get_status()

    def get_status(self) -> Dict[str, Any]:
        return {
            "isRunning": self.is_running,
            "speed": f"{self.speed}x",
            "eventsReplayed": self.events_replayed,
            "targetVisitorId": self.target_visitor_id,
            "maxEvents": self.max_events,
            "provenance": "OBSERVED (RetailRocket chronological replay)",
        }

    def _run_replay(self):
        eng = DuckDBEngine.get_instance()
        con = eng.get_connection(read_only=True)

        if self.target_visitor_id:
            query = """
                SELECT timestamp, visitorid, event, itemid
                FROM events
                WHERE visitorid = ?
                ORDER BY timestamp ASC
                LIMIT ?
            """
            params = [self.target_visitor_id, self.max_events]
        else:
            query = """
                SELECT timestamp, visitorid, event, itemid
                FROM events
                ORDER BY timestamp ASC
                LIMIT ?
            """
            params = [self.max_events]

        rows = con.execute(query, params).fetchall()
        con.close()

        pipeline = EventPipeline.get_instance()
        prev_ts = None

        for idx, (ts, vid, ev, itemid) in enumerate(rows):
            if self._stop_event.is_set():
                break

            # Rate-limiting sleep based on delta_t / speed
            if prev_ts is not None and self.speed > 0:
                delta_ms = max(0, ts - prev_ts)
                # Sleep between events, capped to 0.5s max to maintain fluid demo
                sleep_s = min(0.5, (delta_ms / 1000.0) / self.speed)
                if sleep_s > 0.001:
                    time.sleep(sleep_s)

            prev_ts = ts

            ev_type_map = {
                "view": "VIEW",
                "addtocart": "CART_ADD",
                "transaction": "PURCHASE",
            }

            event = UnifiedEvent(
                eventId=f"rr_{vid}_{ts}_{idx}",
                customerId=int(vid),
                sessionId=f"sess_{vid}_{ts // 1800000}",
                timestamp=int(ts),
                channel="WEB",
                eventType=ev_type_map.get(ev, "VIEW"),
                itemId=int(itemid) if itemid else None,
                context={
                    "device": "desktop_web",
                    "price": 49.99,
                    "locationId": None,
                    "dwellTimeSeconds": 25.0,
                },
                provenance="OBSERVED",
            )

            pipeline.process_event(event)
            self.events_replayed += 1

        self.is_running = False


# =====================================================================
# 4. PARAMETRIC SYNTHETIC OMNICHANNEL GENERATOR
# =====================================================================

class SyntheticOmnichannelGenerator:
    """
    Parametric synthetic generator for Mobile App and Physical Store touchpoints.
    Calibrated against observed RetailRocket customer segment tendencies.
    Provenance is strictly tagged as SYNTHETIC.
    """

    CHANNELS = ["MOBILE_APP", "PHYSICAL_STORE"]

    STORE_LOCATIONS = ["STORE_01_DOWNTOWN", "STORE_02_SUBURB", "STORE_03_MALL"]
    DEPARTMENTS = ["Apparel", "Electronics", "Home & Kitchen", "Accessories", "Footwear"]

    @classmethod
    def generate_event(
        cls,
        customer_id: int,
        channel: Optional[str] = None,
        event_type: Optional[str] = None,
        item_id: Optional[int] = None,
        price: Optional[float] = None,
    ) -> UnifiedEvent:
        """Generate a single calibrated synthetic omnichannel event."""
        now_ms = int(time.time() * 1000)

        # Retrieve customer twin segment for calibration
        twin_store = DigitalTwinStore.get_instance()
        twin = twin_store.get_twin(customer_id)
        segment = twin.identity.customer_segment if twin else "Engaged Browser"

        # 1. Channel selection
        if not channel:
            # Power Buyers and Buyers use Mobile + Physical Store more frequently
            weights = [0.60, 0.40] if segment in ["Power Buyer", "Buyer"] else [0.85, 0.15]
            channel = random.choices(cls.CHANNELS, weights=weights)[0]
        else:
            channel = channel.upper()

        # 2. Event type selection
        if not event_type:
            if channel == "PHYSICAL_STORE":
                # Store actions: shelf scan (50%), associate assist (25%), POS checkout (25%)
                et_choices = ["SHELF_SCAN", "VIEW", "CART_ADD", "POS_CHECKOUT"]
                et_weights = [0.45, 0.20, 0.20, 0.15]
                event_type = random.choices(et_choices, weights=et_weights)[0]
            else:
                # Mobile app actions: in-app view (50%), mobile cart add (30%), checkout (20%)
                et_choices = ["VIEW", "CART_ADD", "CHECKOUT", "PURCHASE"]
                et_weights = [0.55, 0.25, 0.10, 0.10]
                event_type = random.choices(et_choices, weights=et_weights)[0]
        else:
            event_type = event_type.upper()

        # 3. Item and price context
        item = item_id or random.randint(1000, 450000)
        item_price = price if price is not None else round(random.uniform(24.99, 179.99), 2)
        loc = random.choice(cls.STORE_LOCATIONS) if channel == "PHYSICAL_STORE" else None
        dept = random.choice(cls.DEPARTMENTS)

        context = {
            "device": "mobile_ios" if channel == "MOBILE_APP" else "store_kiosk_pos",
            "locationId": loc,
            "department": dept,
            "price": item_price,
            "dwellTimeSeconds": round(random.uniform(15.0, 180.0), 1),
            "network": "5g" if channel == "MOBILE_APP" else "store_wifi",
        }

        return UnifiedEvent(
            eventId=f"synth_{customer_id}_{now_ms}_{random.randint(100, 999)}",
            customerId=customer_id,
            sessionId=f"sess_synth_{customer_id}_{now_ms // 1800000}",
            timestamp=now_ms,
            channel=channel,
            eventType=event_type,
            itemId=item,
            categoryId=dept,
            context=context,
            provenance="SYNTHETIC",
        )

    @classmethod
    def generate_batch(
        cls,
        customer_id: int,
        count: int = 5,
        channel: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Generate and ingest a batch of synthetic events into the pipeline.
        Returns the list of ingested event results.
        """
        pipeline = EventPipeline.get_instance()
        results = []
        for _ in range(count):
            ev = cls.generate_event(customer_id=customer_id, channel=channel)
            res = pipeline.process_event(ev)
            results.append(res)
        return results
