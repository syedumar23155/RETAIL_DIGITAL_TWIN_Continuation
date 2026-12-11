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
