# Copilot Instructions

Treat this repository as a production-oriented research product. Preserve real data provenance, temporal methodology, and existing behavior.

## Operating Rules

- Do not fabricate metrics or model behavior. UI values must originate in API responses or clearly labeled reference claims.
- Synthetic mobile and physical-store channels must be labeled synthetic.
- Simulated uplift is model-based, not causal evidence.
- Never present a model number without its evaluation protocol.
- Never overwrite data or model artifacts. Train challengers with versioned filenames and keep champions unchanged.
- Make the smallest complete change; add tests for behavior that is introduced or corrected.
- Work on `improve/auto`; preserve git history and do not use destructive git commands.

## Evidence

- Conversion model: use 5-fold CV labeling.
- Recommender: use temporal holdout, train before 1 September 2015.
- Project claims must be recorded in `docs/CLAIM_LEDGER.md`.
- Progress and baseline evidence must be recorded in `docs/IMPROVEMENT_LOG.md` and `docs/BASELINE.md`.
