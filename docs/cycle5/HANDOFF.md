# Cycle 5 Handoff

Updated: 2026-12-12
Branch: `improve/auto`

## Scope and source of truth

`docs/cycle5/MISSION_BRIEF.md` is missing. Cycle 5 scope is reconstructed from `00-reassessment.md`, `01-design-direction.md`, `02-simulation-adr.md`, `03-validation.md`, and the project brief supplied for this task. `docs/report/` and `docs/report_pw1/` are untouched.

## Milestone status

| Milestone | Status | Evidence / gap |
|---|---|---|
| M0 | Complete in history | `cycle5-m0`; reassessment and recorded baseline exist. |
| M1 | Complete in history | `cycle5-m1`; design direction, provenance system, shell evidence and improvement log. |
| M2 | Complete and verified | `7eea631`; corrected Unix-ms sessionization; temporal cutoff regression; validation artifacts regenerated. |
| M3 | Functional implementation complete; visual click-through not run | Learned simulator UI uses v2 API, matched-seed baseline/intervention, intervals, outcome distribution, sample path playback, assumptions and experiment history. Local route returned HTTP 200; visual check pending. |
| Research Layer (1–4 + Report Sync) | Complete and verified | `f1bc54c`, `a5e8ff8` (MAPIE split-conformal coverage `90.5248%` + Prediction Lab badge); `17b076a` (bootstrap CIs, 8-feature ablations, exact McNemar); `243b31b` (separate-protocol session recommender eval); `6ba0e65` (`PAPER_OUTLINE.md` traced to `CLAIM_LEDGER.md`); `REPORT_SYNC.md` updated. |
| M4 | Not started | Product milestones in `docs/ideas/PLAN_FROM_CLI.md` (M0 fixed; M1 A5 Credibility Meter, M2 A3 Stress-Tester, M3 B4 Shareable URLs/Evidence Pack, M4 B2 Ctrl+K Ask the Twin, M5 C1 Judge Mode) + remaining route redesign. |
| M5 | Not started | CI, Playwright E2E/accessibility, responsive screenshot capture, performance, architecture sync and final report remain open. |
| Step 4 industry layer | Ready to start | Begin reliability next: Pydantic models and request validation, generated OpenAPI/client, request IDs and consistent error envelopes. Then test pyramid, CI/Docker, UX, model ops, performance, supported showpieces and docs. |

## Current verification

- Raw DuckDB audit: Unix-ms timestamps, `2015-05-03 03:00:04.384` through `2015-09-18 02:59:47.788`; 23,018/1,348,521 within-visitor gaps are at most 1,800 ms, while 994,426 are at most 1,800,000 ms.
- `python docs/cycle5/revalidate.py`: completed; regenerates `03-validation.json` and `.md` from DuckDB using corrected thresholds. Corrected Browse→Exit at 15/30/60 minutes: 0.669105 / 0.655778 / 0.645929. The seeded runtime/outcomes are stored in the JSON artifact.
- `python -m pytest tests -q`: **15 passed**, one upstream anyio deprecation warning, 171.91 seconds (system Python 3.14; project virtual environments lack pytest).
- `npm.cmd run lint`: passed (exit 0).
- `npx.cmd tsc --noEmit`: passed (exit 0).
- `npm.cmd run build`: passed; client initial chunk is 231.11 kB gzip; 793.71 kB minified chunk warning remains.
- `git diff --check`: passed before docs finalization; rerun before each commit.
- Browser click-through/current screenshot capture: not run. Computer-use browser host reported unavailable. Existing untracked M3 screenshots are not verified and are not represented as fresh evidence.
- `docs/cycle5/REPORT_SYNC.md` records superseded session values; no exact matches were found by text search in `docs/report/`, `docs/report_pw1/`, or `final_internship_report/`.

## Working tree review

M2 correction and M3 source/documentation changes are pending commit. Runtime `backend/artifacts/twin_state.db` and `journey_experiments.jsonl` changes are generated local state, not source commits. Three unverified M3 screenshot files and `docs/ideas/PLAN_FROM_CLI.md` are untracked; preserve them without committing unless separately reviewed.

## Manual visual checks still needed

- Open `/simulator` at 360, 768, and 1440 px and verify controls and the baseline/intervention comparison remain readable.
- Confirm reduced-motion preference keeps sample paths static.
- Switch to an unavailable API and verify the error state and Retry action are clear.

## Resume plan

1. Commit the corrected engine, tests, generated validation, and audit trail; add a follow-up tag without moving the existing `cycle5-m2` tag.
2. Commit the M3 simulator implementation and tag M3 after its gates pass.
3. Start Step 4 reliability. Keep successful response semantics intact while validating inputs and adding generated schema/client support; add request IDs/errors as additive contract fields and update all consumers/changelog.
4. Add backend/frontend test pyramid, Playwright flows, responsive screenshot baselines, axe CI, Docker and one-command setup, then continue M4/M5/refinement in priority order.
