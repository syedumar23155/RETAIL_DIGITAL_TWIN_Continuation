# Chapter 3: System Architecture

## 3.1 Overview of System Architecture

The planned system is architected as a modular, event-driven platform that integrates historical e-commerce analytics, stateful customer digital twins, leakage-free propensity prediction, hybrid recommendation, and stochastic journey simulation. A foundational design shift in this project is moving away from static row-by-row scoring pipelines toward a **stateful Customer Digital Twin** whose state updates incrementally with each incoming interaction across a unified omnichannel schema.

To guarantee scientific transparency across every module, the architecture enforces a strict **four-tier data provenance taxonomy** at the schema, storage, API, and user-interface levels:

1. **OBSERVED:** Ground-truth historical web interactions directly present in the RetailRocket dataset [1] (raw views, cart additions, transactions, item IDs, timestamps, and category taxonomy).
2. **DERIVED:** Deterministic quantities computed solely from observed data (session identifiers, pre-cutoff behavioral features, decayed category affinities, calibrated model probabilities, empirical Markov transition matrices, and recommendation indexes).
3. **SYNTHETIC:** Parameterized mobile-app and physical-store events generated to represent omnichannel touchpoints absent from RetailRocket.
4. **SIMULATED:** Model-generated counterfactual policy projections, Monte Carlo path rollouts, and baseline-versus-intervention comparisons produced by the journey simulator.

The planned architecture organizes all components into five cohesive layers summarized in Table 3.1.

**Table 3.1: Planned five-layer system architecture and component responsibilities**

| Architectural Layer | Planned Components | Core Responsibilities |
|---|---|---|
| 1. Event Sources & Ingestion Gateway | Historical Replay Worker, Parametric Synthetic Omnichannel Generator, Schema Validator | Emits chronological web replay and calibrated synthetic mobile/store events through a single validated JSON schema |
| 2. Stateful Digital Twin Core | State Store Interface, Incremental Feature Updater, Transition Operator `U(S(t), e(t))` | Maintains mutable customer tuples `S(t)`, manages 30-minute sessions, updates carts, and decays category affinity |
| 3. Analytical & Simulation Engines | Point-in-Time Classifier, Hybrid Recommender Cache, Markov & Monte Carlo Simulator | Loads serialized offline models/indexes for low-latency propensity scoring, ranking, and counterfactual path simulation |
| 4. Dual-Tier Persistence Layer | DuckDB Analytical Warehouse, SQLite Operational Store | Separates multi-million-row OLAP queries (DuckDB) from active twin state and real-time event logging (SQLite) |
| 5. API, Streaming & Presentation Layer | Flask REST/OpenAPI Server, SSE Event Stream, React/TypeScript Dashboard | Serves analytics, twin dossiers, simulation controls, and live SSE state deltas across six interactive modules |

## 3.2 Planned Data and Analytical Flow

To prevent expensive model fitting or repeated raw-file scans during interactive usage, our architectural blueprint separates **offline batch preparation** from **near-real-time event processing**.

In the planned **offline pipeline**, historical RetailRocket logs will be ingested into DuckDB, segmented into sessions (using a proposed 30-minute inactivity boundary), and partitioned chronologically into training, validation, and held-out test windows. Point-in-time behavioral features computed strictly prior to each cutoff will train and calibrate future-purchase classifiers, while historical session sequences will calibrate empirical Markov transition matrices and offline hybrid recommendation indexes. Every trained model, index, and evaluation summary (`evaluation_metrics.json`) will be serialized as versioned artifacts for runtime loading.

In the planned **runtime event pipeline**, incoming events—whether streamed from historical replay or emitted interactively by the synthetic omnichannel module—follow a deterministic seven-stage sequence:

1. **Ingestion and Schema Validation:** Verify customer ID, item ID, timestamp, channel (`WEB`, `MOBILE_APP`, `PHYSICAL_STORE`), event type, and provenance tag.
2. **Twin State Lookup:** Retrieve the customer's current state `S(t)` from the operational SQLite/cache store.
3. **Incremental Feature Engineering:** Update rolling counts, session duration, cart state, and exponentially decayed category affinity.
4. **State Transition:** Compute the updated twin state `S(t+1) = U(S(t), e(t))`, updating active funnel stage.
5. **Incremental Propensity Inference:** Score updated state features using pre-loaded, calibrated model artifacts without refitting.
6. **Context-Aware Recommendation Re-ranking:** Re-rank offline candidate items using active session context, cart items, and category affinity.
7. **Live Delta Streaming:** Publish the updated state snapshot and event provenance via Server-Sent Events (`/api/stream/events`) to the dashboard.

## 3.3 Planned Twin State and Service Layers

Several deliberate engineering trade-offs were finalized during architectural planning to balance analytical depth, memory footprint, and honesty of operational claims. Table 3.2 documents these architectural decisions.

**Table 3.2: Key architectural design decisions and technical trade-offs**

| Design Concern | Rejected Alternative | Selected Design Decision | Architectural Rationale |
|---|---|---|---|
| Historical Analytics Storage | Eager full-CSV loading into Pandas DataFrames in Flask memory | **DuckDB** embedded columnar warehouse | Avoids loading complete CSV files into the web server heap and accelerates cohort/overview aggregations |
| Operational Twin Persistence | Stateless CSV lookups or ephemeral in-memory dicts alone | **SQLite** paired with active state cache | Preserves stateful transitions `S(t)` and ingested event history cleanly across backend restarts |
| Real-Time Telemetry Source | Claiming live integration with external retailer POS feeds | **Historical Replay + Calibrated Synthetic Simulation** | Demonstrates genuine event-driven streaming while remaining truthful about dataset boundaries |
| Journey Simulator Formulation | Deterministic sensitivity sliders or mislabeled MDP claims | **Empirically Calibrated Markov State Machine** | Captures genuine sequential path probabilities without inventing reward-optimized MDP semantics |
| Runtime Streaming Protocol | High-frequency client polling loops | **Server-Sent Events (SSE)** over Flask | Provides lightweight unidirectional state-delta streaming without premature WebSocket complexity |
| Evaluation Metrics Serving | Hardcoded metric constants in backend or frontend files | **Dynamic JSON evaluation manifest** | Ensures dashboard metrics stay synchronized with versioned offline training runs |

On the service tier, the Flask REST API will provide structured endpoints for portfolio overviews, twin state lookup, cohort filtering, prediction explanations, hybrid recommendations, simulation execution, search, and research metadata, protected by environment-configured authentication and standardized JSON error codes.

## 3.4 Planned Dashboard and Scenario Interface

The planned frontend interface is a unified React and TypeScript analytical workspace designed to keep model diagnostics, stateful twin exploration, and scenario simulation cleanly separated by provenance badges (`OBSERVED`, `DERIVED`, `SYNTHETIC`, `SIMULATED`). Six core modules are planned:

1. **Executive Command Center:** Presents DuckDB-backed portfolio KPIs, historical event summaries, segment distributions, and authentic replay/simulation mode indicators without fabricated throughput counters.
2. **Digital Twin Explorer:** Inspects an individual customer's live mutable state `S(t)`, active session cart, decayed category affinities, funnel position, and provenance-tagged interaction timeline.
3. **Cohort Explorer:** Filters customer populations across behavioral segments and planned customer-lifetime-value (CLV) tiers via analytical DuckDB queries.
4. **Prediction Lab & Model Observatory:** Displays chronological evaluation metrics, rule-based versus ML baselines, calibration diagnostics, and leakage-control documentation loaded dynamically from serialized evaluation metadata.
5. **Recommendation Intelligence:** Explores offline-indexed hybrid item rankings, cold-start fallback proportions, and category-hierarchy coverage.
6. **Omnichannel Journey & Policy Simulator:** Combines an interactive state-transition graph, chronological journey playback, counterfactual intervention sliders (targeted discounts, free-shipping thresholds, urgency cues), baseline-versus-intervention comparisons, and Monte Carlo path distributions.

Because implementation has not yet started, no backend services, storage schemas, or dashboard views have been built or tested at this stage.
