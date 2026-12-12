# M2 — Simulation Methodology ADR

## Status

Accepted for implementation.

## Context

RetailRocket provides visitor ID, item ID, event type and timestamp. It does not provide session ID, item price, checkout events or abandonment reasons. The current journey engine uses hardcoded segment transition matrices and assumed intervention multipliers.

## Options Compared

| Approach | Suitability | Data need | Cost | Interpretability | Validation |
|---|---|---|---|---|---|
| First-order Markov | Good | High-quality event sequences | Low | High | Direct transition/path tests |
| Semi-Markov | Moderate | Reliable dwell-time sequences | Medium | Medium | Dwell distributions and likelihood |
| Agent-based | Poor | Behavioral rules and causal effects | High | Medium | Hard to identify |
| Monte Carlo | Good as uncertainty method | A base stochastic model | Low-medium | High | Sampling and bootstrap checks |
| Discrete-event | Poor for this dataset | Explicit queue/process timing | High | Medium | Limited support |

## Decision

Use a first-order Markov journey model over derived states:

`Browse -> Cart -> Purchase` and inferred `Exit`.

Sessions are split at 30 minutes of inactivity. Sensitivity checks are 15 and 60 minutes. RetailRocket's `timestamp` column is Unix epoch milliseconds, so configured session gaps in seconds must be multiplied by 1,000 before comparison. Application-reported gap values remain in seconds. Cart abandonment is inferred only when a session ends after Cart with no Purchase. No checkout state or revenue is created.

Transition probabilities will be conditioned on Digital Twin segment and estimated from the train period only. Sparse segments and zero-history customers fall back to segment support, then population priors.

Laplace smoothing will prevent zero-support transitions. Minimum support rules must be visible in the output.

Monte Carlo will be used to quantify distributions and Wilson/empirical intervals. It does not make the assumed intervention effects causal.

Semi-Markov dwell times are deferred until validation shows a measurable gain. Discrete-event and full agent-based simulation are rejected.

## Interventions

Each intervention acts on named transition parameters:

- Re-engagement reduces inferred Exit probability from a Cart state.
- Recommendation policy increases Cart probability from Browse.
- Discovery policy increases Browse-to-Browse depth.

Where no experiment or causal effect is available, parameters are `Assumed` and the UI/API must label the result as hypothetical scenario analysis.

## Randomness and Reproducibility

NumPy generators are seeded. An explicit seed is stored in experiment records. The same configuration and seed must produce identical outcome counts and sample paths.

## Consequences

- The existing hardcoded matrices cannot be described as learned evidence.
- Event-level item and channel simulations remain synthetic.
- Path analysis is valid only as a model-based counterfactual, not as observed customer behavior or causal uplift.
