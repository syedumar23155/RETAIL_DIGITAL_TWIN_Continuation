"""
Backend data layer.
"""
from backend.data.duckdb_engine import DuckDBEngine, get_db

__all__ = ["DuckDBEngine", "get_db"]
