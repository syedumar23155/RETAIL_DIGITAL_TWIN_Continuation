"""
High-Performance DuckDB Embedded Analytical Engine.

Replaces multi-gigabyte in-memory Pandas caching with sub-millisecond
vectorized SQL execution on indexed tables.

Tables:
- events: 2.75M rows with visitorid index and parsed dates
- digital_twins: 1.41M customer twin profiles with visitorid index
- category_tree: product taxonomy (categoryid, parentid)
- daily_activity_summary: precomputed daily activity aggregations
"""

import math
from pathlib import Path
from functools import lru_cache
import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATASETS_DIR = ROOT / "datasets"
PROCESSED_DIR = DATASETS_DIR / "processed"
RAW_DIR = DATASETS_DIR / "raw"
DB_PATH = PROCESSED_DIR / "retail_analytics.duckdb"

EVENTS_CSV = RAW_DIR / "events.csv"
TWINS_CSV = PROCESSED_DIR / "digital_twins_with_predictions_v2.csv"
CATEGORY_CSV = RAW_DIR / "category_tree.csv"

SEGMENT_ORDER = ["Power Buyer", "Buyer", "Engaged Browser", "Window Shopper", "Passive Visitor"]
CLV_ORDER = ["PREMIUM", "HIGH", "MEDIUM", "LOW"]
BEHAVIOR_ORDER = ["LOYAL", "RESEARCHER", "IMPULSE", "EXPLORER", "CASUAL"]

SEGMENT_COLORS = {
    "Power Buyer": "var(--emerald)",
    "Buyer": "var(--primary)",
    "Engaged Browser": "var(--violet)",
    "Window Shopper": "var(--amber)",
    "Passive Visitor": "var(--rose)",
}


class DuckDBEngine:
    _instance = None

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        self.ensure_initialized()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DuckDBEngine()
        return cls._instance

    def get_connection(self, read_only: bool = True):
        return duckdb.connect(database=str(self.db_path), read_only=read_only)

    def ensure_initialized(self):
        """Create the DuckDB tables and indices if database doesn't exist or is empty."""
        if not self.db_path.exists() or self.db_path.stat().st_size == 0:
            self.build_database()
        else:
            con = self.get_connection(read_only=True)
            tables = [r[0] for r in con.execute("SHOW TABLES").fetchall()]
            con.close()
            if "events" not in tables or "digital_twins" not in tables:
                self.build_database()

    def build_database(self):
        """Build database from raw/processed CSVs with indexes and precomputations."""
        print(f"Building DuckDB database at {self.db_path}...")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        con = duckdb.connect(database=str(self.db_path), read_only=False)

        # 1. Events Table
        print("  - Loading events table...")
        con.execute(f"""
            CREATE OR REPLACE TABLE events AS
            SELECT 
                timestamp::BIGINT AS timestamp,
                epoch_ms(timestamp::BIGINT) AS datetime,
                epoch_ms(timestamp::BIGINT)::DATE AS date,
                visitorid::BIGINT AS visitorid,
                event::VARCHAR AS event,
                itemid::BIGINT AS itemid,
                transactionid::DOUBLE AS transactionid
            FROM read_csv_auto('{EVENTS_CSV.as_posix()}', header=True)
        """)
        con.execute("CREATE INDEX IF NOT EXISTS idx_events_visitorid ON events (visitorid)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_events_date ON events (date)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_events_event ON events (event)")

        # 2. Digital Twins Table
        print("  - Loading digital_twins table...")
        con.execute(f"""
            CREATE OR REPLACE TABLE digital_twins AS
            SELECT 
                visitorid::BIGINT AS visitorid,
                total_addtocarts::BIGINT AS total_addtocarts,
                total_purchases::BIGINT AS total_purchases,
                total_views::BIGINT AS total_views,
                engagement_score::DOUBLE AS engagement_score,
                total_events::BIGINT AS total_events,
                view_to_cart_rate::DOUBLE AS view_to_cart_rate,
                cart_to_purchase_rate::DOUBLE AS cart_to_purchase_rate,
                view_to_purchase_rate::DOUBLE AS view_to_purchase_rate,
                is_buyer::BOOLEAN AS is_buyer,
                is_high_value::BOOLEAN AS is_high_value,
                engagement_percentile::DOUBLE AS engagement_percentile,
                purchase_percentile::DOUBLE AS purchase_percentile,
                engagement_level::VARCHAR AS engagement_level,
                customer_segment::VARCHAR AS customer_segment,
                funnel_position::VARCHAR AS funnel_position,
                purchase_intent_score::DOUBLE AS purchase_intent_score,
                clv_tier::VARCHAR AS clv_tier,
                roi_potential::VARCHAR AS roi_potential,
                behavior_type::VARCHAR AS behavior_type,
                predicted_buyer::BIGINT AS predicted_buyer,
                buy_probability::DOUBLE AS buy_probability,
                buy_probability_raw::DOUBLE AS buy_probability_raw,
                engagement_percentile_clean::DOUBLE AS engagement_percentile_clean
            FROM read_csv_auto('{TWINS_CSV.as_posix()}', header=True)
        """)
        con.execute("CREATE INDEX IF NOT EXISTS idx_twins_visitorid ON digital_twins (visitorid)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_twins_segment ON digital_twins (customer_segment)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_twins_clv ON digital_twins (clv_tier)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_twins_behavior ON digital_twins (behavior_type)")

        # 3. Categories Table
        if CATEGORY_CSV.exists():
            print("  - Loading category_tree table...")
            con.execute(f"""
                CREATE OR REPLACE TABLE category_tree AS
                SELECT 
                    categoryid::BIGINT AS categoryid,
                    parentid::BIGINT AS parentid
                FROM read_csv_auto('{CATEGORY_CSV.as_posix()}', header=True)
            """)
            con.execute("CREATE INDEX IF NOT EXISTS idx_category_id ON category_tree (categoryid)")

        # 4. Materialize Overview Aggregations
        print("  - Materializing precomputed overview metrics...")
        con.execute("""
            CREATE OR REPLACE TABLE daily_activity_summary AS
            SELECT 
                date::VARCHAR AS date,
                COUNT(CASE WHEN event = 'view' THEN 1 END) AS views,
                COUNT(CASE WHEN event = 'addtocart' THEN 1 END) AS carts,
                COUNT(CASE WHEN event = 'transaction' THEN 1 END) AS purchases
            FROM events
            GROUP BY date
            ORDER BY date
        """)

        con.close()
        print(f"[OK] DuckDB analytical database ready at {self.db_path} ({self.db_path.stat().st_size / (1024*1024):.1f} MB)")

    # ──────────────────────────────────────────────────────────
    # Overview API Query
    # ──────────────────────────────────────────────────────────

    def get_overview_data(self) -> dict:
        con = self.get_connection(read_only=True)

        # 1. KPIs
        kpi_row = con.execute("""
            SELECT 
                COUNT(*) AS total_customers,
                SUM(CASE WHEN is_buyer THEN 1 ELSE 0 END) AS buyers,
                ROUND(AVG(CASE WHEN is_buyer THEN 1.0 ELSE 0.0 END)*100, 2) AS buyer_pct,
                SUM(CASE WHEN clv_tier IN ('HIGH', 'PREMIUM') THEN 1 ELSE 0 END) AS high_val,
                SUM(CASE WHEN predicted_buyer = 1 THEN 1 ELSE 0 END) AS pred_buyers,
                ROUND(AVG(buy_probability)*100, 2) AS avg_prob,
                ROUND(AVG(engagement_score), 2) AS avg_eng
            FROM digital_twins
        """).fetchone()

        counts_row = con.execute("""
            SELECT 
                SUM(views) AS total_views,
                SUM(carts) AS total_carts,
                SUM(purchases) AS total_purchases
            FROM daily_activity_summary
        """).fetchone()

        views = int(counts_row[0] or 0)
        carts = int(counts_row[1] or 0)
        purchases = int(counts_row[2] or 0)
        conversion_rate = round(purchases / views * 100, 3) if views else 0.0

        kpis = {
            "totalCustomers": int(kpi_row[0]),
            "buyers": int(kpi_row[1]),
            "buyerPct": float(kpi_row[2]),
            "highValueCount": int(kpi_row[3]),
            "predictedBuyers": int(kpi_row[4]),
            "avgBuyProbability": float(kpi_row[5]),
            "conversionRate": conversion_rate,
            "avgEngagementScore": float(kpi_row[6]),
        }

        # 2. Daily Activity
        daily_records = con.execute("""
            SELECT date, views, carts, purchases 
            FROM daily_activity_summary 
            ORDER BY date
        """).fetchall()
        daily_activity = [
            {"date": str(r[0]), "views": int(r[1]), "carts": int(r[2]), "purchases": int(r[3])}
            for r in daily_records
        ]

        # 3. Funnel
        funnel = [
            {"name": "Views", "value": views, "fill": "var(--primary)"},
            {"name": "Add to Cart", "value": carts, "fill": "var(--violet)"},
            {"name": "Purchase", "value": purchases, "fill": "var(--emerald)"},
        ]

        # 4. Segments
        seg_records = con.execute("""
            SELECT customer_segment, COUNT(*) AS count
            FROM digital_twins
            GROUP BY customer_segment
            ORDER BY count DESC
        """).fetchall()
        total_customers = kpis["totalCustomers"]
        segments = [
            {
                "name": r[0],
                "value": int(r[1]),
                "pct": round(r[1] / total_customers * 100, 2),
                "color": SEGMENT_COLORS.get(r[0], "var(--muted-foreground)"),
            }
            for r in seg_records
        ]

        # 5. Buy Probability Histogram (20 bins on calibrated score)
        calibrated_scores = con.execute("SELECT buy_probability FROM digital_twins").fetchnumpy()["buy_probability"]
        hist, edges = np.histogram(calibrated_scores, bins=20, range=(0, 1))
        buy_probability_histogram = [
            {"bin": str(int(edges[i] * 100)), "count": int(hist[i])}
            for i in range(len(hist))
        ]

        # 6. AI Insights
        top_segment = seg_records[0][0]
        top_segment_pct = round(seg_records[0][1] / total_customers * 100, 1)
        non_buyers_high_prob = con.execute("""
            SELECT COUNT(*) FROM digital_twins WHERE is_buyer = false AND predicted_buyer = 1
        """).fetchone()[0]

        from backend.utils.evaluation_metrics_loader import load_evaluation_metrics
        eval_meta = load_evaluation_metrics()

        insights = [
            {
                "tone": "primary",
                "label": "Segment Mix",
                "text": f"{top_segment} is the largest cohort at {top_segment_pct}% of all customers.",
                "pct": f"{top_segment_pct}%",
            },
            {
                "tone": "emerald",
                "label": "Conversion Opportunity",
                "text": f"{int(non_buyers_high_prob):,} non-buyers are flagged as likely purchasers by the model.",
                "pct": f"{int(non_buyers_high_prob):,}",
            },
            {
                "tone": "violet",
                "label": "Model Confidence",
                "text": f"{eval_meta.get('engagement_model', {}).get('champion', 'XGBoost')} engagement model reaches {eval_meta.get('engagement_model', {}).get('performance', {}).get('rocAuc', 0.974):.3f} ROC-AUC on held-out test data.",
                "pct": f"{eval_meta.get('engagement_model', {}).get('performance', {}).get('rocAuc', 0.974):.3f} AUC",
            },
            {
                "tone": "amber",
                "label": eval_meta.get('recommender_model', {}).get('insight', {}).get('label', 'Recommender Lift'),
                "text": eval_meta.get('recommender_model', {}).get('insight', {}).get('text', 'Hybrid recommender beats popularity baseline on HitRate@10.'),
                "pct": eval_meta.get('recommender_model', {}).get('insight', {}).get('pct', '+12.9%'),
            },
        ]

        # 7. Abandoned High-Intent Carts
        abandoned_rows = con.execute("""
            SELECT visitorid, customer_segment, buy_probability
            FROM digital_twins
            WHERE is_buyer = false AND total_addtocarts > 0
            ORDER BY buy_probability DESC
            LIMIT 4
        """).fetchall()
        abandoned_high_intent = [
            {
                "visitorId": f"C-{int(r[0])}",
                "segment": r[1],
                "risk": round(float(r[2]), 4),
            }
            for r in abandoned_rows
        ]

        # 8. Trending Items (Velocity over last 7 days vs prior 7 days)
        trending_rows = con.execute("""
            WITH date_bounds AS (
                SELECT MAX(date) AS max_date FROM events
            ),
            last_7d AS (
                SELECT itemid, COUNT(*) AS count_recent
                FROM events, date_bounds
                WHERE date > max_date - INTERVAL '7 days'
                GROUP BY itemid
            ),
            prior_7d AS (
                SELECT itemid, COUNT(*) AS count_prior
                FROM events, date_bounds
                WHERE date > max_date - INTERVAL '14 days' 
                  AND date <= max_date - INTERVAL '7 days'
                GROUP BY itemid
            )
            SELECT 
                COALESCE(l.itemid, p.itemid) AS itemid,
                COALESCE(l.count_recent, 0) AS viewsLast7d,
                COALESCE(p.count_prior, 0) AS viewsPrior7d
            FROM last_7d l
            FULL OUTER JOIN prior_7d p ON l.itemid = p.itemid
            ORDER BY viewsLast7d DESC
            LIMIT 4
        """).fetchall()

        trending_items = []
        for r in trending_rows:
            recent_c = int(r[1])
            prior_c = int(r[2])
            uplift = ((recent_c - prior_c) / prior_c * 100) if prior_c > 0 else 100.0
            trending_items.append({
                "itemId": f"ITEM-{int(r[0])}",
                "viewsLast7d": recent_c,
                "uplift": f"{'+' if uplift >= 0 else ''}{round(uplift)}%",
            })

        # 9. Segment x CLV Matrix
        crosstab_rows = con.execute("""
            SELECT customer_segment, clv_tier, COUNT(*) AS cnt
            FROM digital_twins
            GROUP BY customer_segment, clv_tier
        """).fetchall()

        matrix_dict = {}
        for seg, tier, cnt in crosstab_rows:
            if seg not in matrix_dict:
                matrix_dict[seg] = {}
            matrix_dict[seg][tier] = int(cnt)

        segments_in_matrix = [s for s in SEGMENT_ORDER if s in matrix_dict]
        tier_order = [t for t in CLV_ORDER]
        matrix_values = [
            [matrix_dict.get(s, {}).get(t, 0) for t in tier_order]
            for s in segments_in_matrix
        ]

        segment_clv_matrix = {
            "segments": segments_in_matrix,
            "tiers": tier_order,
            "values": matrix_values,
        }

        con.close()

        return {
            "kpis": kpis,
            "dailyActivity": daily_activity,
            "funnel": funnel,
            "segments": segments,
            "buyProbabilityHistogram": buy_probability_histogram,
            "insights": insights,
            "abandonedHighIntent": abandoned_high_intent,
            "trendingItems": trending_items,
            "segmentClvMatrix": segment_clv_matrix,
        }

    # ──────────────────────────────────────────────────────────
    # Twin Lookup & Timeline
    # ──────────────────────────────────────────────────────────

    def get_twin_profile(self, visitor_id: int) -> dict | None:
        con = self.get_connection(read_only=True)
        res = con.execute("SELECT * FROM digital_twins WHERE visitorid = ?", [visitor_id]).fetchdf()
        con.close()
        if res.empty:
            return None
        return res.iloc[0].to_dict()

    def get_twin_timeline(self, visitor_id: int, limit: int = 8) -> tuple[list[dict], dict]:
        con = self.get_connection(read_only=True)
        events_df = con.execute("""
            SELECT timestamp, datetime, event, itemid
            FROM events
            WHERE visitorid = ?
            ORDER BY timestamp ASC
        """, [visitor_id]).fetchdf()
        con.close()

        if events_df.empty:
            return [], {"firstSeen": None, "lastSeen": None, "activeDays": 0}

        events_df["datetime"] = pd.to_datetime(events_df["datetime"])
        first_seen = events_df["datetime"].min()
        last_seen = events_df["datetime"].max()
        active_days = int((last_seen - first_seen).days) + 1

        recent_events = events_df.tail(limit)
        timeline = [
            {
                "time": row.datetime.strftime("%H:%M"),
                "date": row.datetime.strftime("%Y-%m-%d"),
                "event": {
                    "view": "Viewed product",
                    "addtocart": "Added to cart",
                    "transaction": "Purchased item",
                }.get(row.event, row.event),
                "itemId": f"ITEM-{int(row.itemid)}",
                "channel": "Online · RetailRocket",
            }
            for row in recent_events.itertuples()
        ]

        return timeline, {
            "firstSeen": first_seen.isoformat(),
            "lastSeen": last_seen.isoformat(),
            "activeDays": active_days,
        }

    # ──────────────────────────────────────────────────────────
    # Cohort Filtering
    # ──────────────────────────────────────────────────────────

    def filter_cohort(self, segment=None, clv_tier=None, behavior=None, min_prob=0.0, max_prob=1.0) -> dict:
        con = self.get_connection(read_only=True)
        total_population = con.execute("SELECT COUNT(*) FROM digital_twins").fetchone()[0]

        conditions = ["buy_probability >= ? AND buy_probability <= ?"]
        params = [min_prob, max_prob]

        if segment and segment != "all":
            conditions.append("customer_segment = ?")
            params.append(segment)
        if clv_tier and clv_tier != "all":
            conditions.append("clv_tier = ?")
            params.append(clv_tier)
        if behavior and behavior != "all":
            conditions.append("behavior_type = ?")
            params.append(behavior)

        where_clause = " WHERE " + " AND ".join(conditions)

        summary_sql = f"""
            SELECT 
                COUNT(*) AS cohort_size,
                ROUND(AVG(total_views), 1) AS avg_views,
                ROUND(AVG(total_addtocarts), 2) AS avg_carts,
                ROUND(AVG(total_purchases), 3) AS avg_purchases,
                ROUND(AVG(buy_probability), 4) AS avg_prob,
                ROUND(MEDIAN(buy_probability), 4) AS median_prob,
                ROUND(AVG(view_to_cart_rate), 2) AS avg_v2c,
                SUM(total_purchases) AS total_purchases,
                SUM(CASE WHEN predicted_buyer = 1 THEN 1 ELSE 0 END) AS pred_buyers,
                SUM(CASE WHEN is_buyer THEN 1 ELSE 0 END) AS actual_buyers
            FROM digital_twins
            {where_clause}
        """
        s_row = con.execute(summary_sql, params).fetchone()
        size = int(s_row[0] or 0)

        filters = {
            "segment": segment or "all",
            "clvTier": clv_tier or "all",
            "behavior": behavior or "all",
            "minProb": round(min_prob, 4),
            "maxProb": round(max_prob, 4),
        }

        if size == 0:
            con.close()
            return {
                "population": int(total_population),
                "cohortSize": 0,
                "cohortPct": 0.0,
                "filters": filters,
                "summary": None,
                "bySegment": [],
                "byClvTier": [],
                "byBehavior": [],
                "probHistogram": [],
                "sample": [],
            }

        pred_buyers = int(s_row[8] or 0)
        actual_buyers = int(s_row[9] or 0)
        summary = {
            "avgViews": float(s_row[1] or 0),
            "avgCarts": float(s_row[2] or 0),
            "avgPurchases": float(s_row[3] or 0),
            "avgBuyProbability": float(s_row[4] or 0),
            "medianBuyProbability": float(s_row[5] or 0),
            "avgViewToCart": float(s_row[6] or 0),
            "totalPurchases": int(s_row[7] or 0),
            "predictedBuyers": pred_buyers,
            "predictedBuyerRate": round(pred_buyers / size * 100, 2),
            "actualBuyers": actual_buyers,
            "actualBuyerRate": round(actual_buyers / size * 100, 2),
        }

        def ordered_dist(col, order):
            rows = con.execute(f"""
                SELECT {col}, COUNT(*) AS cnt 
                FROM digital_twins {where_clause} 
                GROUP BY {col}
            """, params).fetchall()
            c_dict = {r[0]: int(r[1]) for r in rows}
            return [
                {"label": o, "count": c_dict.get(o, 0), "pct": round(c_dict.get(o, 0) / size * 100, 2)}
                for o in order if c_dict.get(o, 0) > 0
            ]

        by_segment = ordered_dist("customer_segment", SEGMENT_ORDER)
        by_clv = ordered_dist("clv_tier", CLV_ORDER)
        by_behavior = ordered_dist("behavior_type", BEHAVIOR_ORDER)

        # Histogram (10 buckets on calibrated score)
        hist_scores = con.execute(f"SELECT buy_probability FROM digital_twins {where_clause}", params).fetchnumpy()["buy_probability"]
        edges = np.linspace(0.0, 1.0, 11)
        hist, _ = np.histogram(hist_scores, bins=edges)
        prob_histogram = [
            {
                "label": f"{int(edges[i] * 100)}–{int(edges[i + 1] * 100)}%",
                "rangeStart": round(float(edges[i]), 2),
                "count": int(hist[i]),
            }
            for i in range(len(hist))
        ]

        # Top 12 sample
        sample_rows = con.execute(f"""
            SELECT visitorid, customer_segment, clv_tier, behavior_type, buy_probability,
                   total_views, total_addtocarts, total_purchases
            FROM digital_twins
            {where_clause}
            ORDER BY buy_probability DESC
            LIMIT 12
        """, params).fetchall()

        sample = [
            {
                "visitorId": f"C-{int(r[0])}",
                "rawId": int(r[0]),
                "segment": r[1],
                "clvTier": r[2],
                "behavior": r[3],
                "buyProbability": round(float(r[4]), 4),
                "views": int(r[5]),
                "carts": int(r[6]),
                "purchases": int(r[7]),
            }
            for r in sample_rows
        ]

        con.close()

        return {
            "population": int(total_population),
            "cohortSize": size,
            "cohortPct": round(size / total_population * 100, 3),
            "filters": filters,
            "summary": summary,
            "bySegment": by_segment,
            "byClvTier": by_clv,
            "byBehavior": by_behavior,
            "probHistogram": prob_histogram,
            "sample": sample,
        }

    def get_cohort_options(self) -> dict:
        con = self.get_connection(read_only=True)
        total = con.execute("SELECT COUNT(*) FROM digital_twins").fetchone()[0]

        def get_dim(col, order):
            rows = con.execute(f"SELECT {col}, COUNT(*) AS cnt FROM digital_twins GROUP BY {col}").fetchall()
            c_dict = {r[0]: int(r[1]) for r in rows}
            return [
                {"label": o, "count": c_dict.get(o, 0), "pct": round(c_dict.get(o, 0) / total * 100, 2)}
                for o in order if c_dict.get(o, 0) > 0
            ]

        prob_stats = con.execute("""
            SELECT 
                ROUND(MIN(buy_probability), 4),
                ROUND(MAX(buy_probability), 4),
                ROUND(MEDIAN(buy_probability), 4)
            FROM digital_twins
        """).fetchone()

        options = {
            "population": int(total),
            "segments": get_dim("customer_segment", SEGMENT_ORDER),
            "clvTiers": get_dim("clv_tier", CLV_ORDER),
            "behaviors": get_dim("behavior_type", BEHAVIOR_ORDER),
            "buyProbability": {
                "min": float(prob_stats[0]),
                "max": float(prob_stats[1]),
                "median": float(prob_stats[2]),
            },
        }
        con.close()
        return options


def get_db():
    return DuckDBEngine.get_instance().get_connection(read_only=True)
