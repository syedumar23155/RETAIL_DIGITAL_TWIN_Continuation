"""
API endpoints for the Executive Command Center page.
Frontend consumer: src/routes/index.tsx (via src/hooks/use-overview.ts)

Powered by high-performance DuckDB analytical engine.
Zero multi-gigabyte in-memory DataFrame copying.
"""

from flask import Blueprint, jsonify
from backend.data.duckdb_engine import DuckDBEngine

overview_bp = Blueprint('overview', __name__)


@overview_bp.route('/api/overview', methods=['GET'])
def get_overview():
    """
    Return executive KPIs, daily activity, funnel, segments,
    score distributions, and trending items directly from DuckDB.
    """
    engine = DuckDBEngine.get_instance()
    data = engine.get_overview_data()
    return jsonify(data)