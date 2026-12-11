# Cycle 0 Baseline

Recorded: 2026-12-11

## Repository State

- Branch: `improve/auto`
- Snapshot commit: `afbb27a`
- Working tree baseline: clean before Cycle 0 documentation
- Main implementation: Flask backend and TanStack/Vite frontend

## How to Run

Backend:

```powershell
$env:ADMIN_USERNAME="adminuser"
$env:ADMIN_PASSWORD="<configured-at-least-12-character-password>"
$env:AUTH_SECRET="<configured-32-byte-secret>"
python -m backend.app
```

Frontend:

```powershell
Set-Location frontend\twinretailai-main
npm.cmd run dev -- --host 127.0.0.1 --port 3000
```

The backend expects port 5000. API routes require bearer authentication except health, login, and OpenAPI.

## Test Status

- `python -m pytest tests/test_integration.py -q`: 8 passed, 1 warning
- Frontend `npm.cmd run build`: passed
- Frontend `npm.cmd run lint`: failed with 59 Prettier errors and 8 Fast Refresh warnings (67 findings)
- Warning: build reports a 838.51 kB (246.15 kB gzip) main client chunk and recommends code splitting

## Frontend Bundle

- Main client chunk: 838.51 kB; 246.15 kB gzip
- CSS: 96.70 kB; 15.99 kB gzip
- Route chunks are currently split, but the initial main chunk is above the stated 250 kB gzip target
- Route-level build completed successfully

## API Baseline

Five authenticated or public samples per route:

| Endpoint | Samples OK | p50 | p95 |
|---|---:|---:|---:|
| `GET /api/health` | 5/5 | 15.0 ms | 15.1 ms |
| `GET /api/overview` | 5/5 | 277.7 ms | 288.5 ms |
| `GET /api/twin/1150086` | 5/5 | 181.0 ms | 237.2 ms |
| `GET /api/prediction/1150086` | 5/5 | 44.6 ms | 57.9 ms |
| `GET /api/recommendations/1150086` | 5/5 | 87.3 ms | 95.0 ms |

All measured GET endpoints satisfy the `<1000 ms p95` gate. The unauthenticated `GET /api/simulator/1150086` probe is not a valid endpoint usage; journey simulation uses POST routes and was covered by the integration suite.

## Route Screenshots

Baseline screenshots were captured from the running app at 360, 768, and 1440 px:

- [Executive Overview](/docs/baseline/screenshots/1440-overview.png)
- [Digital Twin](/docs/baseline/screenshots/1440-twin.png)
- [Prediction Lab](/docs/baseline/screenshots/1440-prediction.png)
- [Recommendation Intelligence](/docs/baseline/screenshots/1440-recommendations.png)
- [Journey Simulator](/docs/baseline/screenshots/1440-simulator.png)
- [Model Observatory](/docs/baseline/screenshots/1440-research.png)

Complete width coverage: [360 px](../baseline/screenshots), [768 px](../baseline/screenshots), [1440 px](../baseline/screenshots).

## Lighthouse

Not claimed: Lighthouse was not run during Cycle 0. A route-by-route Lighthouse baseline remains a required follow-up measurement.

## Reference Claim Status

- 2,756,101 events / 1,407,580 profiles: reproduced in integration and live overview output
- 11,719 purchasers: reproduced in live overview output
- Temporal XGBoost ROC-AUC: live overview served 0.7581; exact claim label in the UI is temporal XGBoost
- Recommender temporal result: integration suite asserts the recommendation metrics loader and research payload
- Reference 5-fold 0.9740 / 0.9824 / 87.26% claim: unverified during Cycle 0; the existing artifact identifies a temporal re-evaluation rather than that reference result
