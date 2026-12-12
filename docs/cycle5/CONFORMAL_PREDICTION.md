# Conformal Purchase Prediction

## Method

MAPIE `SplitConformalClassifier` with the `lac` conformity score was fitted against the saved temporal XGBoost bundle.

The conformal calibration uses a 219,076-row 20% split of the 2015-08-15 temporal calibration pool. Empirical coverage is measured on the separate 1,250,856-row temporal holdout, containing 227 purchasers.

## Reproduced Result

- Confidence level: 90%
- Empirical coverage: 90.5248%
- Singleton prediction sets: 1,247,939
- Both-label prediction sets: 0
- Empty prediction sets: 2,917
- Conformity score: `lac`
- Status: Reproduced

This is marginal coverage under a temporal point-in-time holdout. It is not a guarantee for a future distribution or a causal interval.

## API/UI

`GET /api/prediction/{visitorId}` includes:

- `conformal.confidenceLevel`
- `conformal.empiricalCoverage`
- `conformal.testRows`
- `conformal.testBuyers`
- `conformal.predictionSet`
- `conformal.method`

The Prediction Lab displays the per-customer set and the temporal-holdout coverage badge.

## Artifact

- `backend/artifacts/conformal_xgb_temporal.pkl`
- `docs/cycle5/CONFORMAL_PREDICTION.json`
- `research/run_conformal_prediction.py`
