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
| XGBoost vs heuristic ROC-AUC difference (paired bootstrap) | +0.0668 | B=200 paired bootstraps (seed 2026) on 50,000-row stratified temporal sample (227 buyers); 95% CI [+0.0344, +0.0971], p=0.0000 | Reproduced | `docs/cycle5/BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| XGBoost vs heuristic McNemar (all temporal rows) | 32,838 vs 62 | Exact two-sided McNemar on 1,250,856 temporal holdout rows (calibrated cutoff), p=0.000e+00 | Reproduced | `docs/cycle5/BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| Temporal recommender vs popularity (seeded) | 0.0326 vs 0.0302 | HitRate@10 on 1,290 Sep-2015 buyers (seed 2026); 95% bootstrap diff CI [-0.0031, +0.0078], McNemar 8 vs 5, p=0.5811 (non-significant) | Reproduced | `docs/cycle5/BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| Session-based recommender HitRate@10 vs popularity (separate protocol) | 0.009920 vs 0.008457 | 28,023 Sep-2015 next-session pairs (16,281 multi-session visitors, 30-min gap); McNemar 120 vs 79, p=4.455e-03; MUST NOT compare with temporal holdout | Reproduced | `docs/cycle5/SESSION_RECOMMENDER_EVAL.json` |
| Session-based recommender MRR@10, coverage & ARP | MRR 0.004279 vs 0.005662; Cov 0.004241 vs 0.000043; ARP 1608.7 vs 2007.1 | Same separate next-session protocol (997 vs 10 items, 19.9% lower popularity concentration) | Reproduced | `docs/cycle5/SESSION_RECOMMENDER_EVAL.json` |
