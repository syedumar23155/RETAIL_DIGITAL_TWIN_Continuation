# Claim Ledger

| Claim | Value | Dataset/Method | Status | Evidence |
|---|---:|---|---|---|
| Historical event count | 2,756,101 | RetailRocket event log | Reproduced | Live overview payload and integration fixtures |
| Unique visitor profiles | 1,407,580 | Digital-twin DuckDB table | Reproduced | Integration test `test_temporal_scores_are_served_from_duckdb` |
| Observed buyers | 11,719 | Historical transaction identities | Reproduced | Live overview payload |
| Temporal XGBoost champion ROC-AUC | 0.7581 | Temporal point-in-time split | Reproduced | Live overview and evaluation metrics artifact |
| Temporal champion accuracy | 0.9993 | Historical V2 temporal test | Unverified in the live Cycle 0 model bundle | Existing report/documentation claim |
| Temporal recommender HitRate@10 | 0.0341 | May-August prior period, September 2015 transactions | Reproduced in existing artifact loader | Integration and research payload |
| Popularity baseline HitRate@10 | 0.0302 | Same temporal holdout | Reproduced in existing artifact loader | Integration and research payload |
| 5-fold reference ROC-AUC | 0.9740 | Reference claim; 5-fold CV protocol | Unverified | No Cycle 0 command reproduced this exact claim |
| 5-fold reference accuracy | 0.9824 | Reference claim; 5-fold CV protocol | Unverified | No Cycle 0 command reproduced this exact claim |
| 5-fold reference recall | 87.26% | Reference claim; 5-fold CV protocol | Unverified | No Cycle 0 command reproduced this exact claim |
| MAPIE split-conformal coverage | 90.5248% | 90% confidence; LAC conformity; 1,250,856-row temporal holdout; 227 purchasers | Reproduced | `docs/cycle5/CONFORMAL_PREDICTION.json` |
