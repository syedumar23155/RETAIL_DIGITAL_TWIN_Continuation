# Chapter 6: Methodology

## 6.1 End-to-End Workflow

Our planned methodology operationalizes the architecture from Chapter 3 into a rigorous, two-stage workflow ready for Project Work-II implementation. The **offline stage** performs dataset ingestion into DuckDB, 30-minute sessionization, chronological partitioning, leakage-free point-in-time feature extraction, predictive model calibration, empirical Markov transition estimation, and hybrid recommendation indexing. The **online stage** loads these serialized artifacts once at startup and processes incoming replay or synthetic events through incremental state transitions, propensity scoring, recommendation re-ranking, and SSE streaming.

All planned empirical modeling operates retrospectively on the 2015 RetailRocket event stream [1], extended via calibrated synthetic events solely for omnichannel scenario exploration. No pipeline execution, model training, or empirical testing has occurred yet.

## 6.2 Planned Customer Digital Twin State Model

A central innovation of our methodology is replacing flat, static customer tables with a **mutable stateful Customer Digital Twin**. Formally, we model each customer's digital twin at time `t` as a structured five-component tuple `S(t) = <I, M, C, J, P>`:

1. **Identity & Profile (`I`):** Persistent visitor identifier, dynamically assigned behavioral segment, and planned customer-lifetime-value (CLV) tier.
2. **Behavioral Memory (`M`):** Cumulative pre-cutoff interaction counts across channels, purchase history, recency/frequency/velocity metrics, and an exponentially decayed category affinity vector updated via `W_cat(t+1) = alpha * W_cat(t) + (1 - alpha) * I(event_category)`, where `alpha` in `(0, 1)` is a configurable, documented decay factor.
3. **Current Session Context (`C`):** Active session identifier, current interaction channel (`WEB`, `MOBILE_APP`, or `PHYSICAL_STORE`), live shopping-cart contents and estimated cart value, session event count, and cumulative dwell time.
4. **Journey State (`J`):** Funnel state within a consistent hierarchy spanning `AWARENESS`, `DISCOVERY`, `EVALUATION`, `INTENT`, `CHECKOUT`, `CONVERTED`, and `CHURNED`.
5. **Predictive Output (`P`):** Recomputed purchase propensity, abandonment risk score, and Next-Best-Action recommendation produced from pre-loaded model artifacts.

Whenever an event `e(t)` enters the pipeline, a deterministic update operator `S(t+1) = U(S(t), e(t))` updates counters, session boundaries, cart state, category affinities, and funnel state before triggering lightweight incremental inference without refitting any model. Table 6.1 summarizes these state components and transitions.

**Table 6.1: Planned Digital Twin state components and update mechanics**

| State Component | Tracked Attributes | Planned Update Mechanism on Event `e(t)` |
|---|---|---|
| Identity (`I`) | `customerId`, behavioral segment, CLV tier | Refreshed periodically or when segment thresholds change |
| Behavioral Memory (`M`) | Channel-aware counts, recency/velocity, decayed category affinity `W_cat` | Incremental counter update and exponential affinity decay |
| Session Context (`C`) | `sessionId`, active channel, cart items, cart value, session dwell | 30-minute timeout check and cart addition/removal/checkout mutation |
| Journey State (`J`) | Active funnel stage (`AWARENESS` through `CONVERTED` / `CHURNED`) | Updated from event type and calibrated Markov transition state |
| Predictive Output (`P`) | Calibrated purchase propensity, abandonment risk, Next-Best-Action | Incremental inference using pre-loaded artifacts (zero runtime refit) |

## 6.3 Planned Leakage-Free Feature Construction and Temporal Split

To eliminate the prediction leakage mechanisms analyzed in our literature survey [7], [8], we established strict temporal construction invariants prior to writing training code. Specifically, our planned pipeline prohibits: (a) target-derived features encoding transaction counts or conversion flags from the prediction label, and (b) unrestricted lifetime aggregates spanning events occurring after the prediction timestamp.

Instead, every training, validation, and test observation will adhere to a strict **point-in-time formulation**: behavioral features (such as pre-cutoff views, cart additions, cart-activity flag, view-to-cart ratio, activity velocity, and engagement score) are computed strictly from events occurring before an observation cutoff `T`, while the binary target label captures whether the visitor records a transaction within a defined subsequent horizon after `T`.

Furthermore, rather than splitting visitors randomly across lifetime totals, we plan a **chronological partitioning protocol**: earlier calendar months will form the observation and training pool prior to cutoff `T_1`, a strictly later window `[T_1, T_2)` will serve for out-of-time validation and threshold tuning, and the final calendar window `>= T_2` will remain untouched as a held-out temporal test set. Exact calendar cutoff dates will be finalized only after auditing event and buyer volume in Phase 1.

## 6.4 Planned Prediction Models and Evaluation Protocol

Using the point-in-time feature matrix, we plan to benchmark four supervised classification families—**Logistic Regression**, **Random Forest**, **Gradient Boosting**, and **XGBoost**—against simple, transparent **rule-based baselines** (such as a cart-activity heuristic predicting higher propensity for visitors with prior cart additions). Trained models will be serialized offline alongside a dynamic `evaluation_metrics.json` manifest so APIs and UI views never rely on hardcoded constants.

Because real-world e-commerce conversion is severely imbalanced, overall accuracy is misleading. Our planned evaluation protocol therefore emphasizes **PR-AUC (Average Precision)**, **ROC-AUC**, **Precision**, **Recall**, **F1-score**, and **Brier score** paired with probability calibration diagnostics. Selecting any champion model in Project Work-II will require meeting a pre-documented multi-metric criterion validated on out-of-time data rather than uncalibrated random-split scores.

## 6.5 Planned Hybrid Recommendation Engine

To handle extreme item-catalog sparsity and high cold-start proportions in implicit-feedback event streams [3], [4], we planned an **offline-indexed hybrid recommendation architecture** that cleanly decouples index construction from fast runtime ranking. The planned engine blends four complementary signals:

1. **Item Popularity Baseline:** Provides a reliable, interpretable fallback ranking for zero-history cold-start visitors.
2. **Collaborative Co-occurrence Matrix:** Captures item-to-item affinities from sequential session views and cart additions.
3. **Category Hierarchy & Product Semantics:** Incorporates `category_tree.csv` parent–child relationships and selective item attributes so recommendations generalize across related items without loading excessive property tables into memory.
4. **Twin & Session Context Re-ranking:** Adjusts candidate item scores dynamically at runtime based on the twin's active cart contents, decayed category affinities, and current journey state.

In Project Work-II, recommender performance will be evaluated on a held-out chronological transaction split using **HitRate@K**, **Precision@K**, **Recall@K**, **MRR**, **NDCG@K**, and catalog coverage, benchmarked directly against the popularity baseline.

## 6.6 Planned Journey Simulation and Synthetic Omnichannel Events

An overarching innovation of this project is replacing simplistic slider sensitivity calculators with a **probabilistic sequential journey simulation engine**. From sessionized RetailRocket sequences, we plan to estimate empirically calibrated **Markov transition matrices** `P(next_state | current_state, twin_context)` modeling transitions across funnel stages (`VIEW`, `CART_ADD`, `CHECKOUT`, `PURCHASE`, `ABANDON`). We intentionally chose a Markov/state-machine formulation rather than mislabeling a transition chain as a Markov Decision Process (MDP), reserving MDP terminology only if explicit action-reward optimization is introduced later.

Building upon this sequential transition foundation, we planned three complementary simulation and scenario-generation capabilities:

- **Counterfactual What-If Policy Engine:** Compares a **Baseline Policy** against an **Intervention Policy** (such as personalized discounts, free-shipping thresholds, urgency cues, or complementary item prompts) to project simulated shifts in purchase probability, abandonment risk, and expected journey length.
- **Monte Carlo Path Projection:** Executes repeated stochastic journey rollouts (with configurable rollout counts benchmarked for runtime stability and variance) to estimate path distributions and outcome ranges. All results will be explicitly tagged `SIMULATED` and interpreted as counterfactual model projections rather than measured causal impact.
- **Parametric Synthetic Omnichannel Generator:** Uses observed RetailRocket category distributions and session tempos to emit behaviorally calibrated `MOBILE_APP` (app open, push open, barcode scan) and `PHYSICAL_STORE` (store entry, shelf dwell, associate interaction, POS checkout) events tagged `SYNTHETIC` and routed through the exact same ingestion gateway as historical web replay.

## 6.7 Planned Storage, API, Streaming, and Verification Strategy

To demonstrate live event-driven state updates authentically without misrepresenting historical or synthetic streams as an external live retailer POS feed, we designed a **dual-mode real-time architecture**:

1. **Historical Event Replay (`MODE: HISTORICAL EVENT REPLAY`):** An asynchronous worker replays chronological RetailRocket events at configurable speeds (`1x`, `10x`, `50x`) through the `/api/events/ingest` endpoint.
2. **Active Omnichannel Simulation (`MODE: ACTIVE OMNICHANNEL SIMULATION`):** Interactive synthetic mobile and store events pass through the identical ingestion pipeline, mutate active twin state in SQLite, trigger lightweight inference, and push live state deltas to the React dashboard over Server-Sent Events (`/api/stream/events`).

Underneath the Flask REST and OpenAPI layer, **DuckDB** will serve historical analytical and cohort queries without eager full-CSV loading, while **SQLite** will persist active twin states (`S(t)`) and event logs across restarts. Sensitive endpoints will enforce environment-configured authentication, input validation, and structured error responses. Every phase will require automated `pytest` verification and browser UI checks before metrics are recorded.

## 6.8 Planned Implementation Roadmap

Project Work-II execution is structured into four sequential, verification-gated phases detailed in Table 6.2.

**Table 6.2: Planned phased implementation, risk mitigation, and verification roadmap**

| Phase | Planned Focus Areas | Key Risks & Mitigations | Planned Verification Gates |
|---|---|---|---|
| Phase 1: Foundation & Analytical Store | RetailRocket ingestion into DuckDB, unified schema normalization, 4-tier provenance tagging, and dataset profiling | Memory bloat from raw CSVs; mitigated via DuckDB columnar queries | DuckDB query-parity checks, zero eager CSV heap loading, and documented dataset audit |
| Phase 2: Stateful Twin & Leakage-Free ML | Mutable `S(t)` state core, SQLite persistence, point-in-time features, and offline classifier and recommender training | Target/lifetime leakage & cold-start sparsity; mitigated via cutoffs & hybrid fallback | Chronological leakage checks, baseline comparisons in JSON manifest, and artifact tests |
| Phase 3: Journey Simulation & Streaming | Empirical Markov matrix calibration, counterfactual policy engine, Monte Carlo rollouts, replay worker, and synthetic generator | Causal overclaiming & unlabeled synthetic data; mitigated via provenance enums & tags | Reproducible transition tests, SSE streaming tests, and synthetic provenance isolation |
| Phase 4: Dashboard Integration & Audit | Wiring all 6 React and TypeScript views to live Flask REST and SSE APIs, dynamic metrics display, auth hardening, and UI polish | Hardcoded metrics or untested UI flows; mitigated via dynamic manifests & E2E checks | Full `pytest` regression suite, ESLint and build checks, browser E2E tests, and limitation audit |
