"""
Flask entry point for the Retail Digital Twin API.

Run from the project root:
    python -m backend.app
"""

import json
import os
from pathlib import Path
import sys

# Windows consoles default to cp1252, which can't encode the emoji used in some
# pipeline log messages (e.g. the recommender's "\U0001f680"). Force UTF-8 so a
# stray print() during model training never crashes an API request.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from flask import Flask, jsonify, request
from flask_cors import CORS

from backend.api.overview import overview_bp
from backend.api.twin import twin_bp
from backend.api.prediction import prediction_bp
from backend.api.recommendations import recommendations_bp
from backend.api.simulator import simulator_bp
from backend.api.research import research_bp
from backend.api.cohort import cohort_bp
from backend.api.auth import auth_bp
from backend.api.auth import authenticate_request
from backend.api.events import events_bp

def create_app() -> Flask:
    """Create and configure the Flask application."""

    app = Flask(__name__)

    origins = [
        origin.strip().rstrip("/")
        for origin in os.environ.get(
            "CORS_ORIGINS",
            "http://localhost:5173,http://localhost:3000,http://localhost:8080,http://127.0.0.1:5173,http://127.0.0.1:3000,http://127.0.0.1:8080",
        ).split(",")
        if origin.strip()
    ]
    if "*" in origins:
        raise RuntimeError("CORS_ORIGINS must list explicit origins; wildcard origins are not allowed.")

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": origins,
                "allow_headers": ["Content-Type", "Authorization"],
            }
        },
    )

    @app.before_request
    def protect_api():
        # The health probe and credential exchange are intentionally public.
        # Everything else under /api, including reads and streaming, requires
        # a valid Authorization: Bearer token.
        if request.method == "OPTIONS":
            return None
        if request.path in {"/api/health", "/api/auth/login", "/api/openapi.json"}:
            return None
        if request.path.startswith("/api/"):
            return authenticate_request()
        return None

    # Register API blueprints
    app.register_blueprint(overview_bp)
    app.register_blueprint(twin_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(simulator_bp)
    app.register_blueprint(research_bp)
    app.register_blueprint(cohort_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(events_bp)

    @app.route("/api/health")
    def health():
        return {"status": "ok"}

    @app.route("/api/openapi.json")
    def openapi_spec():
        spec_path = Path(__file__).resolve().parent / "openapi.json"
        with spec_path.open("r", encoding="utf-8") as f:
            return jsonify(json.load(f))

    @app.errorhandler(400)
    def handle_bad_request(err):
        return jsonify({"error": str(err), "code": "BAD_REQUEST", "status": 400}), 400

    @app.errorhandler(404)
    def handle_not_found(err):
        return jsonify({"error": "Resource not found", "code": "NOT_FOUND", "status": 404}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        return jsonify({"error": "Method not allowed", "code": "METHOD_NOT_ALLOWED", "status": 405}), 405

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        return jsonify({"error": str(err), "code": "INTERNAL_ERROR", "status": 500}), 500

    if os.environ.get("SKIP_WARMUP", "0") != "1":
        warmup_models()

    return app


def warmup_models() -> None:
    """Pre-load DuckDB, XGBoost bundle, evaluation metrics, SQLite state store, and recommender."""
    try:
        from backend.data.duckdb_engine import DuckDBEngine
        from backend.data.sqlite_state_store import SQLiteStateStore
        from backend.models.bundle import load_bundle
        from backend.utils.evaluation_metrics_loader import load_evaluation_metrics
        from backend.core.recommender_cache import get_recommender
        from backend.core.event_pipeline import EventPipeline

        DuckDBEngine.get_instance()
        SQLiteStateStore.get_instance()
        load_bundle()
        load_evaluation_metrics()
        get_recommender()
        EventPipeline.get_instance()
    except Exception as exc:
        print(f"[warmup] Non-fatal warmup warning: {exc}")


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        debug=False,
        port=5000,
    )
