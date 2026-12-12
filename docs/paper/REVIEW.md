# Hostile Area-Chair & Peer Review (`docs/paper/REVIEW.md`)

## Reviewer 1 — Methodology & Experimental Hygiene

**Summary:** The manuscript builds a provenance-enforced Customer Digital Twin over 2.75M RetailRocket events, explicitly separates transaction-level from next-session recommender benchmarks, and transparently exposes a previously broken millisecond sessionization threshold.

**Weaknesses (5):**
1. The counterfactual Markov policies (`RE_ENGAGEMENT`, `DISCOVERY`, `RECOMMENDATION`) use hand-picked transition multipliers (`0.65`, `1.25`, `1.15`) without any causal identification or natural experiment.
2. RQ2 tests aggregate population state occupancy (`201,751` September sessions vs. `2,000` MC paths) rather than formal per-segment Total Variation or KL divergence across all 5 segments (`GAP-2`).
3. Session dwell times are omitted in the learned Markov engine; a semi-Markov formulation is deferred (`GAP-2`).
4. In `Section IV-D`, the original draft did not state explicitly that threshold `0.98 -> 0.0099` was tuned on the August 15--31 validation slice rather than the September test set. *(Fixed in `main.tex`.)*
5. RQ3 initially emphasized sparsity statistics without detailing the exact fallback mechanics (`COLD_START` 50/50 segment/popularity and Markov `POPULATION` prior). *(Fixed in `main.tex`.)*

**Questions (3):**
1. How do `RE_ENGAGEMENT` and `DISCOVERY` behave under `15 min` vs. `60 min` sessionization, and what minimum multiplier clears the Wilson CI? *(Addressed by Spec A3 in `docs/ideas/PLAN_FROM_CLI.md`, unimplemented in code.)*
2. Why treat post-`Purchase` events within a session by truncating at first `Purchase` rather than modeling repeat same-session purchases?
3. Does segment assignment (`customer_segment`) introduce subtle temporal lookahead if `digital_twins` segments were computed from full-dataset aggregates? *(Recorded below as an unfixable repo constraint until segments are re-derived strictly pre-cutoff.)*

**Recommendation:** **Weak Accept / Conditional Minor Revision** (honest methodology and error correction, bounded by non-causal interventions and missing per-segment Markov TV tests).

---

## Reviewer 2 — Machine Learning & Statistical Rigor

**Summary:** The authors audit cross-sectional leakage (`0.9740 -> 0.7581` ROC-AUC), apply zero-parameter prior-shift calibration (`Brier 0.1295 -> 0.000181`), add MAPIE split-conformal coverage (`90.52%`), and report paired bootstrap CIs, exact McNemar tests, and feature ablations.

**Weaknesses (5):**
1. **Simple linear baseline beats XGBoost in ROC-AUC:** Table `tab_model_metrics` shows Logistic Regression at `0.7671` ROC-AUC vs. XGBoost `0.7581` (`Random Forest` also reaches `0.0251` PR-AUC vs. `0.0200`), yet the initial draft did not address this directly. *(Fixed in `main.tex` Section VI-A: justified XGBoost selection via 2x precision `0.0437 vs 0.0222` and F1 `0.0657 vs 0.0390`.)*
2. Logistic Regression, Random Forest, and Gradient Boosting lack paired bootstrap CIs because only the XGBoost bundle was persisted (`GAP-3`).
3. MAPIE split-conformal guarantees *marginal* coverage (`90.52%`) dominated by the `99.98%` negative class, leaving minority-class (`227` buyers) conditional coverage unmeasured (`GAP-4`) and producing `2,917` empty sets.
4. No per-customer TreeSHAP explanations are evaluated; only global gain importances and median-imputation ablations are provided (`GAP-1`).
5. Bootstrap CIs for XGBoost vs. heuristic use a `50,000`-row stratified sample (`227` buyers + `49,773` negatives) rather than all `1,250,856` holdout rows (`GAP-3`).

**Questions (3):**
1. What is the empirical conformal coverage conditioned solely on `is_buyer == 1` (`n=227`)? *(Open under `GAP-4`.)*
2. Why does ablating `view_to_cart_rate` slightly *increase* AUC (`-0.0059`), and should that feature be dropped in XGBoost V3?
3. Why did `train_temporal.py` not evaluate a tuned `LogisticRegression` threshold on precision/F1 alongside XGBoost?

**Recommendation:** **Borderline Accept** (strong statistical hygiene and honest negative result on Protocol 1 recommender, weakened by missing Mondrian conformal check and sklearn baseline CIs).

---

## Reviewer 3 — Writing, Notation & Verification Integrity

**Summary:** The paper is concise, avoids hype words, aligns every number to `FACTS.md` and `CLAIM_LEDGER.md`, and provides reproducible figure/table scripts.

**Weaknesses (5):**
1. Initial `main.tex` used Markdown backticks/bold syntax and referenced `tab:ablations` instead of `tab:feature_ablations`. *(Fixed before Phase 5 commit and verified via automated LaTeX audit.)*
2. Notation table omitted $\gamma=0.85$ category decay used in Section IV-A. *(Fixed in `main.tex`.)*
3. `pdflatex` is unavailable on the authoring Windows workstation, preventing automated visual inspection of compiled page layout and two-column overflow (`GAP-7`).
4. Author names, affiliations, and funding acknowledgments retain `[TODO]` placeholders.
5. `backend/api/twin.py:166` in the codebase still contains legacy prose (`"weighted 90%"`) not matching `evaluation_metrics.json` (`0.4386`). *(Not cited in paper; noted in `REPORT_SYNC.md`.)*

**Questions (3):**
1. Do all `figures/*.pdf` render legibly at IEEE `3.45 in` single-column width without clipping? *(Requires Overleaf visual check.)*
2. Does the final manuscript exceed the IEEE conference page budget with all 6 figures and 5 tables?
3. Are AI-assisted drafting tools disclosed per IEEE PSPB policy? *(Yes, explicit disclosure added in Acknowledgments.)*

**Recommendation:** **Accept Pending Overleaf Compilation & GAP Disclosures.**

---

## Integrity Checklist Verification (Phase 7)

| Check | Status | Notes |
|---|---|---|
| Every number traced to `FACTS.md` / `CLAIM_LEDGER.md` | PASS | Cross-checked against `evaluation_metrics.json`, `03-validation.json`, `CONFORMAL_PREDICTION.json`, `BOOTSTRAP_AND_RECOMMENDER_RESULTS.json`, `SESSION_RECOMMENDER_EVAL.json`, and `paper_metrics.json`. |
| Zero pre-fix ms-bug figures (`0.994129`, `0.6343s`) | PASS | Verified absent across `main.tex`, `FACTS.md`, `tables/*.tex`. |
| Every BibTeX reference verified via web search | PASS | All 17 entries in `refs.bib` verified against live search results; zero invented citations. |
| Synthetic & assumed elements labeled | PASS | `SYNTHETIC` mobile/store events and `ASSUMED` interventions explicitly labeled in `main.tex` and `fig6`. |
| Open gaps & `[TODO]` markers explicit | PASS | `GAP-1`..`GAP-7` documented in `GAPS.md` and `main.tex` Section VII + Acknowledgments. |
| IEEE AI disclosure sentence drafted | PASS | Included in `main.tex` Acknowledgments per IEEE PSPB guidelines. |
