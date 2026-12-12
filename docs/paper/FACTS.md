# Verified Paper Facts Ledger (`docs/paper/FACTS.md`)

Every quantitative claim in `docs/paper/main.tex` traces to this ledger and its backing repository artifact. No pre-fix millisecond-bug simulation figures (`0.994129` Browse→Exit) are permitted anywhere in the paper.

## 1. Dataset & Schema Facts (`datasets/processed/retail_analytics.duckdb`)

| Fact | Verified Value | Source |
|---|---|---|
| Event log total rows (`events`) | `2,756,101` | DuckDB query + `docs/CLAIM_LEDGER.md` `[CL-1]` |
| Event breakdown | `2,664,312` `view`, `69,332` `addtocart`, `22,457` `transaction` | DuckDB query + `[CL-1]` |
| Temporal span | `2015-05-03 03:00:04.384` to `2015-09-18 02:59:47.788` (Unix ms) | DuckDB query + `docs/cycle5/03-validation.json` |
| Unique visitors (`digital_twins`) | `1,407,580` | DuckDB query + `[CL-2]` |
| Unique items / categories | `235,061` items / `1,669` `category_tree` rows | DuckDB query + `[CL-19]` |
| Observed buyers (`is_buyer == 1`) | `11,719` (`0.8326%`: `11,581` `Buyer` + `138` `Power Buyer`) | DuckDB query + `[CL-3]` |
| Segment counts | `Passive Visitor` `1,325,326` (`94.16%`), `Window Shopper` `43,389`, `Engaged Browser` `27,146`, `Buyer` `11,581`, `Power Buyer` `138` | DuckDB query + `[CL-2]` |
| Sparse visitors (`total_events <= 2`) | `1,207,552` (`85.79%`) | DuckDB query + `[CL-19]` |
| Missing observables | No session IDs, no item prices, no product titles, no checkout events, no abandonment reasons, no real mobile/store telemetry | `backend/api/simulator.py`, `docs/cycle5/00-reassessment.md` |

## 2. Purchase Propensity, Calibration, Ablation & Conformal (`evaluation_metrics.json`, `CONFORMAL_PREDICTION.json`, `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`)

| Fact | Verified Value | Protocol / Source |
|---|---|---|
| Temporal train/val pool | `876,306` train (`179` buyers), `219,077` val (`45` buyers); obs `< 2015-08-15`, target `Aug 15–31` | `backend/artifacts/evaluation_metrics.json` |
| Temporal test holdout | `1,250,856` visitors, `227` buyers (`0.0181%`); obs `< 2015-09-01`, target `>= 2015-09-01` | `evaluation_metrics.json`, `[CL-4, CL-11]` |
| XGBoost temporal champion | ROC-AUC `0.7581`, PR-AUC `0.0200`, Precision `0.0437`, Recall `0.1322`, F1 `0.0657`, Acc `0.9993`, Calibrated cutoff `0.0099` (`raw 0.98`, `scale_pos_weight = 4894.5642`) | `evaluation_metrics.json`, `[CL-4]` |
| Probability calibration | Raw Brier `0.129546` → Calibrated Brier `0.000181`, LogLoss `0.001545`; full-population diagnostic Brier `0.008294` (`1,407,580` profiles) | `evaluation_metrics.json`, `03-validation.json`, `[CL-4, CL-18]` |
| Temporal 5-fold CV (train pool) | Mean ROC-AUC `0.7695 ± 0.0478` (`[0.8412, 0.7803, 0.7009, 0.7883, 0.7367]`) | `evaluation_metrics.json` |
| Temporal baselines | Heuristic (`cart_rate_flag == 1`): ROC-AUC `0.6893`, PR-AUC `0.0012`, P `0.0027`, R `0.4053`, F1 `0.0054`; LogReg `0.7671`; RF `0.6994`; GB `0.6971` | `evaluation_metrics.json` |
| Quarantined lifetime-leakage split | Random 70/15/15 (`211,137` test, `1,758` buyers): ROC-AUC `0.9740`, PR-AUC `0.3779`, P `0.3047`, R `0.8726`, F1 `0.4516` | `previous_lifetime_split` in `evaluation_metrics.json`, `[CL-8]` |
| Paired bootstrap (`B=200`, `50k` sample, `227` buyers) | XGBoost `0.7579` (`[0.7200, 0.7934]`) vs Heuristic `0.6890` (`[0.6556, 0.7250]`), diff `+0.0668` (95% CI `[+0.0344, +0.0971]`, `p=0.0000`) | `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`, `[CL-12]` |
| Exact McNemar (`1,250,856` rows) | All rows: XGBoost-only `32,838` vs Heuristic-only `62` (`p=0.000e+00`); Buyers-only (`n=227`): `0` vs `62` (`p=4.337e-19`) | `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`, `[CL-13]` |
| Feature ablations (median imputation) | `total_views` `+0.0235`, `engagement_score_clean` `+0.0225`, `total_events_clean` `+0.0211`, `engagement_percentile_clean` `+0.0139`, `activity_ratio` `+0.0021` (`p=0.80`), `cart_rate_flag` `+0.0011`, `total_addtocarts` `-0.0021` (`p=0.41`), `view_to_cart_rate` `-0.0059` | `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| MAPIE split-conformal (`lac`, `90%`) | `219,076` calibration rows; `1,250,856` test rows (`227` buyers); Empirical coverage `90.5248%`; `1,247,939` singleton, `0` both-label, `2,917` empty sets | `CONFORMAL_PREDICTION.json`, `[CL-11]` |

## 3. Hybrid Recommender Under Two Non-Comparable Protocols

| Fact | Verified Value | Protocol / Source |
|---|---|---|
| Protocol 1 (Temporal Transaction Holdout) | Train `< 2015-09-01`, test transactions `>= 2015-09-01` (`1,290` buyers, `2,369` tx; `98` with pre-Sep collab signal) | `evaluation_metrics.json`, `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| Protocol 1 Legacy vs Seeded (`seed=2026`) | Legacy unseeded: Hybrid `0.0341` (`44` hits) vs Pop `0.0302` (`+12.9%`, `NDCG@10=0.0177`, `Cov=0.0015`). Seeded (`seed=2026`, `B=1000`): Hybrid `0.0326` vs Pop `0.0302` (`+0.0022`, CI `[-0.0031, +0.0078]`, McNemar `8 vs 5`, `p=0.5811`, **non-significant**; MRR `0.0209` vs `0.0200`; Cov `0.001446` vs `0.000043`; ARP `1641.7` vs `2007.1`) | `[CL-6, CL-7, CL-14]` |
| Protocol 2 (Session-Based Next-Session, Separate) | `303,710` Sep events, `1,800 s` (`1,800,000 ms`) gap, `16,281` multi-session visitors, `28,023` next-session pairs (`235,061` catalog items) | `SESSION_RECOMMENDER_EVAL.json`, `[CL-15, CL-16]` |
| Protocol 2 Results | Hybrid `HitRate@10 = 0.009920` vs Pop `0.008457` (`+0.001457`, CI `[+0.000481, +0.002374]`, McNemar `120 vs 79`, `p=4.455e-03`); `MRR@10 = 0.004279` vs `0.005662` (`-0.001385`); `Cov = 0.004241` (`997` items) vs `0.000043` (`10` items); `ARP = 1608.7` vs `2007.1` (`19.9%` lower popularity bias) | `SESSION_RECOMMENDER_EVAL.json`, `[CL-15, CL-16]` |

## 4. Sessionized Markov Journey Engine (`docs/cycle5/03-validation.json`)

| Fact | Verified Value | Source |
|---|---|---|
| Chronological holdout (`>= 2015-09-01`) | `303,710` events, `1,290` distinct transaction visitors | `03-validation.json` |
| Session gap sensitivity (`Browse->Exit` / `Browse->Cart` / transitions) | `15 min`: `0.669105 / 0.017465 / 2,405,558`; `30 min`: `0.655778 / 0.017312 / 2,390,759`; `60 min`: `0.645929 / 0.017151 / 2,379,351` | `03-validation.json`, `[CL-17]` |
| Segment conditioning (`30 min`) | Population `Browse->Exit = 0.655778` vs `Engaged Browser = 0.249496` | `03-validation.json`, `[CL-17]` |
| Seeded MC benchmark (`seed=2026`, `N=100`, `maxSteps=15`) | `0.045734 s` (`2,186.57 paths/s`), `28` converted / `63` abandoned / `9` horizon | `03-validation.json`, `[CL-18]` |
| Held-out Sep observed vs MC occupancy (`1,800 s`, `201,751` obs sessions vs `2,000` MC) | Observed `{Browse 0.5782, Cart 0.0137, Purchase 0.00301, Exit 0.4051}`, mean len `1.445`; MC `{0.5928, 0.0113, 0.00297, 0.3929}`, mean len `1.526` | `docs/paper/data/paper_metrics.json` (`fig5`) |
| Assumed policies on `C-1150086` (`Power Buyer`, `N=500`, `seed=2026`) | `NONE` `25.4%` (`[21.8, 29.4]`); `RE_ENGAGEMENT` (`ASSUMED`) `26.6%` (`[22.9, 30.6]`); `DISCOVERY` (`ASSUMED`) `32.0%` (`[28.1, 36.2]`); `RECOMMENDATION` (`ASSUMED`) `27.2%` (`[23.5, 31.3]`) | `docs/paper/data/paper_metrics.json` (`fig6`) |

## 5. Software & Hardware Environment (Observed)

- OS: `Windows-11-10.0.26200-SP0`, CPU: `Intel64 Family 6 Model 142 Stepping 10, GenuineIntel`
- Python `3.14.0`, `xgboost 3.2.0`, `scikit-learn 1.9.0`, `duckdb 1.5.6`, `mapie 1.6.0`, `scipy 1.17.1`, `pandas 3.0.3`, `numpy 2.4.6`, `matplotlib 3.11.0`
- LaTeX compiler (`pdflatex`/`xelatex`/`bibtex`): **Not installed** on this workstation (compile via Overleaf or MiKTeX).
