"""
Omnichannel Event Processing & Streaming API.

Endpoints:
- POST /api/events/ingest: Ingest arbitrary event through unified pipeline
- GET  /api/events/recent: Inspect recent events from memory ring buffer
- GET  /api/stream/events: Server-Sent Events (SSE) real-time streaming endpoint
- POST /api/replay/start: Start background historical RetailRocket event replay
- POST /api/replay/stop: Stop running replay
- GET  /api/replay/status: Inspect replay worker status
- POST /api/events/synthetic: Generate calibrated synthetic mobile/store/POS events
"""

from __future__ import annotations

import json
import queue
import time
from typing import Generator

from flask import Blueprint, Response, jsonify, request, stream_with_context

from backend.core.event_pipeline import (
    EventPipeline,
    HistoricalReplayWorker,
    SyntheticOmnichannelGenerator,
    UnifiedEvent,
)
from backend.api.auth import require_admin

events_bp = Blueprint("events", __name__)


# ---------------------------------------------------------------------
# 1. Event Ingestion Gateway
# ---------------------------------------------------------------------

@events_bp.route("/api/events/ingest", methods=["POST"])
@require_admin
def ingest_event():
    """
    Ingest an omnichannel event conforming to the Unified Event Schema.
    Mutates target Digital Twin state and broadcasts via SSE.
    """
    payload = request.get_json(silent=True) or {}
    if not payload:
        return jsonify({"error": "Empty or invalid JSON payload"}), 400

    try:
        event = UnifiedEvent.from_dict(payload)
        pipeline = EventPipeline.get_instance()
        result = pipeline.process_event(event)
        return jsonify({
            "status": "success",
            "eventId": event.eventId,
            "customerId": event.customerId,
            "event": event.to_dict(),
            "result": result,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------------------------------------
# 2. Recent Events Activity Buffer
# ---------------------------------------------------------------------

@events_bp.route("/api/events/recent", methods=["GET"])
def get_recent_events():
    """Return recent events from the in-memory ring buffer with provenance metadata."""
    try:
        limit = min(200, max(1, int(request.args.get("limit", 50))))
    except (ValueError, TypeError):
        limit = 50

    pipeline = EventPipeline.get_instance()
    events = pipeline.get_recent_events(limit=limit)

    return jsonify({
        "count": len(events),
        "totalProcessed": pipeline.total_processed,
        "totalObserved": pipeline.total_observed,
        "totalSynthetic": pipeline.total_synthetic,
        "lastLatencyMs": pipeline.last_latency_ms,
        "events": events,
        "provenance": {
            "observedEvents": "RetailRocket historical replay",
            "syntheticEvents": "Calibrated parametric generator (Mobile/Store/POS)",
        },
    })


# ---------------------------------------------------------------------
# 3. Server-Sent Events (SSE) Stream
# ---------------------------------------------------------------------

@events_bp.route("/api/stream/events", methods=["GET"])
def stream_events():
    """
    Server-Sent Events (SSE) endpoint pushing real-time events and twin state updates.
    """
    pipeline = EventPipeline.get_instance()
    client_queue = pipeline.subscribe()

    def event_stream() -> Generator[str, None, None]:
        # Send initial connected heartbeat
        yield f"data: {json.dumps({'type': 'CONNECTED', 'timestamp': int(time.time()*1000)})}\n\n"
        try:
            while True:
                try:
                    # Timeout after 15s to send keepalive comment
                    item = client_queue.get(timeout=15.0)
                    yield f"data: {json.dumps(item)}\n\n"
                except queue.Empty:
                    yield ": keepalive\n\n"
        finally:
            pipeline.unsubscribe(client_queue)

    return Response(
        stream_with_context(event_stream()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


# ---------------------------------------------------------------------
# 4. Historical Event Replay Controls
# ---------------------------------------------------------------------

@events_bp.route("/api/replay/start", methods=["POST"])
@require_admin
def start_replay():
    """Start historical RetailRocket chronological event replay."""
    payload = request.get_json(silent=True) or {}
    visitor_id = payload.get("visitorId", payload.get("visitorid"))
    if visitor_id is not None:
        try:
            visitor_id = int(visitor_id)
        except (ValueError, TypeError):
            visitor_id = None

    speed = float(payload.get("speed", 10.0))
    limit = min(500, max(1, int(payload.get("limit", 100))))

    worker = HistoricalReplayWorker.get_instance()
    status = worker.start(visitor_id=visitor_id, speed=speed, limit=limit)
    return jsonify(status)


@events_bp.route("/api/replay/stop", methods=["POST"])
@require_admin
def stop_replay():
    """Stop the historical replay worker."""
    worker = HistoricalReplayWorker.get_instance()
    status = worker.stop()
    return jsonify(status)


@events_bp.route("/api/replay/status", methods=["GET"])
def replay_status():
    """Inspect the status of the replay worker."""
    worker = HistoricalReplayWorker.get_instance()
    return jsonify(worker.get_status())


# ---------------------------------------------------------------------
# 5. Synthetic Omnichannel Event Generator
# ---------------------------------------------------------------------

@events_bp.route("/api/events/synthetic", methods=["POST"])
@require_admin
def generate_synthetic_events():
    """
    Generate and ingest calibrated synthetic events for Mobile App or Physical Store.
    """
    payload = request.get_json(silent=True) or {}
    cid = int(payload.get("customerId", payload.get("visitorId", 1150086)))
    count = min(50, max(1, int(payload.get("count", 5))))
    channel = payload.get("channel")  # MOBILE_APP or PHYSICAL_STORE or None

    results = SyntheticOmnichannelGenerator.generate_batch(
        customer_id=cid,
        count=count,
        channel=channel,
    )

    return jsonify({
        "status": "success",
        "customerId": cid,
        "count": len(results),
        "provenance": "SYNTHETIC",
        "results": results,
    })
