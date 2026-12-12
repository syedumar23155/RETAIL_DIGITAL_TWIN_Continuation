# NEXORA AI — IEEE-Style Research Paper Outline

> **Strict Ledger Traceability Rule:** Every quantitative figure in this outline maps directly to an entry in `docs/CLAIM_LEDGER.md` (cited as `[CL-#]`) and its backing JSON artifact in `docs/cycle5/` or `backend/artifacts/`. Unverified legacy figures (`0.9740` lifetime-leakage ROC-AUC `[CL-8]`, `0.9993` accuracy `[CL-5]`) are explicitly quarantined as historical counterexamples.

---

## Title (Working)

**NEXORA AI: Leakage-Free Customer Digital Twins, Split-Conformal Uncertainty, and Sessionized Markov Counterfactuals for Sparse E-Commerce Streams**

---

## Abstract

E-commerce event logs exhibit extreme class imbalance and cold-start sparsity: in the RetailRocket corpus, `2,756,101` clickstream events across `1,407,580` visitors yield only `11,719` observed purchasers (`0.83%`) `[CL-1, CL-2, CL-3]`. Standard random train-test splits inflate purchase-prediction ROC-AUC to `0.9740` via same-window lifetime leakage `[CL-8]`. We present **NEXORA AI**, an open, provenance-tagged customer digital twin architecture combining: (1) a point-in-time temporal XGBoost propensity classifier (`ROC-AUC = 0.7581`, calibrated temporal `Brier = 0.000181` vs `0.6893` heuristic `[CL-4, CL-12]`) with MAPIE split-conformal prediction sets (`90.5248%` empirical marginal coverage at `90%` nominal confidence over `1,250,856` holdout visitors `[CL-11]`); (2) an IDF-dampened hybrid recommender evaluated under two strictly separated protocols—a September transaction holdout (`HitRate@10 = 0.0326` vs `0.0302` popularity, `p = 0.5811`, non-significant `[CL-14]`) and a September next-session interaction holdout (`HitRate@10 = 0.009920` vs `0.008457`, `p = 4.455e-03`, with `19.9%` lower popularity concentration `[CL-15, CL-16]`); and (3) a 30-minute sessionized first-order Markov journey engine (`Browse -> Cart -> Purchase / Exit`) with seeded Monte Carlo Wilson intervals and explicit `ASSUMED` vs `DERIVED` provenance boundaries `[CL-17, CL-18]`.

---

## I. Introduction

1. **Problem Statement:** Real-world retail logs lack explicit session boundaries, item prices, checkout states, and abandonment reasons, while `94.16%` of RetailRocket visitors fall into the `Passive Visitor` segment and `85.79%` emit `<= 2` events `[CL-2, CL-19]`.
2. **Failure Mode Addressed (Temporal Leakage):** Evaluating lifetime aggregate features on random splits leaks future transaction signals (`0.9740` ROC-AUC `[CL-8]`), creating dangerous overconfidence in production targeting.
3. **Contributions:**
   - **C1 (Temporal Digital Twin & Calibration):** Strict pre-cutoff feature extraction (`obs < 2015-09-01`) with analytic prior-shift calibration (`scale_pos_weight = 4894.56`) and MAPIE `lac` split-conformal prediction sets `[CL-4, CL-11, CL-12]`.
   - **C2 (Statistical Rigor & Protocol Separation):** Paired bootstrap CIs (`B=200` model, `B=1000` recommender), median-imputation feature ablations, exact McNemar tests, and strict separation between transaction-only temporal holdout and session-based next-session evaluation `[CL-12, CL-13, CL-14, CL-15, CL-16]`.
   - **C3 (Honest Counterfactual Simulation):** Millisecond-accurate 30-minute sessionization (`Browse -> Exit = 0.655778` population vs `0.249496` `Engaged Browser`) paired with provenance-labeled (`Observed`, `Derived`, `Predicted`, `Simulated`, `Assumed`) scenario controls `[CL-17, CL-18]`.

---

## II. Related Work

1. **Customer Digital Twins & Stateful Representation:** Contrast static RFM dashboards with stateful transition models $S_{t+1} = U(S_t, e_t)$ over DuckDB + SQLite stores.
2. **Leakage & Temporal Evaluation in Clickstream Prediction:** Discuss why random splits overestimate conversion models under extreme imbalance (`227 / 1,250,856 = 0.0181%` temporal target rate `[CL-11, CL-12]`) and motivate point-in-time observation windows.
3. **Distribution-Free Uncertainty via Split Conformal Prediction:** Cite Vovk et al. / MAPIE `SplitConformalClassifier` (`lac` conformity score) for finite-sample marginal coverage guarantees without distributional assumptions `[CL-11]`.
4. **Popularity Bias & Protocol Separation in Session-Aware Recommendation:** Distinguish transaction-level future purchase holdouts `[CL-6, CL-7, CL-14]` from next-session interaction evaluation `[CL-15, CL-16]`, reporting Average Recommendation Popularity (ARP) and catalog coverage alongside HitRate and MRR.

---

## III. System & Modeling Methodology

1. **Data Pipeline & Provenance Taxonomy (`datasets/processed/retail_analytics.duckdb`):**
   - RetailRocket event log: `2,756,101` events (`2,664,312` views, `69,332` add-to-carts, `22,457` transactions), `1,407,580` unique visitors, `235,061` unique items, `1,669` category taxonomy nodes across `2015-05-03` to `2015-09-18` `[CL-1, CL-2, CL-19]`.
   - Five-class UI provenance contract: `Observed`, `Derived`, `Predicted`, `Simulated`, `Assumed` (plus `Synthetic` for demo mobile/store streams).
2. **Leakage-Free Temporal Purchase Model & Prior-Shift Calibration:**
   - Eight pre-cutoff behavioral features (`total_views`, `total_addtocarts`, `view_to_cart_rate`, `cart_rate_flag`, `engagement_score_clean`, `total_events_clean`, `activity_ratio`, `engagement_percentile_clean`).
   - Train/Val split (`obs < 2015-08-15 -> target Aug 15–31`: `876,306` train / `219,077` val) and Test split (`obs < 2015-09-01 -> target >= 2015-09-01`: `1,250,856` rows, `227` buyers) `[CL-11, CL-12]`.
   - Closed-form odds-ratio calibration $p_{\text{cal}} = p / (p + w(1 - p))$ with $w = 4894.5642$.
3. **Split-Conformal Prediction Sets (`research/run_conformal_prediction.py`):**
   - `20%` stratified slice (`219,076` rows) of the temporal validation pool fits MAPIE `SplitConformalClassifier(conformity_score="lac", confidence_level=0.90, prefit=True)`, generating `{Non-buyer}`, `{Buyer}`, `{Non-buyer, Buyer}`, or `{empty}` sets `[CL-11]`.
4. **Hybrid Recommender Architecture (`backend/core/recommendation_engine.py`):**
   - Four-layer combiner blending IDF-dampened item co-occurrence (`47.5%`), segment-aware pools (`21.3%`), and weighted popularity (`31.2%`), fitted strictly on `< 2015-09-01` events.
5. **Sessionized Markov Journey Simulator (`backend/core/learned_journey_engine.py`):**
   - Unix-millisecond inactivity splitting (`gap_ms > session_gap_seconds * 1000`, default `1,800,000 ms` = 30 min; sensitivity at `15m` and `60m`) into `{Browse, Cart, Purchase, Exit}` with Laplace smoothing ($\alpha = 1.0$), segment-to-population backoff, seeded NumPy `default_rng`, and Wilson 95% confidence intervals `[CL-17, CL-18]`.

---

## IV. Evaluation & Statistical Validation

### A. Temporal Purchase Prediction & Conformal Coverage
- **Point-in-time discrimination:** XGBoost achieves `0.7581` ROC-AUC on `1,250,856` holdout visitors vs `0.6893` for the `cart_rate_flag == 1` heuristic `[CL-4, CL-12]`; 5-fold CV ROC-AUC = `0.7695 ± 0.0478` (`evaluation_metrics.json`).
- **Paired bootstrap & exact McNemar (`B=200`, 50,000 stratified rows with all `227` buyers):** XGBoost − Heuristic ROC-AUC = `+0.0668` (95% CI `[+0.0344, +0.0971]`, `p = 0.0000`) `[CL-12]`. Across all `1,250,856` holdout rows at the calibrated cutoff (`0.0099`), exact McNemar records `32,838` XGBoost-only correct classifications vs `62` heuristic-only (`p = 0.000e+00`) `[CL-13]`, while among the `227` buyers alone the heuristic captures `62` positives missed by XGBoost (`p = 4.337e-19`) at the cost of `0.0027` precision vs `0.0437`.
- **Feature ablation (`BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`):** Median-imputing `total_views` (`ΔAUC = +0.0235`, 95% CI `[+0.0114, +0.0401]`), `engagement_score_clean` (`+0.0225`), `total_events_clean` (`+0.0211`), and `engagement_percentile_clean` (`+0.0139`) yields statistically significant AUC drops (`p = 0.0000`), whereas `view_to_cart_rate` shows negative contribution (`-0.0059`, `p = 0.0000`) due to sparse-denominator variance.
- **Conformal empirical coverage:** On the `1,250,856`-row temporal holdout (`227` buyers), MAPIE achieves `90.5248%` empirical coverage (`1,247,939` singleton sets, `0` both-label sets, `2,917` empty sets) `[CL-11]`.

### B. Recommender Evaluation Under Two Non-Comparable Protocols
1. **Protocol 1 — Temporal Transaction Holdout (`1,290` Sep-2015 buyers, `2,369` transactions):**
   - Seeded (`seed=2026`) Hybrid `HitRate@10 = 0.0326` vs Popularity `0.0302` (`+0.0022`, 95% bootstrap CI `[-0.0031, +0.0078]`, McNemar `8 vs 5`, `p = 0.5811` — **not statistically significant**) `[CL-14]` (note unseeded historical artifact recorded `0.0341` / `44` hits `[CL-6, CL-7]`). Hybrid expands catalog coverage (`0.001446` vs `0.000043`) and reduces mean item popularity (`1641.7` vs `2007.1`).
2. **Protocol 2 — Session-Based Next-Session Holdout (`28,023` session pairs across `16,281` multi-session Sep-2015 visitors, 30-min gap):**
   - Hybrid `HitRate@10 = 0.009920` vs Popularity `0.008457` (`+0.001457`, 95% CI `[+0.000481, +0.002374]`, McNemar `120 vs 79`, `p = 4.455e-03`) `[CL-15]`.
   - Hybrid `MRR@10 = 0.004279` vs Popularity `0.005662` (`-0.001385`, `p = 0.0000`), trading top-1 head rank concentration for `99.7x` catalog coverage (`0.004241` / `997` items vs `0.000043` / `10` items) and `19.9%` lower Average Recommendation Popularity (`1608.7` vs `2007.1`) `[CL-16]`.
   - *Strict separation:* Protocol 1 predicts sparse future purchases per buyer; Protocol 2 predicts next-session any-event items across multi-session visitors. Metrics are not directly comparable.

### C. Sessionized Markov Sensitivity & Benchmark
- Across `2,379,351–2,405,558` pre-September transitions, population `Browse -> Exit` probability remains stable under 15m / 30m / 60m inactivity gaps (`0.669105 / 0.655778 / 0.645929`), while `Engaged Browser` exhibits sharply lower exit propensity (`0.249496`) `[CL-17, CL-18]`.
- Local 100-run seeded Monte Carlo benchmark (`seed=2026`, `maxSteps=15`) executes in `0.0457 s` (`2,186.57 runs/s`, `28` conversions / `63` inferred abandonments / `9` horizon) `[CL-18]`.

---

## V. Limitations & Threats to Validity

1. **Observable Schema Limits:** RetailRocket omits explicit session IDs, prices, SKU metadata, checkout steps, and abandonment causes; `Exit` is inferred from inactivity gaps `[CL-18]`.
2. **Extreme Target Sparsity:** Only `227` temporal test buyers (`0.0181%`) exist after `2015-09-01`, limiting statistical power on transaction-only recommender tests (`98` buyers with prior collaborative signal) `[CL-6, CL-14]`.
3. **Marginal vs Conditional Conformal Coverage:** MAPIE `SplitConformalClassifier` guarantees `~90%` marginal coverage under exchangeability (`90.5248%` observed `[CL-11]`), not class-conditional coverage on the `0.0181%` minority buyer class or under future covariate shift; `2,917` empty sets occur in boundary score regions.
4. **Non-Causal Scenario Analysis:** Markov policy multipliers (`RE_ENGAGEMENT`, `DISCOVERY`, `RECOMMENDATION`) and synthetic mobile/store channels are `ASSUMED` / `SYNTHETIC` parameters, never observational or randomized causal uplift estimates.
5. **Single-Split Calibration Scope:** Full-population `Brier = 0.008294` (`1,407,580` profiles `[CL-18]`) is a descriptive diagnostic, distinct from the temporal holdout calibrated Brier (`0.000181`).

---

## VI. Conclusion & Claim-to-Ledger Traceability Matrix

| Paper Claim / Number | Ledger Reference | Backing Artifact |
|---|---|---|
| `2,756,101` events (`2,664,312` views, `69,332` carts, `22,457` tx), `235,061` items | `[CL-1, CL-19]` | `retail_analytics.duckdb` |
| `1,407,580` visitors, `11,719` buyers (`0.83%`), `85.79% <= 2` events | `[CL-2, CL-3, CL-19]` | `retail_analytics.duckdb` |
| Temporal XGBoost `0.7581` ROC-AUC vs `0.6893` heuristic; `0.000181` Brier; `0.9740` tainted | `[CL-4, CL-8, CL-12]` | `evaluation_metrics.json`, `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| MAPIE `90.5248%` coverage (`1,250,856` test rows, `227` buyers) | `[CL-11]` | `CONFORMAL_PREDICTION.json` |
| Paired bootstrap `+0.0668` AUC (`[+0.0344, +0.0971]`), McNemar `32,838 vs 62` (`p=0.000e+00`) | `[CL-12, CL-13]` | `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json` |
| Temporal recommender `0.0326 vs 0.0302` (`p=0.5811`) vs legacy `0.0341` | `[CL-6, CL-7, CL-14]` | `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`, `evaluation_metrics.json` |
| Session recommender `HitRate@10` `0.009920 vs 0.008457` (`p=4.455e-03`), `MRR 0.004279`, `Cov 0.004241`, `ARP 1608.7` | `[CL-15, CL-16]` | `SESSION_RECOMMENDER_EVAL.json` |
| Corrected Markov `Browse->Exit` `0.669105 / 0.655778 / 0.645929` (15/30/60m), `0.249496` Engaged Browser | `[CL-17, CL-18]` | `03-validation.json` |
