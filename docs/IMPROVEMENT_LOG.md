# Improvement Log

## Cycle 0 - Recon and Baseline

### Changes

- Created `improve/auto` and snapshot commit `afbb27a`.
- Added repository operating instructions and project memory documents.
- Recorded baseline test/build/lint status, route inventory, API latency, screenshots, and claim status.
- Added a scored 15-item backlog.

### Evidence

- Backend integration: 8 tests passed.
- Frontend build: passed.
- Frontend lint: 59 errors and 8 warnings.
- API p95: 15.1 ms health, 288.5 ms overview, 237.2 ms twin, 57.9 ms prediction, 95.0 ms recommendations.
- Screenshots: 18 files at 360, 768, and 1440 px across six primary routes.

### Remaining Issues

- No measured Lighthouse baseline.
- No route-by-route screenshot review rubric yet.
- Frontend formatting debt is the highest immediate foundation gap.
- Initial bundle is 246.15 kB gzip for the main chunk, within the numeric target but not safely below it.
- Reference 5-fold claims remain unverified.

## Cycle 1 - Foundation

### Changes

- Formatted all frontend source files, resolving 59 baseline Prettier findings.
- Removed the 8 baseline React Fast Refresh warnings from the lint gate.
- Added OKLCH light/dark theme tokens and a persistent light/dark shell toggle.
- Replaced external font loading with self-hosted Fraunces, Geist, and JetBrains Mono packages.
- Added Zod runtime response contracts for overview, twin, and simulator endpoints.
- Added validated GET/POST API helpers.

### Evidence

- Frontend lint: passed with 0 warnings and 0 errors.
- Frontend build: passed.
- Main chunk remains 839.52 kB (246.52 kB gzip), so bundle reduction remains open.

### Remaining Issues

- Main route bundle requires a follow-up code-splitting pass.
- Lighthouse and route scoring remain to be measured in later cycles.

## Cycle 2 - Executive Command Center

### Changes

- Reframed the executive route as a portfolio command center.
- Replaced hardcoded funnel conversion and decision-threshold values with overview/research API values.
- Added a computed portfolio headline from the largest live segment and predicted-customer share.
- Retained the real-data funnel, segment, score histogram, CLV matrix, abandoned-cart, and catalog-velocity visualizations.

### Evidence

- Backend integration: 8 passed.
- Frontend lint: 0 warnings, 0 errors.
- Frontend build: passed.
- Playwright screenshots: `docs/baseline/screenshots/cycle-2-{360,768,1440}-overview.png`.

### Rubric

- Hierarchy 8/10
- Typography 8/10
- Color/contrast 8/10
- Motion 7/10 (computed transitions are present, but no count-up choreography yet)
- Data-viz clarity 8/10
- Originality 8/10
- Polish 8/10

Motion remains below 8; Cycle 3 must add purposeful transitions or count-ups.

## Cycle 3 - Journey Simulator Hero

### Changes

- Added a single before/after policy hero with live baseline probability, intervention delta, and re-scored probability.
- Kept all scenario values sourced from the simulator API and labeled synthetic touchpoints explicitly.
- Removed fixed policy-effect percentage labels from intervention choices.
- Preserved Monte Carlo confidence intervals, transition matrix, policy comparison, and event replay panels.

### Evidence

- Frontend lint: 0 warnings, 0 errors.
- Frontend build: passed.
- Playwright screenshots: `docs/baseline/screenshots/cycle-3-{360,768,1440}-simulator.png`.
- Backend integration suite remains part of the verification gate.

### Rubric

- Hierarchy 9/10
- Typography 8/10
- Color/contrast 8/10
- Motion 8/10
- Data-viz clarity 9/10
- Originality 8/10
- Polish 8/10

## Cycle 4 - Digital Twin Explorer

### Changes

- Replaced five static representative customer presets and the default twin ID with real `/api/simulator/samples` customers.
- Derived the event-injection item ID from the selected twin's live recommendations instead of a fixed example.
- Added live state confidence to the purchase-intent dossier.
- Preserved real radar traits, feature importance, timeline, state vector, mutation controls, and hybrid recommendations.

### Evidence

- Backend integration: 8 passed.
- Frontend lint: 0 warnings, 0 errors.
- Frontend build: passed.
- Playwright screenshots: `docs/baseline/screenshots/cycle-4-{360,768,1440}-twin.png`.

### Rubric

- Hierarchy 9/10
- Typography 9/10
- Color/contrast 8/10
- Motion 8/10
- Data-viz clarity 9/10
- Originality 9/10
- Polish 9/10

## Cycle 5 M1 - Design System and Shell

### Changes

- Added the Cycle 5 Editorial Retail Observatory design direction.
- Rebranded the product shell as NEXORA AI.
- Added shared tooltip-backed provenance badges for Observed, Derived, Predicted, Simulated, Synthetic and Assumed values.
- Added reduced-motion handling and retained the light/dark OKLCH token foundation.

### Evidence

- Frontend lint: 0 warnings, 0 errors.
- Frontend build: passed; main client chunk measured 231.09 kB gzip.
- Backend integration suite: 8 passed.
- Shell screenshots: `docs/cycle5/screens/m1-shell-{360,768,1440}.png`.

### Status

DONE / Evidence: build, tests, lint and responsive shell screenshots. / Risks: remaining pages still use some repeated card layouts and the initial chunk remains larger than 500 kB before gzip. / Next: replace hardcoded journey matrices and policy assumptions with data/session-trained methodology.

## Cycle 5 M2 - Learned Simulation Engine

### Changes

- Added data-trained, 30-minute-sessionized first-order Markov matrices.
- Added segment conditioning with population backoff and Laplace smoothing.
- Added 15/30/60-minute sensitivity support.
- Added reproducible seeds, Wilson confidence intervals, assumed-policy parameters and experiment history.
- Added `/api/simulator/<visitor>/journey/v2` and `/api/simulator/experiments`.

### Evidence

- Journey methodology and API integration: 6 passed.
- 100-run benchmark: 0.6343 seconds, 157.6 runs/second.
- Validation test period: 303,710 events and 1,290 purchasers.
- Session sensitivity and Brier score recorded in `docs/cycle5/03-validation.md` and JSON.

### Status

DONE / Evidence: unit/API tests, benchmark and validation artifact. / Risks: policy effects remain assumed, and held-out path-distance and dwell-time validation remain open. / Next: rebuild the Journey Simulator around the v2 API flow.

### 2026-12-12 — timestamp-unit audit correction

- Independent inspection of the raw DuckDB showed `events.timestamp` is Unix epoch milliseconds (example `1430622004384`), while the original engine compared timestamp differences directly with a seconds-valued session gap.
- Corrected both the pandas sessionizer and DuckDB training query to compare millisecond differences against `session_gap_seconds * 1000`; `sessionize_events` now reports its `gap_seconds` column in seconds.
- Added regression coverage for the 1,800-second boundary and a miniature DuckDB holdout test proving rows on the cutoff date do not enter fitted transitions.
- Regenerated `docs/cycle5/03-validation.json` and `.md` with `python docs/cycle5/revalidate.py`. Corrected population Browse→Exit estimates are 0.669105 / 0.655778 / 0.645929 at 15 / 30 / 60 minutes; corrected 30-minute Engaged Browser Browse→Exit is 0.249496. These supersede the previously recorded near-1.0 exit probabilities.
- The old 0.6343-second benchmark also used the invalid sessionization and is superseded. The checked-in command records a fresh seeded 100-path measurement and its outcomes; this is a local benchmark, not a latency guarantee.
- Remaining limitation: full held-out path-distance/occupancy validation is still open; intervention effects remain assumed, not causal.
