# NEXORA AI — Moonshot R&D Strategy, Top-5 Build Plan & Honest Demo Blueprint

> **Scope & Ground Rules:** Read-only R&D plan written for the `retail-digital-twin-page2` codebase (Cycle 5). Every metric, schema, file path, and limitation below was verified directly against DuckDB (`datasets/processed/retail_analytics.duckdb`), `backend/`, `frontend/twinretailai-main/`, `docs/cycle5/HANDOFF.md` (`MISSION_BRIEF.md` is absent), and `docs/cycle5/00..03*`. Nothing here invents causal claims, item prices, checkout states, or live traffic, and it intentionally avoids duplicating Codex's active M3 verification or Step 4 Pydantic/CI/E2E reliability work.

---

## 1. Summary (10-Line Codebase & Data Assessment)

1. **What exists:** A React 19 + TypeScript + TanStack Router/Start + Vite + Recharts frontend (`frontend/twinretailai-main`) backed by a Flask + DuckDB + SQLite + XGBoost + Hybrid Recommender API (`backend/app.py`, 27 routes across 9 blueprints).
2. **Verified data scale:** `retail_analytics.duckdb` holds **2,756,101** `events` (`2,664,312` `view`, `69,332` `addtocart`, `22,457` `transaction`) across **1,407,580** unique visitors and **235,061** items from `2015-05-03 03:00:04` to `2015-09-18 02:59:47`, plus `1,669` `category_tree` rows.
3. **Segment skew & cold-start reality:** `1,325,326` visitors (**94.16%**) are `Passive Visitor`, `1,207,552` (**85.79%**) have `<= 2` events, and only `11,719` (**0.83%**) are observed buyers (`11,581` `Buyer` + `138` `Power Buyer`).
4. **Codex Cycle 5 progress (M1–M3):** Rebranded shell to **NEXORA AI**, added `ProvenanceBadge` (`OBSERVED`, `DERIVED`, `PREDICTED`, `SIMULATED`, `SYNTHETIC`, `ASSUMED`), built `backend/core/learned_journey_engine.py` (`/api/simulator/<id>/journey/v2`, `/api/simulator/experiments`), and is wiring `/simulator` UI to v2.
5. **Genuine ML strengths:** Strict leakage-free temporal XGBoost V2 (`xgb_temporal_model.pkl`: `0.7581` temporal ROC-AUC, `0.000181` calibrated Brier vs `0.6893` heuristic; `0.9740` lifetime split properly quarantined as leakage-tainted) and temporal recommender holdout (`0.0341` HitRate@10 vs `0.0302` popularity, `+12.9%` over `1,290` test buyers).
6. **Genuine architectural strengths:** Sub-second DuckDB aggregations replacing multi-GB pandas copies, SQLite stateful twin mutation (`S_(t+1) = U(S_t, e_t)`), Zod runtime contracts on core routes, and explicit `seed` + JSONL experiment persistence.
7. **Critical data/engine bug found:** `events.timestamp` is **13-digit Unix milliseconds**, but `learned_journey_engine.py` compares `timestamp - previous_timestamp > 1800` (treating **1.8 seconds** as a 30-minute timeout; only `23,018` diffs are `<= 1800` ms vs `994,426` diffs `<= 1,800,000` ms), causing `Browse -> Exit = 0.994` in `docs/cycle5/03-validation.md` and `20/20` single-step exits in `journey_experiments.jsonl`.
8. **Product & UX weaknesses:** No 10-second keyboard/NL entry point (`cmdk` is installed in `package.json` but unused), no guided evaluator tour, `simulator.tsx` state isn't URL-shareable, `/twin` exposes the same confidence UI for 1-event passive ghosts and 50-event buyers, and `twin.py` line 166 still carries a stale `"weighted 90%"` narrative string.
9. **Honesty boundary:** RetailRocket has zero session IDs, prices, SKU names, checkout events, abandonment reasons, or mobile/store telemetry; synthetic channels (`app`, `store`) and intervention multipliers (`0.65`, `1.25`, `1.15`) are hypothetical scenario inputs, never causal estimates.
10. **Strategic opportunity:** Instead of adding another dashboard chart, turn NEXORA AI's radical honesty (temporal splits, 85.8% sparsity, assumed interventions, provenance badges) into **interactive mathematical weapons** that no typical retail hackathon or portfolio project dares to build.

---

## 2. Moonshot Ideas Table (15 Ideas Across 3 Lenses)

> **Scoring Rule:** `Effort` weights are `S = 1`, `M = 2`, `L = 3`. `Score = (Wow + Credibility) / Effort` (rounded to 2 decimals). Every idea passes the **10-second test** and uses only free, Windows-compatible tools with zero external paid API keys.

| ID | Lens | Name | One-Line Pitch | The "Wow Moment" (10-Second Test) | Exact Data / Model / Tool | Honesty Risks | Effort | Wow | Cred | Score | Win-Free? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **B2** | B | **Deterministic "Ask the Twin" (`Ctrl+K` NL-to-API Bar)** | Zero-LLM command bar that parses structured natural-language retail questions into typed router jumps and real Flask API calls. | Press `Ctrl+K`, type `"what if 1150086 adds 3 carts"`, and in <50 ms see the parsed intent AST and live calibrated delta card inline. | Installed `cmdk` (`^1.1.1`) + Zod intent parser + `/api/twin`, `/api/simulator`, `/api/cohort`, `/api/prediction`, `/api/research`. | Free-form causal questions must fail cleanly with `"Unsupported query — try…"` instead of faking answers. | S (1) | 5 | 5 | **10.00** | yes |
| **C1** | C | **"Judge Mode" Guided Evidence & Red-Team Tour** | One-click 5-chapter interactive walkthrough across live routes that pre-loads contrasting twins and exposes every assumption. | Toggle "Judge Mode" in the header and watch the app narrate leakage (`0.974` vs `0.7581`), live mutation, and seeded counterfactuals in 90 seconds. | React context + TanStack Router `navigate()` + `/api/simulator/samples` + `evaluation_metrics.json` + keyboard nav (`←`/`→`). | Tour copy must bind dynamically to API responses—zero hardcoded static stats. | S (1) | 5 | 5 | **10.00** | yes |
| **A3** | A | **"What Would Have to Be True?" Assumption Stress-Tester** | Closed-form `2x2` absorbing Markov solver that finds the exact break-even intervention effect needed across 15m/30m/60m sessions. | Flip one toggle on `/simulator` to see `"Re-engagement only beats the 95% Wilson CI if Cart→Exit drops >= X% across all session gaps."` | `learned_journey_engine.py` (`load_fitted_matrices` for 900/1800/3600s, `wilson_interval`) + closed-form `(I - Q)^(-1) R` in Python/TS + Recharts area/line. | Still assumes first-order Markov memorylessness and uniform item/price behavior; must fix ms-vs-sec gap bug first. | S (1) | 4 | 5 | **9.00** | yes |
| **A5** | A | **Sparse-Twin Prior Shrinkage & Cold-Start Credibility Meter** | Expose the 85.8% (`<=2` events) sparsity reality via an explicit personal-vs-prior evidence weight and wide Bayesian credible band. | Open a 1-view Passive Visitor and watch the confidence ring turn muted with `"98% Population Prior · 2% Personal Signal"` vs a Power Buyer's `"78% Personal"`. | `digital_twins` (`total_events`, segment buyer counts in DuckDB) + `learned_journey_engine.py` (`backoff`, `support`) + Beta-Binomial conjugate interval. | Segment Beta-Binomial interval is a descriptive prior-weight heuristic, not XGBoost conformal prediction; label as `Derived`. | S (1) | 4 | 5 | **9.00** | yes |
| **B4** | B | **URL-Shareable Simulation Snapshot & Evidence Pack Export** | Encode full simulator state (`id`, `gap`, `policy`, `seed`, `runs`) into URL params and export a self-contained auditable JSON/print-HTML pack. | Paste a URL with `?id=1150086&policy=RE_ENGAGEMENT&seed=2026` to reproduce the exact outcome bit-for-bit, then download a judge-ready Evidence Pack. | TanStack Router `validateSearch` + `/api/simulator/<id>/journey/v2` + `/api/simulator/experiments` + browser `Blob` JSON & `@media print` HTML report. | Must stamp `trainCutoff` and artifact version so exports aren't misread across model retrains. | S (1) | 4 | 5 | **9.00** | yes |
| **C4** | C | **"Leakage Time-Machine" Split-Screen Reality Check** | Interactive toggle on `/prediction` & `/research` contrasting the leakage-tainted `0.9740` lifetime split against the honest `0.7581` temporal split. | Flip "Expose Leakage" and watch phantom `0.3047` precision drop to honest `0.0437` while highlighting the exact future-leaking signals. | `evaluation_metrics.json` (`previous_lifetime_split`, `performance`, `heuristic_baseline`), `backend/models/calibration.py`, Recharts. | `previous_lifetime_split` must be strictly quarantined as a diagnostic warning, never selectable for scoring. | S (1) | 4 | 5 | **9.00** | yes |
| **C5** | C | **Unified "Twin State Diff" Receipt Card** | Render every simulation or event injection as a crisp git-diff / thermal-receipt audit showing exact delta across all 8 features and top-3 recs. | Inject one `addtocart` or run a scenario and read the 3-second green/rose diff (`view_to_cart_rate: 0% -> 14.3%`, `predictedBuyer: 0 -> 1`). | `JetBrains Mono` (self-hosted) + `/api/simulator/<id>` + `/api/twin/<id>/event` payloads + one-click Markdown copy. | Must stamp `SIMULATED` / `ASSUMED` headers so counterfactual diffs are never mistaken for real orders. | S (1) | 4 | 5 | **9.00** | yes |
| **A1** | A | **Twin Filmstrip & Counterfactual Fork ("Butterfly Scrubber")** | Scrub a real customer's exact historical millisecond event timeline like a video editor, then fork `S(t)` at any frame. | Drag the playhead from `17:51` to `18:17` watching `S(t)` evolve event-by-event, click "Fork Here", and see Observed vs Hypothetical ribbons diverge. | `events` table in DuckDB (per-visitor ordered events) + `xgb_temporal_model.pkl` (`bundle.py`) + custom SVG scrubber + Recharts split area chart. | Replaying post-`2015-09-01` events must warn about temporal split overlap; forked branch is a model counterfactual, not causal. | M (2) | 5 | 5 | **5.00** | yes |
| **A2** | A | **Minimum Realistic Nudge Solver ("Smallest Step to Flip")** | Exact 2D grid solver over the 8 leakage-free XGBoost features finding the smallest `(Δviews, Δcarts)` to cross `decision_threshold()`. | Click "Find Tipping Point" on a Window Shopper and see a 2D feasibility contour pinpointing `(+2 views, +1 cart)`—or flagging `"Unreachable within p99"`. | `xgb_temporal_model.pkl`, `simulator.py` (`_build_scenario_features`, `_get_engagement_reference`), DuckDB segment p95/p99 bounds. | Goodhart's Law risk: flipping an XGBoost feature threshold is correlational propensity, not guaranteed conversion. | M (2) | 5 | 4 | **4.50** | yes |
| **B1** | B | **Zero-Latency Browser Web Worker Monte Carlo (60fps Slider)** | Mirror the 4x4 segment Markov chain in a browser Web Worker running 10,000 paths in <15 ms as sliders drag, syncing seeds to Flask on commit. | Drag policy intensity continuously and watch 10,000-run conversion distributions and Wilson CI bands morph smoothly at 60fps. | Native Web `Worker` (Vite `?worker`), deterministic `Mulberry32` PRNG + transition matrices from `/api/simulator/<id>/journey/v2`. | JS PRNG differs stream-for-stream from NumPy `PCG64`; must distinguish "Live Worker Preview" from "Server Seeded Record". | M (2) | 5 | 4 | **4.50** | yes |
| **B3** | B | **Live In-App Claim Ledger & Leakage Audit Guard** | Turn `docs/CLAIM_LEDGER.md` into a live `/api/audit/claims` verifier where every number on screen opens its SQL/artifact proof. | Click `"Audit Claims"` in `/research` to run live DuckDB & artifact checks stamping `2,756,101` and `0.7581` `VERIFIED` and `0.9740` `TAINTED`. | `docs/CLAIM_LEDGER.md`, `evaluation_metrics.json`, `retail_analytics.duckdb`, `xgb_temporal_model.pkl`, Flask audit route. | Cannot retrain XGBoost per request (~minutes), so training metrics verify against hashed `.pkl`/JSON artifacts on disk. | M (2) | 4 | 5 | **4.50** | yes |
| **C2** | C | **Cinematic State-Vector Morphing & Markov Edge Pulse** | Sound-free, `prefers-reduced-motion`-safe SVG edge pulses and smooth state-needle transitions driven strictly by real API updates. | Inject an `addtocart` event on `/twin` and watch a single calm pulse travel `Browse -> Cart` while changed XGBoost features highlight. | CSS transitions + Web Animations API / SVG `stroke-dashoffset` bound strictly to before/after `/api/twin` & `/api/simulator` payloads. | Never animate toward synthetic/interpolated fake numbers; skip animation cleanly when `prefers-reduced-motion` is set. | M (2) | 5 | 4 | **4.50** | yes |
| **C3** | C | **"Anatomy of 2.75M Clicks" Editorial Scrollytelling Brief** | NYT/Upshot-style scroll narrative walking through the 94.16% passive drop-off, temporal split, and digital twin math with sticky live charts. | Scrolling 4 tight editorial beats morphs one 1.41M population bar into the 0.83% buyer funnel and drops the reader into live Twin Search. | `IntersectionObserver` + Recharts/SVG + Fraunces Variable + `/api/overview` & `/api/research` live payloads. | Narrative copy must pull numbers dynamically from APIs so text never drifts from underlying data. | M (2) | 4 | 5 | **4.50** | yes |
| **A4** | A | **1.41M Lookalike Twin Constellation (WebGL Neighbor Map)** | 2D PCA/UMAP behavioral projection of 50,000 stratified twins where any searched visitor snaps to their 10 nearest empirical neighbors. | Search any cold-start visitor, zoom into their WebGL neighborhood, and see which of their 10 closest historical lookalikes actually bought. | `digital_twins` 8 features in DuckDB, `scikit-learn` PCA precomputed to static Float32 binary, lightweight raw WebGL2 `<canvas>` (or `regl`). | Oversampling buyers in a 50k visualization sample can mislead viewers on true `0.83%` base rate unless sampling weights are explicit. | L (3) | 5 | 4 | **3.00** | yes |
| **B5** | B | **Browser-Side DuckDB-Wasm 50k Cohort SQL Sandbox** | Load a compact 50k-row stratified Parquet extract into `@duckdb/duckdb-wasm` for instant client-side cohort slicing and inspectable SQL. | Drag multi-facet cohort sliders on `/cohort` with 0 ms server latency and toggle `"Inspect SQL"` to edit live DuckDB queries in-browser. | `@duckdb/duckdb-wasm` (MIT) + one-time Parquet extract from `retail_analytics.duckdb` + Cohort Explorer route. | Adds ~4–6 MB lazy WASM payload, queries a 50k sample rather than 1.41M rows, and Vite Windows COOP/COEP headers add friction. | L (3) | 4 | 4 | **2.67** | yes |

---

## 3. Top 5 Implementation Specs (Codex-Ready)

> **Selection Rationale:** Ranked strictly by `Score = (Wow + Credibility) / Effort`, the Top 5 span all three lenses — **B2** (Score 10.0, Lens B), **C1** (Score 10.0, Lens C), **A3** (Score 9.0, Lens A), **A5** (Score 9.0, Lens A), and **B4** (Score 9.0, Lens B). We pick **B4** over tied C4/C5 for slot #5 because shareable seeded URLs + exportable Evidence Packs make every other feature portable and auditable; C4's Leakage Time-Machine fits naturally as Chapter 2 inside C1's Judge Mode.

---

### Spec 1 (Rank #1 · Lens B · Score 10.0): Deterministic "Ask the Twin" (`Ctrl+K` NL-to-API Command Bar)

- **User Flow:**
  1. From any route, user presses `Ctrl+K` (or clicks a compact `"Ask Twin · Ctrl+K"` trigger in `app-shell.tsx` header).
  2. Dialog opens powered by already-installed `cmdk`, showing 4 curated deterministic starter queries (using real IDs from `/api/simulator/samples`) plus a live input box.
  3. User types natural-language commands such as:
     - `"twin 1150086"` / `"inspect C-1150086"` -> navigates to `/twin?id=1150086`
     - `"what if 1150086 adds 3 carts"` / `"simulate 1150086 +5 views +2 carts"` -> calls `POST /api/simulator/1150086`, previews the real before/after probability delta inline inside the palette, with `[Open in Simulator]` action
     - `"stress-test 1150086 re-engagement"` -> navigates to `/simulator?id=1150086&policy=RE_ENGAGEMENT&tab=learned`
     - `"why is 1150086 predicted buyer"` / `"predict 1150086"` -> navigates to `/prediction` or displays top XGBoost feature + threshold inline
     - `"cohort passive buyers"` / `"compare segments"` -> navigates to `/cohort` with parsed filter params or `/research`
     - `"judge mode"` / `"start tour"` -> launches C1 Judge Mode
  4. A faint monospace **"Parsed Intent"** strip below the input shows the exact deterministic AST (`intent: SIMULATE_NUDGE · visitor: 1150086 · +3 carts · POST /api/simulator/1150086`) so the user sees zero hallucinated AI magic.
- **API Endpoints & Response Fields:**
  - Zero new backend endpoints required! Reuses:
    - `GET /api/simulator/samples` (`samples[].rawId, segment, buyProbability, views, carts, purchases`)
    - `GET /api/twin/<visitor_id>` (`visitorId, segment, buyProbability, totalViews, totalAddToCarts, totalPurchases, recommendations`)
    - `POST /api/simulator/<visitor_id>` (body `{channels: {web: {views, carts}, app: {views:0, carts:0}, store: {views:0, carts:0}}}`; reads `baseline.buyProbability`, `prediction.buyProbability`, `prediction.predictedBuyer`, `prediction.threshold`)
    - `GET /api/prediction/<visitor_id>` (`buyProbability, predictedBuyer, threshold, features`)
- **Files Likely Touched:**
  - `[NEW] frontend/twinretailai-main/src/lib/nl-command-parser.ts` (pure regex/token grammar + Zod validation + unit-testable intent AST)
  - `[NEW] frontend/twinretailai-main/src/components/ask-twin-palette.tsx` (`cmdk` modal + inline live simulation preview card)
  - `[MODIFY] frontend/twinretailai-main/src/components/app-shell.tsx` (mount `AskTwinPalette`, register global `Ctrl+K` / `Cmd+K` listener, add header trigger chip)
- **Visualization / Tool Choice & Why:** `cmdk` (`^1.1.1`) + `@radix-ui/react-dialog` are **already installed** in `package.json` (`components/ui/command.tsx` already exists!). Zero new dependencies, <5 KB added gzip, instant keyboard UX.
- **Provenance Badges:** Inline simulation preview stamps `OBSERVED` on baseline counts, `PREDICTED` on XGBoost baseline score, `SIMULATED` on scenario probability, and `DERIVED` on parsed intent target.
- **States:**
  - *Loading:* Compact inline spinner + `"Evaluating against XGBoost V2..."` while `POST /api/simulator/<id>` resolves.
  - *Empty:* Starter suggestions populated from `/api/simulator/samples` + 4 syntax examples.
  - *Error:* Shows backend status/message (e.g., `404 Customer not found`) with `"Try a sample visitor"` one-click fallback.
  - *Insufficient-data / Unsupported query:* Deterministic fallback banner: `"Unrecognized pattern. Supported: 'twin <id>', 'what if <id> adds <N> carts', 'stress-test <id> <policy>', 'judge mode'."`
- **Tests Required:** Pure TS unit tests (or Node `--test` / Vitest if added; see Milestone notes) for `parseTwinCommand()` covering 12+ valid/invalid/edge strings (`C-1150086`, negative numbers, huge IDs, unknown verbs), plus `npm run lint` + `npm run build`.
- **Definition of Done:** `Ctrl+K` opens from every authenticated route, parses all 5 intent families deterministically, executes real Flask `POST /api/simulator/<id>` inline previews with provenance badges, and passes `eslint` + `vite build` with zero warnings.

---

### Spec 2 (Rank #2 · Lens C · Score 10.0): "Judge Mode" Guided Evidence & Red-Team Tour

- **User Flow:**
  1. Top bar in `app-shell.tsx` includes a clean `"Judge Mode"` pill button (and `?tour=1` / `Ctrl+K -> "judge mode"` trigger).
  2. Activating Judge Mode docks a non-blocking floating **Evidence Rail** (bottom-right on desktop, compact bottom drawer on mobile) with 5 numbered chapters (`1/5` to `5/5`), `Prev` / `Next` / `Exit` controls, and keyboard shortcuts (`ArrowRight`, `ArrowLeft`, `Escape`):
     - **Ch 1 — Scale & Sparsity (`/`)**: Highlights `2,756,101` events, `1,407,580` twins, and why `94.16%` `Passive Visitor` / `85.79% <= 2 events` breaks naive averages.
     - **Ch 2 — The Leakage Reality Check (`/research`)**: Compares quarantined lifetime-leakage (`0.9740` ROC-AUC) vs honest temporal split (`0.7581` ROC-AUC, `0.000181` Brier) + Recommender `+12.9%` lift.
     - **Ch 3 — Cold-Start vs Power Twin (`/twin?id=<passive_sample>` -> toggle to `<power_sample>`)**: Lets the judge click `[Compare Power Buyer]` right in the rail to watch A5's Cold-Start Credibility Meter flip from prior-dominated to data-rich.
     - **Ch 4 — Live State Mutation (`/twin`)**: One-click `[Inject Observed-Style View]` or `[Simulate Cart]` calls real `POST /api/twin/<id>/event` (admin token) or previews `/simulator` without touching raw DuckDB.
     - **Ch 5 — Honest Counterfactual & Stress-Test (`/simulator`)**: Navigates to `/simulator` with a fixed seed (`2026`), runs A3's Assumption Stress-Tester, and offers `[Export Evidence Pack (B4)]`.
  3. Every chapter includes a **"Skeptical Judge Check"** callout showing what is *not* claimed (e.g., `"Synthetic app/store channels are parametric; interventions are assumed, not causal"`).
- **API Endpoints & Response Fields:**
  - Reuses existing endpoints exclusively:
    - `GET /api/overview` (`kpis.totalCustomers, buyers, avgBuyProbability`)
    - `GET /api/research` (`modelComparison, recommenderEvaluation, testSet`)
    - `GET /api/simulator/samples` (`samples[]` to pick real `Power Buyer` and `Passive Visitor` IDs dynamically—no hardcoded IDs!)
- **Files Likely Touched:**
  - `[NEW] frontend/twinretailai-main/src/components/judge-mode-provider.tsx` (React Context + localStorage/session persistence + keyboard handler)
  - `[NEW] frontend/twinretailai-main/src/components/judge-mode-rail.tsx` (compact floating rail, live metric bindings, chapter checklist)
  - `[MODIFY] frontend/twinretailai-main/src/components/app-shell.tsx` (add `"Judge Mode"` button + wrap `<Outlet />` with `JudgeModeProvider`)
- **Visualization / Tool Choice & Why:** Lightweight custom Radix-styled floating rail + TanStack Router `useNavigate`. Avoids heavy tour libraries (`react-joyride` / `driver.js`) that break on responsive breakpoints and bloat the main bundle (which is already `231.09 kB` gzip).
- **Provenance Badges:** Each chapter card binds the matching `ProvenanceBadge` (`OBSERVED` in Ch 1, `DERIVED`/`PREDICTED` in Ch 2–3, `SIMULATED`/`ASSUMED` in Ch 5).
- **States:**
  - *Loading:* Waits gracefully for `/api/simulator/samples` before enabling Ch 3/4 jump buttons; shows `"Resolving representative twins..."`.
  - *Empty / Insufficient-data:* If `/api/simulator/samples` lacks a segment, falls back to the first available sample ID and surfaces a notice.
  - *Error:* Displays inline API error + retry button without trapping the user in the overlay (`Esc` always exits).
- **Tests Required:** ESLint + Vite build; manual/Playwright responsive check at `1440px`, `768px`, and `360px` ensuring the rail never overlaps primary chart tooltips or mobile nav.
- **Definition of Done:** Unassisted evaluator can complete all 5 chapters in under 3 minutes via keyboard or click, every displayed metric comes live from API hooks, and `prefers-reduced-motion` is respected.

---

### Spec 3 (Rank #3 · Lens A · Score 9.0): "What Would Have to Be True?" Assumption Stress-Tester

- **Prerequisite Fix (Milestone 0):** Codex must first fix the millisecond-vs-second sessionization bug in `backend/core/learned_journey_engine.py` (lines 107 & 277: multiply `session_gap_seconds * 1000` because `events.timestamp` is Unix ms), otherwise 15m/30m/60m matrices collapse into 1.8s single-event exits (`0.994` Browse→Exit).
- **Mathematical Core (Zero Monte Carlo Noise, Microsecond Exact):**
  - `learned_journey_engine.py` defines a 4-state absorbing Markov chain: transient states $T = \{\text{Browse}, \text{Cart}\}$ and absorbing states $A = \{\text{Purchase}, \text{Exit}\}$.
  - Let $Q$ be the $2 \times 2$ transient submatrix ($T \to T$) and $R$ be the $2 \times 2$ absorption matrix ($T \to A$).
  - The **exact analytical absorption probability** starting from `Browse` is the first row of $B = (I_2 - Q)^{-1} R$! Solving a $2 \times 2$ linear system takes $< 0.01\text{ ms}$ with zero sampling variance.
  - For an intervention multiplier $m$ (e.g., `Cart -> Exit` scaled by $m \in [0.20, 1.10]$, then row-normalized):
    1. Compute baseline analytical conversion $p_0$ and Wilson lower/upper confidence bounds $[p_{\text{lo}}, p_{\text{hi}}]$ for `numRuns` (e.g., `100` or `500`).
    2. Sweep $m \in [0.20, 1.10]$ across **all three session gaps** (`900s` = 15m, `1800s` = 30m, `3600s` = 60m) to find the **Break-Even Multiplier $m^*$** where analytical $p(m^*) > p_{\text{hi}}$ (clears the 95% Wilson upper bound of baseline noise!).
- **User Flow:**
  1. On `/simulator` (under the `"Learned Engine"` tab or a compact `"Stress-Test Assumptions"` panel below the policy result), user clicks **"What Would Have to Be True?"**.
  2. Panel displays:
     - **Break-Even Verdict Banner:** e.g. `"Current RE_ENGAGEMENT assumes Cart→Exit × 0.65 (35% reduction). To statistically clear the 95% Wilson CI (N=200) under a 30m session gap, Cart→Exit must drop by at least 42% (m* ≤ 0.58)."` — or `"PASSES under 30m & 60m, FAILS under 15m"`.
     - **3-Curve Sensitivity Chart (15m / 30m / 60m):** X-axis = assumed multiplier `0.2x -> 1.1x`, Y-axis = exact Markov absorption conversion %, horizontal shaded band = Baseline 95% Wilson CI, vertical dashed marker = current `ASSUMED_INTERVENTIONS` parameter (`0.65` or `1.25`).
- **API Endpoints & Response Fields:**
  - `[NEW] GET /api/simulator/<int:visitor_id>/stress-test?intervention=RE_ENGAGEMENT&numRuns=200&trainCutoff=2015-09-01`
  - Response JSON:
    ```json
    {
      "visitorId": "C-1150086",
      "segment": "Power Buyer",
      "backoff": "segment-prior",
      "intervention": { "key": "RE_ENGAGEMENT", "targetEdge": "Cart->Exit", "assumedMultiplier": 0.65, "provenance": "ASSUMED" },
      "baseline": { "gapSeconds": 1800, "exactConversionProb": 0.0184, "wilsonCiLow": 0.0062, "wilsonCiHigh": 0.0481, "numRuns": 200 },
      "breakEven": { "requiredMultiplier": 0.58, "requiredReductionPct": 42.0, "clearsCurrentAssumption": false, "robustAcrossAllGaps": false },
      "curves": [
        { "gapSeconds": 900, "points": [{ "multiplier": 0.2, "conversionProb": 0.071 }, ...] },
        { "gapSeconds": 1800, "points": [...] },
        { "gapSeconds": 3600, "points": [...] }
      ],
      "provenance": { "matrices": "DERIVED", "absorptionMath": "DERIVED", "intervention": "ASSUMED" }
    }
    ```
- **Files Likely Touched:**
  - `[MODIFY] backend/core/learned_journey_engine.py` (add `exact_absorption_probabilities(matrix)` + `run_assumption_stress_test(...)`)
  - `[MODIFY] backend/api/simulator.py` (add `GET /api/simulator/<int:visitor_id>/stress-test`)
  - `[MODIFY] backend/openapi.json` (document new endpoint)
  - `[MODIFY] frontend/twinretailai-main/src/hooks/use-simulator.ts` & `src/lib/contracts.ts` (Zod schema + React Query hook)
  - `[NEW] frontend/twinretailai-main/src/components/assumption-stress-panel.tsx` (Recharts multi-line + `ReferenceArea` CI band + verdict banner)
  - `[MODIFY] frontend/twinretailai-main/src/routes/simulator.tsx` (mount panel in Learned Simulator view)
- **Visualization / Tool Choice & Why:** Recharts `LineChart` with `ReferenceArea` (for 95% Wilson CI noise floor) and `ReferenceLine` (for current assumed multiplier). Reuses already-loaded Recharts library with zero bundle bloat.
- **Provenance Badges:** `DERIVED` on 15m/30m/60m matrices & exact absorption curve; `ASSUMED` on the vertical reference line (`0.65` / `1.25` / `1.15`); `SIMULATED` on `numRuns` CI threshold.
- **States:**
  - *Loading:* Skeleton chart + `"Computing 15m/30m/60m Markov absorption frontier..."`.
  - *Empty / Insufficient-data:* If segment `Cart` support `< min_support` (10), display explicit warning badge `"Backed off to Population Prior due to sparse segment Cart support"`.
  - *Error:* Structured JSON error + retry button.
  - *Unreachable Break-Even:* If even `m = 0.20` never clears `wilsonCiHigh` at `numRuns`, display `"Unfalsifiable at N=runs: requires >80% Cart→Exit drop or larger N"` rather than `null`/`NaN`.
- **Tests Required:** Backend pytest in `tests/test_journey_methodology.py`:
  1. Verify `exact_absorption_probabilities` matches 10,000-run Monte Carlo mean within `3 * SE`.
  2. Verify `robustAcrossAllGaps` and `breakEven` bounds are monotonic wrt multiplier `m`.
  3. Integration test in `tests/test_integration.py` for `GET /api/simulator/<id>/stress-test` auth, 200 shape, and 400 on invalid `intervention`.
- **Definition of Done:** Clicking `"Stress-Test"` renders the 3-gap sensitivity curve in `<150 ms`, clearly flags when the current assumption fails to beat the Wilson CI, and passes backend unit + integration tests + frontend lint/build.

---

### Spec 4 (Rank #4 · Lens A · Score 9.0): Sparse-Twin Prior Shrinkage & Cold-Start Credibility Meter

- **User Flow:**
  1. On `/twin` (and inside `/prediction` header card), every visitor displays an **Evidence Credibility Meter** right beside the predicted buy probability.
  2. For the `85.79%` (`1,207,552`) visitors with `<= 2` events, instead of presenting a crisp needle alone, the UI displays:
     - **Signal Mix Bar:** e.g. `Observed Events: 1` → `90.9% Segment/Population Prior · 9.1% Personal Signal` (using an explicit shrinkage weight $w = \frac{n_{\text{events}}}{n_{\text{events}} + k}$, with smoothing constant $k = 10$ documented right in the tooltip).
     - **Beta-Binomial Credible Band:** Exact 95% Bayesian interval `[ciLow, ciHigh]` combining segment empirical buyer prior ($\alpha_0, \beta_0$) with the twin's observed events/purchases, alongside the XGBoost V2 calibrated point score.
     - **Cold-Start Guardrail Banner** (when `totalEvents <= 2`): `"Thin History Guardrail: 85.8% of RetailRocket visitors have ≤2 events. Treat point predictions as segment priors until more events arrive."`
  3. Switching from a 1-event `Passive Visitor` to a `Power Buyer` visually flips the meter from `"Prior-Dominated (Low Evidence)"` to `"History-Backed (High Evidence)"`.
- **API Endpoints & Response Fields:**
  - `[MODIFY] backend/api/twin.py` (`GET /api/twin/<int:visitor_id>`) & `[MODIFY] backend/api/prediction.py` (`GET /api/prediction/<int:visitor_id>`)
  - Additive non-breaking field `credibility` in both responses:
    ```json
    "credibility": {
      "tier": "SPARSE",
      "observedEvents": 1,
      "priorWeight": 0.9091,
      "personalWeight": 0.0909,
      "shrinkageK": 10,
      "segmentPriorBuyRate": 0.0,
      "populationPriorBuyRate": 0.008326,
      "credibleIntervalLow": 0.0002,
      "credibleIntervalHigh": 0.0241,
      "confidenceLevel": 0.95,
      "cohortSparsityShare": 0.8579,
      "provenance": "DERIVED"
    }
    ```
- **Files Likely Touched:**
  - `[NEW] backend/core/credibility.py` (shared helper computing Beta-Binomial credible interval & shrinkage weights from DuckDB segment/population counts—no duplicated logic between `twin.py` and `prediction.py`; also clean up `twin.py` line 166 stale `"weighted 90%"` narrative text while touching `twin.py`!)
  - `[MODIFY] backend/api/twin.py` & `backend/api/prediction.py`
  - `[MODIFY] frontend/twinretailai-main/src/lib/contracts.ts` (optional `credibility` object in `twinSchema` so existing tests don't break)
  - `[NEW] frontend/twinretailai-main/src/components/credibility-meter.tsx` (stacked prior-vs-personal bar + interval whisker + method tooltip)
  - `[MODIFY] frontend/twinretailai-main/src/routes/twin.tsx` & `src/routes/prediction.tsx`
- **Visualization / Tool Choice & Why:** Custom lightweight Tailwind/SVG horizontal stacked evidence bar + whisker interval inside `GlassCard`. Faster, sharper, and easier to read at `360px` mobile than a radial Recharts gauge.
- **Provenance Badges:** `OBSERVED` on `observedEvents` and `populationPriorBuyRate`; `DERIVED` on `priorWeight`, `personalWeight`, and Beta-Binomial `credibleInterval`; `PREDICTED` on XGBoost `buyProbability`.
- **States:**
  - *Loading:* Compact 2-line skeleton inside dossier card.
  - *Empty / 0 events (synthetic edge case):* `priorWeight = 1.0`, `tier = "COLD_START"`, explicit `"Zero personal events — 100% population prior"`.
  - *Insufficient-data (`<= 2` events):* First-class amber `"SPARSE (<=2 events)"` state with explanatory tooltip.
  - *Error:* Non-fatal fallback if `credibility` absent on older cached payloads.
- **Tests Required:** Backend unit test verifying `priorWeight + personalWeight == 1.0`, monotonicity of `personalWeight` with `observedEvents`, valid `[0, 1]` interval bounds, and integration check on `/api/twin/<sparse_id>` vs `/api/twin/<power_id>`.
- **Definition of Done:** Both `/twin` and `/prediction` surface explicit prior-vs-personal evidence ratios and 95% credible bands, `twin.py` stale `"weighted 90%"` text is replaced with live `evaluation_metrics.json` top feature, and all tests + lint + build pass.

---

### Spec 5 (Rank #5 · Lens B · Score 9.0): URL-Shareable Simulation Snapshot & Self-Contained Evidence Pack Export

- **User Flow:**
  1. On `/simulator`, every key control (`id`, `tab`, `policy`, `gap`, `runs`, `steps`, `seed`) syncs bidirectionally with TanStack Router URL search params (just like `/twin?id=...` already does).
  2. Clicking **"Copy Shareable Snapshot"** copies the deterministic URL (e.g. `/simulator?id=1150086&tab=learned&policy=RE_ENGAGEMENT&gap=1800&runs=200&seed=2026`). Opening that URL in a fresh tab auto-runs with the exact `seed` and reproduces identical Monte Carlo counts and Wilson CIs.
  3. Clicking **"Export Evidence Pack"** generates and downloads two client-side options (no server files written):
     - **Auditable JSON Pack (`nexora-evidence-C-1150086-seed2026.json`)**: Contains config, seed, transition matrix, Wilson CI, stress-test verdict (if run), provenance map, and dataset bounds (`2015-05-03` to `2015-09-18`, `trainCutoff`).
     - **Print-Ready HTML Brief** (opens clean print view / `window.print()` PDF on Windows with `@media print` CSS): A 1-page executive/judge brief with `Observed` / `Derived` / `Simulated` / `Assumed` stamps and explicit limitations.
- **API Endpoints & Response Fields:**
  - Zero new endpoints required! Reads from:
    - `POST /api/simulator/<visitor_id>/journey/v2` (already returns `seed`, `trainCutoff`, `backoff`, `transitionMatrix`, `metrics`, `pathFrequency`, `provenance`)
    - `GET /api/simulator/experiments` (recent reproducible records)
    - `GET /api/research` (`datasetStats`, `testSet.splitProtocol`, `modelComparison`)
- **Files Likely Touched:**
  - `[MODIFY] frontend/twinretailai-main/src/routes/simulator.tsx` (add TanStack `validateSearch` schema + sync state <-> `navigate({ search })` + add Copy Link & Export dropdown buttons)
  - `[NEW] frontend/twinretailai-main/src/lib/evidence-pack.ts` (builds versioned JSON Evidence Pack + clean print-HTML generator with XSS-safe escaping)
  - `[MODIFY] frontend/twinretailai-main/src/styles.css` (add minimal `@media print` rules hiding sidebar/nav chrome)
- **Visualization / Tool Choice & Why:** Native TanStack Router `validateSearch` + browser `Blob` download + `@media print` CSS. Avoids bloated PDF libraries (`jspdf` / `html2canvas` add 300+ KB and break on Tailwind OKLCH colors!).
- **Provenance Badges:** Exported pack preserves exact provenance keys (`DERIVED`, `SIMULATED`, `ASSUMED`) per section and includes a top-level `nonCausalDisclaimer` string.
- **States:**
  - *Loading / No Run Yet:* Export buttons remain disabled with tooltip `"Run a seeded simulation first to capture an Evidence Pack"`.
  - *Invalid URL Params:* `validateSearch` sanitizes out-of-range `gap` (snaps to `1800`), `runs` (`1..500`), or missing `seed` safely without crashing.
  - *Error:* Clipboard failure falls back to selectable URL toast/input.
- **Tests Required:** Pure TS unit test for `validateSimulatorSearch()` sanitization + `buildEvidencePackJson()` schema completeness; ESLint + Vite build.
- **Definition of Done:** Reloading or opening a shared `/simulator?...&seed=2026` URL in a new browser reproduces the exact conversion counts and CI, and exported JSON/print-HTML packs pass offline inspection with full provenance tags.

---

## 4. The Signature Moment (Demo Climax)

**"The Self-Falsifying Counterfactual"** (at ~2:15 of the 3-minute demo):

> The presenter is inside **Judge Mode (C1)** on `/simulator`. They hit **`Ctrl+K` (B2)** and type `"stress-test 1150086 re-engagement"`. In under 100 ms, NEXORA AI jumps to the **URL-pinned snapshot (B4)** (`?id=1150086&policy=RE_ENGAGEMENT&gap=1800&seed=2026`), displays the **Credibility Meter (A5)** confirming dense history vs a passive visitor, and renders the **Assumption Stress-Tester (A3)**: instead of claiming a magic "+35% uplift", the 3-curve frontier calmly shows the *exact minimum Cart→Exit reduction* required to beat the 95% Wilson confidence band across 15m, 30m, and 60m sessions—then downloads the **Evidence Pack (B4)** with the exact seed and provenance ledger.

**Why it wins:** Most AI demos try to convince judges the model is omniscient. NEXORA AI's signature moment proves the model knows **when it is guessing, how sparse the customer is, and exactly what would have to be true for a retail intervention to actually work**.

---

## 5. Dependency-Ordered Build Plan (Quota-Safe Micro-Milestones)

Each milestone is independently committable and leaves the app green (`pytest` + `eslint` + `vite build`).

```
[M0: Fix ms-vs-sec session bug] ──▶ [M1: Credibility Helper + API (A5)] ──▶ [M2: Stress-Test Solver + API (A3)]
                                                                                      │
[M3: URL Search + Evidence Pack (B4)] ◀───────────────────────────────────────────────┘
         │
         ├──▶ [M4: Ctrl+K Ask the Twin (B2)] ──▶ [M5: Judge Mode 5-Ch Tour (C1)]
```

- **Milestone 0 (Pre-Flight Fix — 0.5h, Backend):** Fix millisecond-vs-second comparison in `backend/core/learned_journey_engine.py` (`session_gap_seconds * 1000`), re-run `research/validate_journey.py` & `pytest`, and update `docs/cycle5/03-validation.md`. *Commit:* `fix: convert session_gap_seconds to milliseconds for RetailRocket timestamps`.
- **Milestone 1 (A5 — 1.5h, Backend + Frontend):** Add `backend/core/credibility.py`, wire `credibility` into `/api/twin/<id>` & `/api/prediction/<id>`, replace stale `"weighted 90%"` string in `twin.py`, build `<CredibilityMeter />` on `/twin` and `/prediction`. *Commit:* `feat: add sparse-twin prior shrinkage and credibility meter`.
- **Milestone 2 (A3 — 2h, Backend + Frontend):** Implement `exact_absorption_probabilities` + `run_assumption_stress_test` in `learned_journey_engine.py`, expose `GET /api/simulator/<id>/stress-test`, add `<AssumptionStressPanel />` on `/simulator`, add pytest verification against Monte Carlo. *Commit:* `feat: add closed-form Markov assumption stress-tester`.
- **Milestone 3 (B4 — 1h, Frontend):** Add `validateSearch` URL sync to `simulator.tsx`, copy-link button, `src/lib/evidence-pack.ts` JSON + `@media print` HTML export. *Commit:* `feat: add shareable simulation URLs and evidence pack export`.
- **Milestone 4 (B2 — 1.5h, Frontend):** Build `nl-command-parser.ts` + `<AskTwinPalette />` using existing `cmdk`, mount `Ctrl+K` in `app-shell.tsx` with inline `POST /api/simulator/<id>` preview. *Commit:* `feat: add deterministic Ctrl+K Ask the Twin command palette`.
- **Milestone 5 (C1 — 1.5h, Frontend):** Build `JudgeModeProvider` + 5-chapter `<JudgeModeRail />` binding dynamically to `/api/overview`, `/api/research`, `/api/simulator/samples`, and `/simulator?seed=2026`. *Commit:* `feat: add 5-chapter Judge Mode evidence tour`.

*(If quota ends after M1, you already have honest cold-start uncertainty; after M2, you have the signature mathematical breakthrough; after M4, you have the keyboard wow factor.)*

---

## 6. Three-Minute Demo Script & "Why This Is Different" Pitch

### One-Paragraph "Why This Is Different" Pitch

> Most retail analytics dashboards are theater: they average away 94% passive visitors, hide data leakage behind a 0.97 AUC, and slap made-up revenue lifts onto black-box sliders. **NEXORA AI** is built like an aviation instrument panel for RetailRocket's 2.75 million real events: it separates *Observed* clicks from *Derived* sessions, *Predicted* temporal propensities (`0.7581` ROC-AUC after quarantining leakage), *Simulated* seeded Monte Carlo runs, and *Assumed* policy parameters. Instead of pretending to predict the future from one click, it measures how much of a customer's score comes from population priors versus personal history—and mathematically solves for *what would have to be true* for a marketing intervention to beat random noise.

### 3-Minute Live Demo Script

- **0:00–0:30 · Hook & Judge Mode Launch (`/`):**
  - Open `/` (`Executive Overview`). Click **"Judge Mode"** in the header.
  - Say: *"RetailRocket has 2.75 million events across 1.41 million visitors—and 94.2% of them are Passive Visitors. Only 0.83% ever buy. Any model that ignores this skew is lying to you."*
- **0:30–1:05 · The Leakage Confession (`/research` — Ch 2):**
  - Hit `→` into Chapter 2. Point to the quarantined `0.9740` lifetime split vs honest temporal `0.7581` ROC-AUC (`0.000181` calibrated Brier) and the `+12.9%` temporal recommender lift (`0.0341` vs `0.0302`).
  - Say: *"Our first split got 0.974 AUC because lifetime ratios leaked future purchases. We threw it out, rebuilt a strict September holdout, and published both numbers in the app."*
- **1:05–1:45 · Cold-Start Honesty & Live Mutation (`/twin` — Ch 3 & 4):**
  - Click Chapter 3's sparse Passive Visitor: show the **Credibility Meter (A5)** reading `~91% Population Prior / 9% Personal Signal` (`<=2` events covers `85.8%` of the dataset).
  - Click `[Compare Power Buyer]` (`C-1150086`): watch the meter flip to high personal evidence, then click `[Simulate Add-to-Cart]` (`POST /api/twin/1150086/event`) to show `S_(t+1) = U(S_t, e_t)` mutating live recommendations in SQLite.
- **1:45–2:35 · The Signature Moment (`Ctrl+K` -> `/simulator` Stress-Test):**
  - Press **`Ctrl+K` (B2)**, type `"stress-test 1150086 re-engagement"`, hit Enter.
  - Land on `/simulator?id=1150086&policy=RE_ENGAGEMENT&gap=1800&seed=2026` (**B4**).
  - Point to **Assumed** vs **Simulated** provenance badges, then open **Assumption Stress-Tester (A3)**: *"Instead of pretending a coupon gives +35% lift, our closed-form 2×2 Markov solver sweeps 15m, 30m, and 60m sessions and tells you the exact break-even Cart→Exit drop needed to clear the 95% Wilson CI."*
- **2:35–3:00 · Portable Proof & Close:**
  - Click **"Export Evidence Pack"** (**B4**) to download the seeded JSON / printable brief.
  - Close: *"Every number on screen traces back to DuckDB, a hashed temporal model, or an explicit seeded simulation—zero fabricated prices, zero fake live tickers, zero black-box hype."*

---

## 7. Top 5 Skeptical Judge Questions & Honest Answers

1. **"Your temporal XGBoost precision is only 0.0437 and Recall is 0.1322 at 0.7581 AUC. Isn't that weak?"**
   - *Answer:* Look at the temporal test base rate in `evaluation_metrics.json`: `227` buyers out of `1,250,856` visitors (`0.018%`—1 in 5,510!). On an `18-bps` base rate without leakage, `0.0437` precision is **~240x lift** over random and `16x` higher precision than the `addtocart > 0` heuristic (`0.0027`), with a calibrated Brier score of `0.000181`. The `0.9740` number was fake-high due to lifetime leakage, which is why we quarantined it.
2. **"Your recommender HitRate@10 is 0.0341 (3.4%). Would a real retailer deploy that?"**
   - *Answer:* On RetailRocket, only `98` of the `1,290` September test buyers even had pre-September collaborative signal (`coverage = 0.0015` across `235,061` anonymous items with no titles or prices). Under true cold-start conditions, beating popularity (`0.0302`) by `+12.9%` (`44` hits) is real empirical signal, and we surface that sparsity explicitly rather than inflating metrics with in-session leakage.
3. **"Are your 'Mobile App' and 'In-Store POS' streams real omnichannel data?"**
   - *Answer:* No—RetailRocket is web-only (`view`, `addtocart`, `transaction`). Every `app` and `store` event in `event_pipeline.py` and `/simulator` is explicitly tagged with a **`SYNTHETIC`** provenance badge and exists solely to demonstrate how the stateful twin schema `S_t = <I, M, C, J, P>` ingests multi-channel payloads.
4. **"Doesn't your Markov simulator assume interventions have causal effects you can't prove?"**
   - *Answer:* Yes—and we never claim causality. Every policy multiplier (`0.65`, `1.25`, `1.15`) carries an **`ASSUMED`** provenance badge, the UI labels results as *hypothetical scenario analysis*, and Spec A3 (Assumption Stress-Tester) turns the question around: it computes the minimum effect size needed to beat sampling noise across 15m/30m/60m session definitions.
5. **"How do I know your Monte Carlo numbers aren't cherry-picked or hardcoded?"**
   - *Answer:* Every run in `/api/simulator/<id>/journey/v2` records its exact `seed`, `trainCutoff`, `sessionGapSeconds`, and `backoff` into `backend/artifacts/journey_experiments.jsonl`, and Spec B4 encodes those exact parameters into the URL and downloadable Evidence Pack so you can reproduce the identical path counts locally.

---

## 8. Risks, Mitigations & Cut List

| Risk | Concrete Failure Mode Observed / Possible | Mitigation |
|---|---|---|
| **Sessionization Unit Mismatch (ACTIVE BUG)** | `events.timestamp` is in **ms**, while `learned_journey_engine.py` compares `diff > 1800` (1.8 seconds), causing `0.994` Browse→Exit. | **Fix first (Milestone 0):** multiply `session_gap_seconds * 1000` in both pandas and DuckDB SQL queries and regenerate `03-validation.md`. |
| **Data Limits (No Price/Checkout/Text)** | Evaluators expect `$` revenue lift, product names, or abandonment reasons. | Never invent `$` values or SKU names; frame outcomes strictly as conversion probability, step count, and `ITEM-<id>` rank. |
| **Fake-Looking Precision on 85.8% Sparse Twins** | `1,207,552` twins have `<= 2` events; showing `0.0014` without context looks arbitrary. | Ship **A5 (Credibility Meter)** early so sparse twins visibly display `~91% Population Prior`. |
| **Bundle Bloat & Windows Toolchain Friction** | Main client chunk is already `231.09 kB` gzip; adding heavy WebGL/WASM/PDF packages risks build regressions or Windows Worker MIME/COOP issues. | Top 5 use **zero** new npm/pip dependencies (`cmdk`, `Recharts`, `TanStack Router`, `Zod`, `DuckDB` are already installed). |
| **Scope Creep & Quota Exhaustion** | Attempting WebGL (A4) or DuckDB-Wasm (B5) consumes all remaining AI quota half-finished. | Stick strictly to M0 -> M5 small commits; stop cleanly after any milestone with passing tests & build. |
| **Stale Narrative Copy** | `backend/api/twin.py` line 166 still says `"weighted 90%"` despite `evaluation_metrics.json` showing `Engagement Score = 0.4386`. | Fix in Milestone 1 alongside `credibility.py` so prose matches the model artifact. |

### Prioritized Cut List (If Time or Quota Runs Short)

1. **Cut First (Never Start Under Tight Quota):** `B5` (DuckDB-Wasm), `A4` (WebGL Lookalike Map), `C3` (Editorial Scrollytelling), `B1` (Web Worker MC), `A1` (Filmstrip), `A2` (Nudge Grid), `B3` (Full Claim Audit API).
2. **Cut Second (Milestone 5):** Drop `C1` (Judge Mode overlay) if quota gets tight — **B2 (`Ctrl+K`) + B4 (Shareable URL)** already cover demo navigation, and you can read Section 6's 3-minute script live.
3. **Cut Third (Milestone 4):** Drop `B2` (`Ctrl+K` NL parser) if needed — `app-shell.tsx` already has a working visitor-ID search bar.
4. **Cut Fourth (Milestone 3):** Drop the print-HTML generator from `B4`, keeping only TanStack `validateSearch` URL params + JSON download (~40 lines).
5. **Protected Core (Do NOT Cut):** **M0** (ms-vs-sec session fix) + **M1 (`A5` Cold-Start Credibility Meter)** + **M2 (`A3` Assumption Stress-Tester)**. Those three alone fix the engine's biggest accuracy bug and deliver an unforgettable, scientifically defensible retail digital twin.
