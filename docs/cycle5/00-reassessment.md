# M0 — Reassessment and Roadmap

## 1. Repository, Stack, and History

- Branch: `improve/auto`
- Existing tags: `cycle-0` through `cycle-4`
- Frontend: React 19, TypeScript, TanStack Router/Start, Vite, Recharts, Zod, Tailwind CSS, self-hosted Fraunces/Geist/JetBrains Mono fonts.
- Backend: Flask, DuckDB, SQLite, Pandas, NumPy, XGBoost, scikit-learn.
- Data: RetailRocket events plus synthetic mobile/store event streams.
- Tests: one integration module with 8 collected tests:
  - auth and structured errors
  - OpenAPI
  - overview/cohort/prediction/recommendation/research endpoints
  - SQLite twin persistence
  - event ingestion and replay
  - Monte Carlo and intervention CIs
  - temporal metrics and DuckDB counts
- Frontend lint: zero warnings/errors after Cycle 1.
- Frontend build: passed.
- No frontend unit test runner or route E2E suite is currently configured.
- No Lighthouse baseline is yet part of the repository automation.

## 2. Frontend Pages

| Page | Route | What works | Visual weaknesses |
|---|---|---|---|
| Executive Overview | `/` | Real overview, segment/funnel/CLV/recommendation data | Dense repeated card groups, weak computed headline hierarchy, no reusable provenance popovers |
| Digital Twin | `/twin` | Live profile, state mutation, radar, feature bars, API-derived presets | Dense dossier and event controls need stronger visual hierarchy and an explicit sparse-history state |
| Cohort | `/cohort` | Server-filtered cohort summary and options | Utility-first layout; filters and empty state need a stronger analytical hierarchy |
| Prediction Lab | `/prediction` | Prediction and feature views | Needs calibration, uncertainty and why/why-not context |
| Recommendation Intelligence | `/recommendations` | Ranked recommendations and source API | Relationship graph/source attribution should be proven and compact |
| Journey Simulator | `/simulator` | Real scenario API, Markov MC, policy table, replay/SSE | Mixed tabs and dense tables; needs signature flow, assumptions, experiment history and honest labels |
| Model Observatory | `/research` | Model/recommender evaluation payload | Highly document-like; needs claim ledger and calibration/drift evidence |
| System Architecture | `/architecture` | Static architecture view | Decorative content risk; should link to computed artifact provenance |

The shared shell now provides desktop/mobile navigation and light/dark themes, but the visual language is still closer to a tokenized dashboard than a distinctive commercial retail observatory. Spacing and many cards use repeated equal grids. Loading, error and empty states are inconsistent across pages.

## 3. Backend Endpoints and Contracts

- Public: `/api/health`, `/api/auth/login`, `/api/openapi.json`
- Protected: overview, twin, twin state/mutation/reset, cohort, prediction, recommendations, simulator, Monte Carlo, interventions, research, event ingest/recent/stream/replay.
- OpenAPI is a manual JSON document; it has route summaries but is not a complete typed request/response schema.
- Frontend Zod contracts cover key overview/twin/simulator payloads. Many hooks still use TypeScript-only interfaces.
- Backend request validation is inconsistent and ad hoc.
- Duplicated metrics and labels exist across endpoint modules, the journey engine and frontend route components.
- The SQLite twin-state override is not present for every twin until a mutation occurs; fallback to DuckDB is correct for cold starts.

## 4. Digital Twin

The twin is assembled from DuckDB profile fields plus stateful SQLite overrides:

- Identity: customer ID, segment, CLV tier, behavior type, engagement level
- Memory: views, carts, purchases, events, category affinity, channel distribution
- Session: channel, cart items, cart value, event count, dwell, fatigue
- Journey: stage, step, churn risk, stage history
- Prediction: calibrated buy probability, predicted class, next-best action

Radar traits and feature importance are computed or loaded from the current data/model artifacts. The live state is mutable through synthetic event payloads.

## 5. Journey Simulator Audit

The current engine does not learn transition probabilities from the 30-minute-sessionized RetailRocket event stream.

- It uses hardcoded, segment-conditioned transition matrices in `backend/core/journey_engine.py`.
- The 30-minute session boundary is a code comment, but the matrices are not regenerated from observed sessions in this run.
- Channel probabilities and channel assignment are hardcoded synthetic assumptions.
- Synthetic item IDs and prices are sampled arbitrarily; prices must not be presented as revenue.
- Randomness is NumPy `default_rng`.
- `seed or time-derived seed` means omitted seeds are time-based. The run is seeded reproducibly only when an explicit seed is returned and reused.
- Intervention multipliers are assumed parametric policy effects, not observational effect estimates.
- Conversion, abandonment and horizon outcomes are Monte Carlo counts.
- Confidence intervals are Wilson intervals for conversion; policy lift CIs are approximate independent-binomial calculations.
- Checkout and completed order labels are unsupported because RetailRocket has no checkout event or session IDs.

## 6. XGBoost Model

The champion bundle is `backend/artifacts/xgb_temporal_model.pkl`.

Features:

1. `total_views`
2. `total_addtocarts`
3. `view_to_cart_rate`
4. `cart_rate_flag`
5. `engagement_score_clean`
6. `total_events_clean`
7. `activity_ratio`
8. `engagement_percentile_clean`

Training is described as point-in-time temporal:

- Observation before 2015-08-15; target 2015-08-15 through 2015-08-31
- Observation before 2015-09-01; target from 2015-09-01

The repository contains a temporal evaluation artifact and a prior lifetime-split artifact. The prior lifetime split is labeled as leakage-affected and must not be presented as a valid comparison. Calibration and Brier/reliability evidence should be separated from the 5-fold and temporal claims.

## 7. Recommender

The recommender combines:

- popularity
- IDF-dampened item co-occurrence
- segment-aware item pools
- a probability combiner

The offline evaluation artifact uses a temporal May-August prior period and September test transactions:

- 1,290 evaluated customers
- 44 hits
- HitRate@10 0.0341
- Popularity baseline HitRate@10 0.0302
- Recorded uplift 12.9%

This artifact is real but sparse and should remain labeled as a temporal holdout result, not a live production guarantee.

## 8. Data Facts

Computed directly from `datasets/processed/retail_analytics.duckdb`:

- Event rows: 2,756,101
- Digital twin rows: 1,407,580
- Unique visitors: 1,407,580
- Unique items: 235,061
- Date range: 2015-05-03 to 2015-09-18
- Views: 2,664,312
- Add-to-cart: 69,332
- Transactions: 22,457
- Event schema: timestamp, datetime, date, visitorid, event, itemid, transactionid

RetailRocket does not provide session IDs, item prices or an explicit checkout/abandonment field. All checkout and abandonment labels must therefore be derived and prominently labeled.

Derived artifacts include:

- `digital_twins_with_predictions_v2.csv`
- `recommendations.csv`
- `recommender_engine.pkl`
- `xgb_v2_model.pkl`
- `retail_analytics.duckdb`
- `xgb_temporal_model.pkl`
- `evaluation_metrics.json`
- SQLite twin state

## 9. Reuse, Redesign, and Removal

Reuse:

- existing Flask routes and data loaders
- DuckDB and SQLite stores
- existing XGBoost and recommender artifacts
- TanStack shell and route structure
- Recharts for standard charts
- existing screenshot evidence

Redesign:

- app shell and product navigation
- shared provenance badge system
- Journey Simulator
- Executive Overview
- Twin Explorer
- Prediction Lab
- Recommendation Intelligence
- Model Observatory

Remove or replace:

- hardcoded empirical segment transition matrices
- synthetic prices and fake checkout labels
- arbitrary channel and intervention parameter labels
- hand-coded confidence claims
- repeated frontend metric literals
- incomplete OpenAPI-only response documentation

## 10. Prioritized Roadmap

1. High, small: shared provenance components, design tokens and semantic states.
2. High, medium: sessionize RetailRocket and estimate first-order Markov transitions from train data.
3. High, medium: replace hardcoded policy parameters with named, bounded, assumption-labeled interventions.
4. High, medium: seed-control, experiment records, cold-start pooling and Wilson/bootstrap outputs.
5. High, medium: Journey Simulator flow and evidence panels.
6. Medium, medium: validation against held-out transitions, paths and segment outcomes.
7. Medium, medium: remaining page redesign and real relationship graphs.
8. Medium, medium: frontend contract schemas and route E2E automation.
9. Medium, medium: Lighthouse, bundle and accessibility gates.
10. Medium, large: XGBoost reliability/Brier analysis and claim ledger.

## M0 Status

DONE / Evidence: direct DuckDB counts, endpoint audit, test collection of 8 tests, and code review of model, recommender and simulator. / Risks: current simulator matrices and intervention effects are not data-trained; session and checkout semantics are inferred. / Next: write M1 design direction, implement design tokens and provenance components.
