# Chapter 1: Introduction

## 1.1 Background

Modern e-commerce platforms continuously capture fine-grained interaction logs such as product views, shopping-cart additions, and completed transactions. Although these records contain rich signals regarding consumer preferences, raw clickstream logs remain fragmented across isolated timestamps and sessions, making it difficult to track an individual shopper's evolving intent or test hypothetical engagement interventions. A **Customer Digital Twin** addresses this gap by maintaining a structured, stateful virtual representation of customer behaviour that updates continuously as events arrive and supports predictive inference and sequential journey simulation.

This project, titled **F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation**, establishes a rigorous architectural and methodological foundation for uniting customer state modeling, purchase propensity estimation, personalized item recommendation, and omnichannel journey simulation. Conventional retail analytics pipelines typically follow a static path—aggregating historical events into flat customer rows for one-time scoring. In contrast, our planned design models each customer as a mutable state machine evolving across sequential touchpoints.

Because this document serves as the Project Work-I seminar report, its scope covers strictly our initial research, architectural decisions, technology selection, and phased engineering plan. No software components, database pipelines, machine-learning models, or dashboard views have been implemented or evaluated yet; all implementation and empirical verification are scheduled for Project Work-II.

## 1.2 Importance of project

Treating customer events as unordered counts conceals how intent builds and shifts across discovery, product evaluation, cart formation, and conversion. Planning a unified Digital Twin framework before implementation provides both domain and engineering benefits:

1. **Unified Behavioral Perspective:** Combining stateful customer profiling, point-in-time propensity scoring, context-aware recommendations, and counterfactual journey simulation within a coherent architecture avoids fragmented, single-purpose scripts.
2. **Scientific Integrity and Provenance Discipline:** Defining strict provenance labels (`OBSERVED`, `DERIVED`, `SYNTHETIC`, `SIMULATED`) upfront prevents synthetic omnichannel scenarios from contaminating empirical web logs or misleading stakeholders as live store feeds.
3. **Leakage-Aware Methodological Rigor:** Designing chronological validation splits and point-in-time feature windows prior to model development safeguards against target leakage and overly optimistic evaluation metrics.
4. **Scalable Engineering Blueprint:** Separating analytical OLAP queries from operational twin state and decoupling offline training from runtime serving ensures responsive interactive simulation once built.

## 1.3 Challenges in Project

Our initial literature study and architectural planning identified six primary technical and methodological challenges that the upcoming implementation must resolve:

1. **Stateful Profile Modeling:** Designing an incremental customer-state structure capable of updating behavioral memory, decayed category affinity, active cart context, and funnel stage on every event rather than relying on static lifetime aggregates.
2. **Temporal Data Leakage Prevention:** Ensuring that future-purchase prediction features strictly respect observation cutoffs so that target-window transactions or post-cutoff behavioral totals never enter training inputs.
3. **Class Imbalance and Cold-Start Sparsity:** E-commerce buyers constitute a small minority of total visitors, and held-out buyers frequently exhibit sparse interaction histories, demanding imbalance-aware evaluation metrics and hybrid fallback recommendation strategies.
4. **Omnichannel Data Gap and Provenance Isolation:** Public e-commerce logs such as RetailRocket contain solely web clickstream events and lack real mobile-app or physical-store telemetry, necessitating a behaviorally calibrated synthetic generator whose events remain explicitly tagged as synthetic.
5. **Sequential Simulation Without Causal Overclaiming:** Formulating probabilistic Markov and Monte Carlo journey simulations for counterfactual what-if exploration while carefully framing outputs as model projections rather than empirical causal proof.
6. **Analytical vs. Operational Workload Separation:** Architecting storage and serving layers so analytical scans across millions of historical events do not block low-latency twin state updates or interactive event replay.

## 1.4 Objective of the Project

The planned objectives governing the complete project lifecycle (spanning Project Work-I design and Project Work-II implementation) are:

1. To formalize and implement a mutable Customer Digital Twin state model S(t) governed by a unified omnichannel event schema and four-tier data provenance rules.
2. To prepare the RetailRocket e-commerce dataset [1] in an analytical DuckDB store while enforcing point-in-time feature extraction for leakage-free future-purchase prediction.
3. To design and build an offline-indexed hybrid recommendation engine combining popularity baselines, item co-occurrence, category-hierarchy semantics, and active session context to mitigate catalog sparsity and cold-start limits.
4. To develop a probabilistic Markov and Monte Carlo journey simulation engine enabling baseline-versus-intervention counterfactual policy exploration across web, mobile, and physical-store touchpoints.
5. To integrate an asynchronous historical event replay worker, a parametric synthetic omnichannel generator, Flask REST and Server-Sent Events (SSE) APIs, SQLite twin-state persistence, and a React/TypeScript analytical dashboard.
6. To evaluate all predictive, recommendation, and simulation components using chronological holdouts, transparent baselines, automated integration tests, and explicitly documented limitations during Project Work-II.
