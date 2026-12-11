# Project Brief

## Product

Retail Digital Twin for Hyper-Personalized Customer Journey Simulation is a per-customer simulation platform built around the state:

`S(t) = Identity + Behavioral Memory + Current Session Context + Journey State + Predictive Output`

The backend ingests historical RetailRocket events, synthetic mobile/store streams, digital-twin state, purchase predictions, hybrid recommendations, and journey simulations. The React dashboard presents Executive Overview, Digital Twin Explorer, Cohort Explorer, Prediction Lab, Recommendation Intelligence, Journey Simulator, Model Observatory, and System Architecture views.

## North-Star Question

For a specific customer, what happens if the journey is changed before the action occurs, and how certain is the result?

## Pillars

- SEE: twin state and observed behavior
- PREDICT: likely customer outcomes
- EXPLAIN: model and recommendation reasons
- SIMULATE: baseline and intervention comparison
- TRUST: uncertainty and reproducible provenance

## Architecture

- Frontend: React 19, TypeScript, TanStack Router, Vite
- API: Flask
- Data: Pandas, NumPy, DuckDB, SQLite
- ML: scikit-learn, XGBoost
- Data source: RetailRocket event history plus clearly labeled synthetic channels

## Cycle 0 Scope

Cycle 0 establishes a read-only baseline: repository inventory, run instructions, test status, frontend build/lint status, API latency, screenshots, and claim reproduction status. It does not change product behavior.
