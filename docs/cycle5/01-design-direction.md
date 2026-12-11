# M1 — Design Direction

## Direction

**Editorial Retail Observatory**

A quiet, evidence-led intelligence workspace. The product should feel like a precise operations desk rather than a SaaS template: strong editorial titles, compact data typography, asymmetric layouts, direct labels, visible provenance, and deliberately sparse surfaces.

## Type

- Display: Fraunces Variable
- Text: Geist Variable
- Data: JetBrains Mono Variable
- Scale: 12/14/16/20/24/32/48 px
- Data values use tabular numerals and mono where the value is a metric or identifier.

## Color

The existing OKLCH token system remains the source of truth.

- Primary: deep teal for real customer and system states
- Ember: attention, intervention and simulated change
- Rose: negative/loss
- Emerald: positive/observed gain
- Violet: derived/model values only
- Neutral: warm cream in light mode and deep ink in dark mode

Semantic contrast must meet WCAG AA. The shell and chart surfaces must not rely on color alone.

## Surface Rules

- No decorative gradients
- No glassmorphism
- No glow
- Minimal elevation
- 6 px small, 8 px medium, 12 px large radii
- 4 px base spacing grid
- Tables use 1 px borders and restrained zebra-free row hover
- Cards are section containers, not a repeating dashboard motif

## Component Rules

- PageHeader: editorial title plus one-sentence interpretation
- ProvenanceBadge: visible data provenance with an explanatory tooltip
- Tabs: one active underline or solid local control, never both
- Filters: small, explicit, persistent
- Charts: direct labels or compact legends, one-line interpretation, and provenance
- Tables: sticky headers for dense data and horizontal overflow on small widths
- Loading: local skeleton or small spinner plus method text
- Empty: explain missing data and the safe next action
- Error: show the API error and a retry action when available

## Provenance Vocabulary

- `Observed`: empirically present in the source event/data set
- `Derived`: computed from observed data
- `Predicted`: model output
- `Simulated`: Monte Carlo or counterfactual scenario result
- `Assumed`: value supplied as a scenario parameter, not learned

## Motion

- 120 ms micro feedback
- 240 ms route/surface transitions
- 500 ms probability or policy comparison changes
- Honor `prefers-reduced-motion`
- Never animate a value toward a number that is not in the returned API payload

## Application Shell

NEXORA AI is the product name. The shell keeps:

- customer search
- workspace navigation
- live data source status
- light/dark mode
- account controls

Navigation names stay direct: Executive, Twin, Cohort, Prediction, Recommendations, Simulator, Research, Architecture.
