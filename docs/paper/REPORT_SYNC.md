# Paper-to-Report Sync & Integrity Checklist (`docs/paper/REPORT_SYNC.md`)

Updated: 2026-12-12. Academic report source directories (`docs/report/`, `docs/report_pw1/`, `final_internship_report/`) were not modified.

## 1. Alignment With `docs/cycle5/REPORT_SYNC.md`

`docs/paper/main.tex` incorporates all corrected Cycle 5 and research-layer evidence already cataloged in `docs/cycle5/REPORT_SYNC.md`:

- **Quarantined figures excluded:** Zero occurrences of pre-fix millisecond-bug numbers (`0.994129` Browse→Exit, `0.983507` Engaged Browser, `0.6343 s` benchmark) appear anywhere in `docs/paper/`.
- **Additional paper-only computed artifacts (`docs/paper/data/paper_metrics.json`):**
  - Reliability curves on the `1,250,856`-row temporal holdout (`raw` 10 bins `Brier=0.129546` vs. `calibrated` 9 log-spaced bins `Brier=0.000181`).
  - Held-out September observed occupancy (`n=201,751` sessions, `mean length=1.445`) vs. 2,000 seeded Markov MC rollouts (`mean length=1.526`).
  - `C-1150086` (`Power Buyer`, `N=500`, `seed=2026`) policy simulation comparison (`NONE 25.4%`, `RE_ENGAGEMENT 26.6%`, `DISCOVERY 32.0%`, `RECOMMENDATION 27.2%` with 95% Wilson CIs).

## 2. Specific Actions Before Submitting Academic Reports / Paper

1. **Academic reports (`docs/report/`, `docs/report_pw1/`):** Follow `docs/cycle5/REPORT_SYNC.md` Section 2 before final defense/submission; in particular, add the MAPIE conformal coverage (`90.5248%`), XGBoost paired bootstrap/McNemar/ablation results, the non-significant seeded temporal recommender caveat (`0.0326 vs 0.0302`, `p=0.5811`), and the segregated session-based recommender protocol (`HitRate@10 = 0.009920`, `19.9%` lower ARP).
2. **Codebase consistency (`backend/api/twin.py:166`):** Replace the stale `"weighted 90%"` narrative string so live Twin prose matches `evaluation_metrics.json`.
3. **Working-tree cleanup alert (pre-existing outside `docs/paper/`):** Seven previously tracked files (`backend/core/learned_journey_engine.py`, `backend/artifacts/conformal_xgb_temporal.pkl`, `backend/artifacts/journey_experiments.jsonl`, `docs/CLAIM_LEDGER.md`, `docs/BACKLOG.md`, `docs/BASELINE.md`, `.github/copilot-instructions.md`) currently appear deleted (`D`) in the working tree relative to `HEAD`; verify and restore them if unintended before running `pytest` or serving the Flask backend.
4. **AI-Assisted Writing Disclosure (IEEE PSPB Policy):** IEEE requires disclosure in the Acknowledgments whenever AI systems generate text, code, or figures. The draft sentence in `docs/paper/main.tex` Acknowledgments satisfies this requirement; update tool/version names and author details before submission, and verify whether your university/college also requires a separate Academic Integrity / Generative AI declaration form.
