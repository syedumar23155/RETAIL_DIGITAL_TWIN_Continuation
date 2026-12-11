# M2 — Journey Engine Validation

## Split

The learned matrix training period ends before 2015-09-01. Validation/test events on or after 2015-09-01 contain 303,710 event rows and 1,290 distinct purchaser visitors.

## Session Sensitivity

| Gap | Population Browse→Exit | Population Browse→Cart | Transition support |
|---|---:|---:|---:|
| 15 minutes | 0.996789 | 0.000600 | 2,433,634 |
| 30 minutes | 0.994129 | 0.001211 | 2,433,632 |
| 60 minutes | 0.988654 | 0.002056 | 2,433,623 |

The 30-minute default is retained because it is the middle, defensible sessionization choice and is consistent with the original journey boundary. Fifteen-minute sessions are more exit-heavy; sixty-minute sessions include slightly more continued browsing and cart transitions.

## Baseline and Segment Comparison

- Population Browse→Exit: 0.994129
- Engaged Browser Browse→Exit: 0.983507

The conditioned matrix is materially less exit-heavy for Engaged Browser customers. A full held-out path-distance test remains future work because the current validation script has not yet computed TV or path-length distributions.

## Calibration

The saved Digital Twin buy probabilities were compared against is_buyer for 1,407,580 profiles:

- Brier score: 0.008294
- Buyers: 11,719

This is an overall calibration diagnostic, not a held-out XGBoost reliability curve. It also uses the final Digital Twin table rather than a time-separated test fold.

## Performance

An actual local 100-run Monte Carlo benchmark completed in 0.6343 seconds:

- 157.6 runs/second
- Seed: 2026
- Result in the benchmark run: 0 conversions, 100 inferred abandonments

## Limitations

- RetailRocket has no checkout event or item price.
- Session and abandonment states are inferred.
- Counterfactual multipliers are assumed, not causal.
- Full held-out transition-frequency, state-occupancy and path-length tests remain necessary.
- Semi-Markov dwell time is deferred until plain Markov is validated.
