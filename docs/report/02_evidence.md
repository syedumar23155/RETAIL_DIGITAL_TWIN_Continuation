# Phase 2 - Evidence Base

**Scope:** Evidence from the supplied retail-digital-twin project and the supplied Zahed internship report only.

**Correction status:** This version removes phase-to-week mapping. It uses the original repository’s actual Git history, the project files and notebook outputs. Internship-window dates are still needed before any commit is assigned to a report week.

## 1. Status and Evidence Conventions

- **IMPLEMENTED-VERIFIED:** only for work I ran directly and for which output was produced in this session.
- **IMPLEMENTED-UNVERIFIED:** present in source code, notebook output or project log but not rerun directly by me in this session.
- **PARTIAL:** implemented in part or with a documented remaining gap.
- **PLANNED:** described as intended work, but not implemented.

Every project statement below carries the status and the evidence path.

## 2. Student and Internship Facts

| Item | Evidence / confirmation |
|---|---|
| Student: Syed Umar | Supplied by student; also listed in `README.md` |
| Roll No.: 1604-23-733-155 | Supplied by student |
| Degree: B.E. CSE, MJCET | Supplied by student |
| University: Osmania University | Supplied by student |
| Academic year: 2025-2026 | Supplied by student |
| Internship: 12 weeks at Centre for Artificial Intelligence and Machine Learning (CoE, AIML), Osmania University | Supplied by student |
| Internship start date: 8 May 2026 | Supplied by student |
| Internship end date: 14 August 2026 | Supplied by student |
| Mentor: Dr Piva Sudha | Supplied by student |
| Internal faculty guide: Mrs. Jaheda Begum | Supplied by student |
| Team: Syed Umar, Furqan Ahmed, Darzi Khaja Saleem Ahmed | `README.md` |
| Project: F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation | `PROJECT_MASTER_PLAN_REVISED.md`; `PROGRESS_LOG.md`; supplied project fact |
| Student role: ML and data pipeline lead | Supplied by student |

**Mentor name caveat:** The name is recorded exactly as supplied: **Dr Piva Sudha**. Formal title, spelling and designation [DETAIL REQUIRED] remain to be confirmed by the student only if needed for the certificate or organization page.

## 3. Git-Based Timeline

**Status:** DERIVED FROM ORIGINAL GIT HISTORY, NEEDS INTERNSHIP-WINDOW CONFIRMATION.

Repository evidence:

- Original repository: `C:\Project(CSE_155)\retail-digital-twin`
- Commit count/shortlog: Syed Umar 40 commits; Saleem Ahmed 4 commits; Furqan Ahmed 1 commit.
- `retail-digital-twin-page2` is treated as the later copied/updated implementation, not as the source of dated Git history.
 - Confirmed internship window: 8 May 2026 to 14 August 2026.
 - All dated repository commits currently visible fall within 8 May to 14 August 2026. No commit is currently known to be outside the internship window.

| Date | Commit/area evidence | Status |
|---|---|---|
| 2026-06-10 | Initial commit; README and header setup | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-06-11 | Requirements and project README/repository structure | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-06-13 | Project setup; dependencies; dev structure; EDA/Module 1 completion; data behavior CSV generated | Git history verified; notebook EDA evidence in `notebooks/01_dataset_exploration.ipynb` |
| 2026-06-13 to 2026-06-16 | Module 2/Digital Twin engine notebook and 1.4 million profile generation commits | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-06-21 to 2026-06-24 | README updates; engagement-prediction setup/code; Module 3 code and merge completion | Git history verified; shared Git evidence includes Furqan and Syed |
| 2026-07-05 | Engagement-prediction feature columns and Module 3 V2 leakage-free prediction commit | Git history verified; metric in commit subject is **UNVERIFIED** until rerun |
| 2026-07-09 | Saleem added recommendation engine code/notebook; Syed completed Module 4 recommender engine | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-07-11 | Additional Module 4 notebook work and recommender updates | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-07-16 | Dashboard start, merge/update and dashboard commits | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |
| 2026-08-11 to 2026-08-13 | README updates, digital-twin API/frontend migration, dashboard pages and interface work | Git history verified; implementation status: **IMPLEMENTED-UNVERIFIED** |

### Early implementation evidence

| Work area | Evidence | Status |
|---|---|---|
| Exploratory data analysis | `notebooks/01_dataset_exploration.ipynb` records 2,756,101 events, 1,407,580 visitors and 235,061 items | **IMPLEMENTED-UNVERIFIED** |
| Digital Twin engine | 2026-06-13 and 2026-06-16 commits; `notebooks/02_customer_digital_twin.ipynb` | **IMPLEMENTED-UNVERIFIED** |
| Prediction pipeline | 2026-06-23 to 2026-07-05 commits; `notebooks/03_engagement_prediction.ipynb`; `backend/models/train_temporal.py` | **IMPLEMENTED-UNVERIFIED** |
| Leakage discovery/correction | Commit subject records a 2026-07-05 V2 leakage-free prediction; exact final metric must come from a rerun of the temporal artifact | **IMPLEMENTED-UNVERIFIED** |
| Recommender engine | 2026-07-09 to 2026-07-11 commits; `notebooks/04_recommendation_engine.ipynb`; `backend/core/recommendation_engine.py` | **IMPLEMENTED-UNVERIFIED** |
| Temporal recommender contamination correction | `notebooks/04_recommendation_engine.ipynb` and `backend/artifacts/evaluation_metrics.json` show a temporal holdout; no rerun was performed | **IMPLEMENTED-UNVERIFIED** |
| Flask/React integration | 2026-08-11 commit: “feat: add digital twin API and migrate dashboard frontend”; source in `backend/app.py` and `frontend/twinretailai-main/src/routes/` | **IMPLEMENTED-UNVERIFIED** |
| Updated dashboard pages/interface | 2026-08-11 to 2026-08-13 commit subjects and later source in `retail-digital-twin-page2` | **IMPLEMENTED-UNVERIFIED** |

**Internship-window treatment:** The 2026-06-10 to 2026-08-13 Git history falls inside the confirmed 8 May to 14 August internship window. The report may use this work in the internship timeline. Exact weekly assignments still require confirmation of how the student spent each week.

## 4. Project Component Status Table

| Component | Status | Evidence |
|---|---|---|
| RetailRocket event dataset | **IMPLEMENTED-UNVERIFIED** | RetailRocket data is referenced in `datasets/raw/events.csv`, `datasets/raw/category_tree.csv` and `backend/data/duckdb_engine.py` |
| Category tree data | **IMPLEMENTED-UNVERIFIED** | `datasets/raw/category_tree.csv`; `backend/core/category_taxonomy.py` |
| DuckDB analytical store | **IMPLEMENTED-UNVERIFIED** | `backend/data/duckdb_engine.py`; `datasets/processed/retail_analytics.duckdb`; no direct rerun |
| Digital twin state core | **IMPLEMENTED-UNVERIFIED** | `backend/core/stateful_digital_twin.py`; `backend/core/digital_twin_engine.py`; state API in `backend/api/twin.py` |
| SQLite twin persistence | **IMPLEMENTED-UNVERIFIED** | `backend/data/sqlite_state_store.py`; integration test source in `tests/test_integration.py`; no rerun |
| Event ingestion and provenance | **IMPLEMENTED-UNVERIFIED** | `backend/core/event_pipeline.py`; `backend/api/events.py`; log-only behavior in `PROGRESS_LOG.md` |
| Historical replay | **IMPLEMENTED-UNVERIFIED** | Replay endpoints in `backend/api/events.py`; no direct rerun |
| Synthetic mobile/store events | **IMPLEMENTED-UNVERIFIED** | `SyntheticOmnichannelGenerator` in `backend/core/event_pipeline.py`; behavior is explicitly synthetic |
| Markov journey engine | **IMPLEMENTED-UNVERIFIED** | `backend/core/journey_engine.py`; `backend/api/simulator.py`; no direct rerun |
| Counterfactual policy simulation | **IMPLEMENTED-UNVERIFIED** | `backend/core/journey_engine.py`; `/api/simulator/<id>/interventions`; no direct rerun |
| Hybrid recommendation engine | **IMPLEMENTED-UNVERIFIED** | `backend/core/recommendation_engine.py`; `backend/core/recommender_cache.py`; no direct rerun |
| Product category taxonomy | **IMPLEMENTED-UNVERIFIED** | `backend/core/category_taxonomy.py`; `category_tree.csv` |
| Engagement prediction bundle | **IMPLEMENTED-UNVERIFIED** | `backend/models/train_temporal.py`; `backend/models/bundle.py`; temporal artifact in `backend/artifacts/xgb_temporal_model.pkl` |
| Leakage-free temporal evaluation | **IMPLEMENTED-UNVERIFIED** | `backend/models/train_temporal.py`; temporal metrics in `backend/artifacts/evaluation_metrics.json`; no rerun |
| Previous lifetime-split metrics | **IMPLEMENTED-UNVERIFIED** and **historical/legacy** | Preserved as `previous_lifetime_split` in `backend/artifacts/evaluation_metrics.json` |
| Bearer authentication | **IMPLEMENTED-UNVERIFIED** | `backend/api/auth.py`; auth enforcement in `backend/app.py`; no direct rerun |
| OpenAPI specification | **IMPLEMENTED-UNVERIFIED** | `backend/openapi.json`; `/api/openapi.json` in `backend/app.py`; no direct rerun |
| Integration tests | **PARTIAL / NEEDS FINAL TEST RUN** | `tests/test_integration.py` exists and documents 8 test functions; `PROGRESS_LOG.md` separately records 6/6 in Phase D |
| Frontend route pages | **IMPLEMENTED-UNVERIFIED** | 9 route files under `frontend/twinretailai-main/src/routes/`; live browser output was not confirmed |
| Frontend build verification | **PARTIAL** | `GAP_REPORT.md` says live browser DOM was unverified; `PROGRESS_LOG.md` Phase B says `tsc --noEmit` returned 0, but the latest browser/build state needs a fresh run |
| Offline and mobile channels | **SYNTHETIC** | `backend/core/event_pipeline.py`; `PROGRESS_LOG.md`, Phase 5 |
| Live data feed | **OUT OF SCOPE / NOT IMPLEMENTED** | The project uses historical RetailRocket data and may generate synthetic event streams; no live external retail feed is part of the internship scope |
| Production deployment | **PARTIAL / PLANNED** | README has local development setup; no production deployment evidence is provided |

## 5. Technology Stack Actually Used

### 5.1 Python and Backend

**Evidence:** `requirements.txt`, `backend/`

| Technology | Status | Evidence |
|---|---|---|
| Python | **IMPLEMENTED-UNVERIFIED** | Python backend modules under `backend/`; no direct run |
| Flask | **IMPLEMENTED-UNVERIFIED** | `flask` in `requirements.txt`; `backend/app.py`; no direct API run |
| Flask-CORS | **IMPLEMENTED-UNVERIFIED** | `flask-cors` in `requirements.txt`; CORS configuration in `backend/app.py` |
| Pandas | **IMPLEMENTED-UNVERIFIED** | `pandas` in `requirements.txt`; imported in backend modules |
| NumPy | **IMPLEMENTED-UNVERIFIED** | `numpy` in `requirements.txt`; imported in backend/data and model code |
| scikit-learn | **IMPLEMENTED-UNVERIFIED** | `scikit-learn` in `requirements.txt`; `backend/models/train_temporal.py` |
| XGBoost | **IMPLEMENTED-UNVERIFIED** | `xgboost` in `requirements.txt`; temporal model code and bundle |
| DuckDB | **IMPLEMENTED-UNVERIFIED** | `backend/data/duckdb_engine.py`; `datasets/processed/retail_analytics.duckdb` |
| SQLite | **IMPLEMENTED-UNVERIFIED** | `backend/data/sqlite_state_store.py`; no direct test run |
| Matplotlib | **IMPLEMENTED-UNVERIFIED** | `matplotlib` in `requirements.txt`; notebook outputs exist |
| Seaborn | **IMPLEMENTED-UNVERIFIED** | `seaborn` in `requirements.txt`; notebook outputs exist |
| Jupyter/IPython kernel | **IMPLEMENTED-UNVERIFIED** | `jupyter`, `ipykernel` in `requirements.txt`; notebooks contain recorded outputs |
| Plotly | **LEGACY / ABANDONED** | Listed in `requirements.txt`; not included in the current React/Flask implementation |
| Streamlit | **LEGACY / ABANDONED** | Listed in `requirements.txt` under `frontend_streamlit_OLD`; not the current implementation |

### 5.2 Frontend

**Evidence:** `frontend/twinretailai-main/package.json`

| Technology | Status | Evidence |
|---|---|---|
| React 19 | **IMPLEMENTED-UNVERIFIED** | `react: ^19.2.0` in `package.json`; React route files in `src/routes/` |
| React DOM | **IMPLEMENTED-UNVERIFIED** | `react-dom: ^19.2.0` in `package.json` |
| TanStack Router | **IMPLEMENTED-UNVERIFIED** | `@tanstack/react-router: ^1.170.16`; `src/router.tsx` |
| TanStack Start | **IMPLEMENTED-UNVERIFIED** | `@tanstack/react-start: ^1.168.26` in `package.json` |
| TanStack React Query | **IMPLEMENTED-UNVERIFIED** | `@tanstack/react-query: ^5.101.1` in `package.json` |
| Vite | **IMPLEMENTED-UNVERIFIED** | `vite: ^8.0.16`; Vite scripts in `package.json` |
| TypeScript | **IMPLEMENTED-UNVERIFIED** | `typescript: ^5.8.3`; prior `tsc` result appears only in `PROGRESS_LOG.md` and was not rerun |
| Tailwind CSS | **IMPLEMENTED-UNVERIFIED** | `tailwindcss: ^4.2.1`; `@tailwindcss/vite: ^4.2.1` |
| Radix UI | **IMPLEMENTED-UNVERIFIED** | Multiple `@radix-ui/*` dependencies in `package.json` |
| Recharts | **IMPLEMENTED-UNVERIFIED** | `recharts: ^2.15.4`; route/dashboard chart files |
| React Hook Form | **IMPLEMENTED-UNVERIFIED** | `react-hook-form: ^7.71.2` |
| Zod | **IMPLEMENTED-UNVERIFIED** | `zod: ^3.24.2` |
| Lucide React | **IMPLEMENTED-UNVERIFIED** | `lucide-react: ^0.575.0` |

## 6. Notebook Evidence Summary

**Status:** **IMPLEMENTED-UNVERIFIED** unless a notebook is rerun in this session. The following values are recorded in the notebook outputs.

| Work | Recorded notebook evidence | Evidence path |
|---|---|---|
| EDA | 2,756,101 events; 1,407,580 visitors; 235,061 items; date range 2015-05-03 to 2015-09-18; 0.843% view-to-purchase rate | `notebooks/01_dataset_exploration.ipynb` |
| Digital Twin | 1,407,580 twins generated; 11,719 buyers; segment and CLV output recorded | `notebooks/02_customer_digital_twin.ipynb` |
| Prediction pipeline | Initial notebook reported perfect 1.0 results for all four models and is therefore leakage-compromised or unsuitable for publication | `notebooks/03_engagement_prediction.ipynb` |
| Leakage fix | Temporal point-in-time training uses observation `< 2015-08-15` for training/validation and observation `< 2015-09-01` for the test set | `backend/models/train_temporal.py` |
| Recommendation holdout | Recommender notebook uses May-August 2015 training and September 2015 test transactions; 1,290 customers evaluated | `notebooks/04_recommendation_engine.ipynb` |
| Recommender contamination correction | Temporal evaluation is separate from the historical recommendation procedure; the exact corrected evaluation should be confirmed by rerunning the pipeline | `backend/artifacts/evaluation_metrics.json`; `notebooks/04_recommendation_engine.ipynb` |
| Flask and React integration | Implemented in source but the API and browser UI were not rerun | `backend/app.py`; `backend/api/*.py`; `frontend/twinretailai-main/src/routes/*.tsx` |

The initial 1.0 prediction metrics must not be treated as final: they indicate same-lifetime or other leakage in the earlier notebook workflow. The temporal artifact is the only version to be considered for final reporting, subject to a direct rerun and student confirmation.

## 7. Metrics from `evaluation_metrics.json`

**Evidence file:** `backend/artifacts/evaluation_metrics.json`

**Status:** **IMPLEMENTED-UNVERIFIED**: values are read from the JSON artifact but the training/evaluation was not rerun in this session.

### 7.1 Engagement-model temporal evaluation

| Split/model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC/Avg. Precision | Set size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Temporal XGBoost | 0.9993 | 0.0437 | 0.1322 | 0.0657 | 0.7581 | 0.0200 | Test: 1,250,856; Buyers: 227 |
| Temporal Gradient Boosting | 0.9998 | 0.2308 | 0.0529 | 0.0860 | 0.6971 | 0.0196 | Test: 1,250,856; Buyers: 227 |
| Temporal Random Forest | 0.9994 | 0.0323 | 0.0881 | 0.0473 | 0.6994 | 0.0251 | Test: 1,250,856; Buyers: 227 |
| Temporal Logistic Regression | 0.9986 | 0.0222 | 0.1586 | 0.0390 | 0.7671 | 0.0237 | Test: 1,250,856; Buyers: 227 |
| Temporal heuristic (cart > 0 in observation window) | 0.9731 | 0.0027 | 0.4053 | 0.0054 | 0.6893 | 0.0012 | Test: 1,250,856; Buyers: 227 |

**Temporal split protocol:** Training/validation observation is before 2015-08-15, with the target from 2015-08-15 to 2015-08-31; test observation is before 2015-09-01, with future transactions from 2015-09-01 onward.

**Temporal champion:** XGBoost. The artifact records 5-fold mean AUC 0.7695, standard deviation 0.0478, raw Brier score 0.129546, calibrated Brier score 0.000181 and log loss 0.001545.

### 7.2 Legacy lifetime-split evaluation

| Legacy model/baseline | Accuracy | Precision | Recall | F1 | ROC-AUC | Avg. Precision |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost | 0.9824 | 0.3047 | 0.8726 | 0.4516 | 0.9740 | 0.3779 |
| Gradient Boosting | 0.9816 | 0.2937 | 0.8621 | 0.4379 | 0.9718 | 0.3714 |
| Random Forest | 0.9807 | 0.2804 | 0.8562 | 0.4224 | 0.9685 | 0.3688 |
| Logistic Regression | 0.9312 | 0.1023 | 0.7418 | 0.1798 | 0.9124 | 0.3452 |
| Heuristic (cart > 0) | - | 0.2822 | 0.9073 | 0.4305 | - | - |

**Legacy split protocol:** `random_70_15_15_lifetime_leakage`; test size 211,137; buyers 1,758. These metrics are preserved for audit only and must not be described as final leakage-free results.

### 7.3 Recommender temporal evaluation

| Metric | Hybrid recommender | Popularity baseline |
|---|---:|---:|
| HitRate@10 | 0.0341 | 0.0302 |
| Precision@10 | 0.0035 | 0.0030 |
| Recall@10 | 0.0228 | - |
| NDCG@10 | 0.0177 | - |
| Coverage | 0.0015 | - |

**Recommender split:** Temporal holdout using May-August 2015 training and September 2015 test transactions. 1,290 customers were evaluated, 44 total hits were obtained, and the recorded uplift was 12.9%.

## 8. Dataset and Provenance Caveats

| Caveat | Status | Evidence/Reason |
|---|---|---|
| RetailRocket is the only empirical dataset used | **IMPLEMENTED-UNVERIFIED** | `PROJECT_MASTER_PLAN_REVISED.md` Section 2.2; `events.csv` and `category_tree.csv` are present |
| Offline and mobile channels are synthetic | **SYNTHETIC / IMPLEMENTED-UNVERIFIED** | `backend/core/event_pipeline.py` defines synthetic event generation; no direct rerun |
| The data is historical; it is not a live feed | **IMPLEMENTED-UNVERIFIED** | Historical RetailRocket files are present; live-feed implementation is not evidenced and is out of scope |
| Streamlit and Plotly are legacy/abandoned | **LEGACY / ABANDONED** | Listed in legacy dependencies, while the current implementation is Flask/React |
| Model metrics may change after leakage-free retraining | **IMPLEMENTED-UNVERIFIED caveat** | Both old lifetime-split and temporal-split metrics are preserved in `backend/artifacts/evaluation_metrics.json` |
| No hard-coded final metric should be published before student confirmation | **REQUIRED CONTROL** | `GAP_REPORT.md` and `PROGRESS_LOG.md` identify multiple metric versions |

## 9. Contradictions and Gaps

| Gap or contradiction | Action in report |
|---|---|
| `README.md` describes the dashboard as planning/research, while later project records describe major implementation | Prefer code, `PROGRESS_LOG.md` and `GAP_REPORT.md` for implemented status; mark README description as outdated if necessary |
| `GAP_REPORT.md` predates later UI, SQLite and temporal-retraining phases | Use later phase evidence for final status, but do not silently erase earlier limitations |
| `PROGRESS_LOG.md` Phase D states 6/6 tests while `tests/test_integration.py` now contains 8 test functions | [DETAIL REQUIRED]: run and report the current test count |
| The original Git history is available, while `retail-digital-twin-page2` is the updated copy | Use original commit dates/subjects and shortlog for the historical timeline; use copy2 for later implementation verification |
| The README team table duplicates Darzi Khaja Saleem Ahmed and omits confirmed role descriptions | [DETAIL REQUIRED]: confirm whether this is a typo and what Furqan/Saleem each did |
| Mentor name is supplied by the student as Dr Piva Sudha | Use exact supplied name; [DETAIL REQUIRED]: confirm official spelling and designation |
| 12-week calendar is confirmed for the report | 8 May 2026 to 14 August 2026; exact weekly work must still be confirmed |
| Organization profile is not supplied in permitted evidence | [DETAIL REQUIRED]: only organization facts the student can verify should be written |
| SDG and PO mappings are not supplied | [DETAIL REQUIRED]: confirm required MJCET mapping format and selected SDGs/POs |
| Official OU/MJCET report format is not among the permitted sources | [DETAIL REQUIRED]: final report formatting details must come from the student |
| Frontend browser rendering | [DETAIL REQUIRED]: capture and approve screenshots; live rendering must not be inferred |
| Latest model metrics | [DETAIL REQUIRED]: student must confirm which temporal or legacy version is final for the report |

## 10. Question List for Student

1. Please confirm Furqan Ahmed’s exact internship contributions.
2. Please confirm Darzi Khaja Saleem Ahmed’s exact internship contributions.
3. Please confirm the official spelling and designation of mentor name: **Dr Piva Sudha**.
4. Please confirm the organization/department profile details you want in Chapter 2.
5. Please confirm which SDGs and 11 POs must be mapped.
6. Please confirm whether a declaration or acknowledgement is mandatory.
7. Please confirm the final model-metrics version: temporal leakage-free, legacy lifetime-split, or both.
8. Please confirm whether the friend report’s format is to be followed exactly.
9. Please provide or capture the screenshots required in the friend-report-style chapter.
10. Please confirm whether the current test suite passes before Chapter 5 uses testing evidence.

## 11. Personal Contribution Boundary

My contribution boundary is to be drafted only after confirming Furqan Ahmed and Darzi Khaja Saleem Ahmed’s work.

At present, only the following is established as student leadership:

- I led the ML and data pipeline.
- [DETAIL REQUIRED]: exact modules, experiments and deliverables implemented personally.
- [DETAIL REQUIRED]: which teammates worked on backend, frontend, documentation or presentation.
- [DETAIL REQUIRED]: how team decisions and joint work should be described.
- The Git shortlog proposes the following split for confirmation:

| Person | Proposed contribution basis | Status |
|---|---|---|
| Syed Umar | 40 commits: repository setup, EDA, Module 2 Digital Twin, engagement-prediction setup and correction, Module 4 progress, dashboard, Flask/React integration and later interface work | **PROPOSED, NEEDS STUDENT CONFIRMATION** |
| Saleem Ahmed | 4 commits: README updates; `Create recommendation_engine.py`; `Created a NoteBook04` | **PROPOSED, NEEDS STUDENT CONFIRMATION** |
| Furqan Ahmed | 1 commit: “Added engagement prediction setup” | **PROPOSED, NEEDS STUDENT CONFIRMATION** |

These Git counts measure commits, not complete contribution volume. They must not replace the teammates’ own confirmation.
