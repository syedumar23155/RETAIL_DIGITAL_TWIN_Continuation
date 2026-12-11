# Chapter 4: Tools

## 4.1 Programming Languages and Runtime

To support both statistical machine learning and responsive interactive visualization within a clean modular codebase, we selected a dual-language technology stack:

- **Python:** Planned as the core language for data engineering, DuckDB ingestion, point-in-time feature extraction, machine-learning model training, Markov and Monte Carlo simulation logic, SQLite twin persistence, and Flask API services.
- **TypeScript and JavaScript:** Planned for developing a strictly typed, component-based web interface with predictable API schema validation.

Exact interpreter, Node runtime, and pinned library versions will be locked in environment specifications when Project Work-II implementation begins.

## 4.2 Data Processing, Machine Learning, and Simulation

For offline dataset preparation, tabular feature pipelines, predictive modeling, and stochastic journey simulation, we selected the following Python scientific libraries:

- **pandas and NumPy:** Planned for vectorized tabular operations, 30-minute session windowing, chronological split slicing, and numerical transition-matrix computations.
- **scikit-learn:** Planned for baseline classification models (Logistic Regression, Random Forest, Gradient Boosting), probability calibration curves, and imbalance-aware metrics (PR-AUC, ROC-AUC, precision, recall, F1, Brier score).
- **XGBoost:** Planned as a candidate gradient-boosted decision-tree classifier for point-in-time purchase propensity modeling.
- **Matplotlib and Seaborn:** Planned for offline exploratory analysis and diagnostic plots inside research notebooks during implementation.
- **Jupyter and IPython:** Planned for reproducible exploratory workflows and leakage verification prior to modularizing code into backend services.

## 4.3 Backend, Storage, and Interface Frameworks

To keep analytical queries responsive while supporting stateful event replay and interactive scenario visualization, we decided on the storage, API, and frontend technologies summarized alongside our full planned stack in Table 4.1.

**Table 4.1: Planned technology stack, functional roles, and selection rationale**

| Category | Selected Technologies | Planned Functional Role & Rationale |
|---|---|---|
| Core Languages | Python, TypeScript / JavaScript | Python for data/ML/backend pipelines; TypeScript for type-safe frontend components |
| Data & ML Pipeline | pandas, NumPy, scikit-learn, XGBoost | Vectorized sessionization, point-in-time features, calibration, and tree/linear baselines |
| Analytical & Operational Storage | DuckDB, SQLite | DuckDB for columnar OLAP over ~2.75M events; SQLite for durable twin state `S(t)` and event logs |
| API & Streaming Backend | Flask, Flask-CORS, Server-Sent Events (SSE) | Lightweight REST endpoints, OpenAPI spec, auth middleware, and unidirectional live state deltas |
| Frontend Architecture | React, Vite, TanStack Router, TanStack Query | Modular SPA routing, server-state caching, and rapid development builds |
| UI & Visualization | Tailwind CSS, Radix UI, Recharts, Lucide Icons | Accessible controls, responsive analytical dashboards, and interactive journey/metric charts |
| Testing & Code Quality | pytest, ESLint, Prettier, Browser E2E Checks | Automated API/leakage/persistence verification, static linting, and UI flow validation |

## 4.4 Planned Development, Testing, and Verification Tools

To prevent regressions and ensure every architectural rule holds once development starts, we planned a verification-first engineering workflow:

- **pytest:** Planned for automated unit and integration tests covering API health, OpenAPI contract validity, authentication enforcement, structured error codes, SQLite state persistence across restarts, DuckDB query parity, strict point-in-time leakage boundaries, and Markov confidence-interval behavior.
- **ESLint and Prettier:** Planned to enforce consistent TypeScript code standards and static type/lint hygiene across all frontend modules.
- **Browser End-to-End Verification:** Planned during final frontend integration to verify live dashboard rendering, SSE event streaming, search filtering, and simulator interactions against running backend services.

No test suites, benchmarks, or builds have been executed at this Project Work-I stage, as software implementation has not commenced.
