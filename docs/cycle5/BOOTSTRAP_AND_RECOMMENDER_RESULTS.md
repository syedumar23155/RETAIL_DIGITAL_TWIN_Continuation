# Bootstrap Confidence Intervals, Feature Ablation, and Paired Significance

## 1. Purchase Model — Temporal Holdout

- Protocol: Temporal point-in-time holdout (obs < 2015-09-01 -> purchase >= 2015-09-01)
- Complete holdout: `1,250,856` visitors (`227` buyers)
- Full-holdout XGBoost ROC-AUC: `0.758103` vs Heuristic (`cart_rate_flag == 1`) ROC-AUC: `0.689252`
- Exact McNemar (all `1,250,856` rows, calibrated cutoff): XGBoost-only correct `32,838`, Heuristic-only correct `62`, two-sided exact `p = 0.000e+00`
- Exact McNemar (buyers only, `n=227`): XGBoost-only hits `0`, Heuristic-only hits `62`, two-sided exact `p = 4.337e-19`
- Paired bootstrap (`B=200`, stratified sample `n=50,000` with all `227` buyers):
  - Sampled XGBoost ROC-AUC: `0.757915` (95% CI `[0.719961, 0.793350]`)
  - Sampled Heuristic ROC-AUC: `0.688991` (95% CI `[0.655632, 0.724964]`)
  - Difference (XGBoost − Heuristic): `0.066788` (95% CI `[0.034362, 0.097062]`, `p = 0.000000`)

### Feature Ablation Table (Median Imputation on Stratified Temporal Sample)

| Feature | Median Imputed | Ablated ROC-AUC | AUC Decrease | 95% Paired Bootstrap CI | Two-Sided p |
|---|---:|---:|---:|---:|---:|
| `total_views` | 1.0000 | 0.734416 | +0.023499 | [+0.011421, +0.040149] | 0.0000 |
| `engagement_score_clean` | 1.0000 | 0.735413 | +0.022502 | [+0.009680, +0.038921] | 0.0000 |
| `total_events_clean` | 1.0000 | 0.736788 | +0.021127 | [+0.011607, +0.034187] | 0.0000 |
| `engagement_percentile_clean` | 35.5000 | 0.744022 | +0.013893 | [+0.005899, +0.025451] | 0.0000 |
| `activity_ratio` | 0.0000 | 0.755855 | +0.002060 | [-0.008494, +0.013175] | 0.8000 |
| `cart_rate_flag` | 0.0000 | 0.756824 | +0.001091 | [+0.000292, +0.002421] | 0.0000 |
| `total_addtocarts` | 0.0000 | 0.760058 | -0.002143 | [-0.011580, +0.002452] | 0.4100 |
| `view_to_cart_rate` | 0.0000 | 0.763770 | -0.005855 | [-0.014404, -0.000703] | 0.0000 |

## 2. Recommender — Temporal Transaction Holdout

- Protocol: Temporal transaction holdout (train < 2015-09-01, test transactions >= 2015-09-01)
- Customers evaluated: `1,290` (`2,369` September transaction rows)
- Hybrid HitRate@10: `0.032558` vs Popularity HitRate@10: `0.030233`
- HitRate@10 paired bootstrap difference (`B=1000`): `+0.002174` (95% CI `[-0.003101, +0.007752]`, `p = 0.5020`)
- Hybrid MRR@10: `0.020909` vs Popularity MRR@10: `0.019986`
- MRR@10 paired bootstrap difference: `+0.000770` (95% CI `[-0.003743, +0.005212]`, `p = 0.6700`)
- Exact McNemar on per-customer hits: Hybrid-only hits `8`, Popularity-only hits `5`, two-sided exact `p = 0.5811`
- Catalog coverage: Hybrid `0.001446` vs Popularity `0.000043`
- Mean recommendation popularity (weighted pre-Sep interaction score): Hybrid `1641.7` vs Popularity `2007.1`

> **Protocol Boundary:** Separate protocol: do not compare directly with session-based next-session metrics.
