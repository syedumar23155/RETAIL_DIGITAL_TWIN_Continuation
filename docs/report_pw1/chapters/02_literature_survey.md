# Chapter 2: Literature Survey

## 2.1 Digital Twins and Customer-State Representation

In industrial engineering, digital-twin frameworks describe virtual replicas synchronized with physical products or manufacturing processes through continuous sensor telemetry and physics- or data-driven models [2]. Applying this paradigm to retail customer analytics requires precise conceptual scoping: unlike industrial machinery monitored via physical IoT sensors, a customer digital twin derived from e-commerce event logs is an **event-driven analytical state representation** rather than a sensor-synchronized cyber-physical asset.

Drawing on Tao et al. [2], we decided to avoid equating a static customer summary row with a true digital twin. Instead, our planned design represents each shopper as a mutable state tuple encompassing identity, behavioral memory, active session context, funnel journey stage, and predictive outputs. Incoming events mutate this state incrementally so that recency, category affinity, and cart dynamics evolve sequentially while maintaining strict separation between observed historical logs and generated scenario events.

## 2.2 Recommendation from Implicit Feedback

Recommender-system research broadly categorizes ranking architectures into collaborative filtering, content-based filtering, and hybrid methods that combine multiple behavioral and semantic signals [3]. Unlike explicit star-rating platforms, retail clickstreams record **implicit feedback**—product views, cart additions, and completed purchases. Hu, Koren, and Volinsky [4] establish two foundational properties of implicit feedback: first, interaction types vary in confidence (a transaction or cart addition expresses stronger preference than a casual view); second, the absence of an event is ambiguous and does not imply negative preference.

In addition, retail catalogs exhibit extreme long-tail sparsity and frequent cold-start visitors lacking prior history. Based on Ricci et al. [3] and Hu et al. [4], we decided on a hybrid recommendation strategy anchored by an interpretable popularity baseline for zero-history users, layered with item co-occurrence signals, category-hierarchy semantics, and runtime session-context re-ranking. To ensure low-latency API responses, we also decided to pre-compute item indexes offline rather than fitting recommenders inside request handlers.

## 2.3 Customer Journeys and Markov Models

Customer-journey analytics models consumer behavior as ordered sequences of states and touchpoints rather than isolated events. Anderl et al. [5] introduce a graph-based attribution framework employing first- and higher-order Markov walks over observed customer pathways to estimate how individual touchpoints contribute to conversion probabilities. Complementarily, de Haan, Wiesel, and Pauwels [6] investigate multichannel conversion paths across online advertising channels and demonstrate the analytical advantages of sequence-aware attribution over simplistic last-touch or first-touch heuristics.

While Markov transition models effectively summarize sequential dependencies across funnel states, transition matrices estimated from observational web logs do not independently establish causal effects under real-world marketing interventions [5], [6]. Accordingly, we decided to scope our planned Markov and Monte Carlo engine as a **counterfactual scenario simulator**—comparing baseline transition dynamics against parameterized intervention policies—while explicitly labeling all simulated uplifts and synthetic mobile/store pathways as model-generated projections rather than empirical causal findings.

## 2.4 Leakage and Temporal Evaluation

Data leakage occurs when information unavailable at the moment of prediction inadvertently enters feature construction, model training, or validation, producing inflated accuracy estimates that fail under deployment conditions [7]. Kaufman et al. [7] identify target leakage and temporal boundary violations as common sources of invalid predictive models. In e-commerce forecasting, computing features from purchase-derived indicators or aggregating customer activity across an entire dataset lifetime exposes future transactions inside supposedly historical inputs.

Closely related, Bergmeir, Hyndman, and Koo [8] examine cross-validation validity in time-ordered forecasting settings and demonstrate why naive random splitting can compromise chronological integrity when temporal dependencies exist. Guided by Kaufman et al. [7] and Bergmeir et al. [8], we decided to prohibit random lifetime splits in our modeling pipeline and mandate strict **point-in-time feature extraction** prior to fixed observation cutoffs, coupled with chronological validation and holdout evaluation windows.

## 2.5 Research Synthesis and Project Scope

Synthesizing the surveyed literature reveals four complementary design requirements that directly shape our planned Retail Digital Twin architecture: stateful event-driven representation [2], confidence-aware hybrid implicit-feedback ranking [3], [4], sequence-aware Markov journey modeling [5], [6], and leakage-free chronological validation [7], [8]. Table 2.1 maps each research theme to the concrete architectural decisions finalized during Project Work-I.

**Table 2.1: Research synthesis mapping literature insights to planned project decisions**

| Research Area & Sources | Core Insight from Literature | Identified Limitation / Risk | Planned Project Decision |
|---|---|---|---|
| Industrial & Behavioral Digital Twins [2] | Virtual state synchronized with observed entity behavior | Retail logs lack live physical IoT sensors | Define `S(t)` as a mutable analytical state tuple with strict provenance labels |
| Implicit-Feedback Recommenders [3], [4] | Views, carts, and purchases carry unequal confidence; missing events are ambiguous | Cold-start users and sparse item catalogs degrade collaborative filtering | Combine popularity baseline, co-occurrence, category tree, and session context offline |
| Sequential Journey & Markov Attribution [5], [6] | Graph-based Markov transitions capture path dependencies across touchpoints | Observational transitions do not prove causal real-world lift | Use Markov & Monte Carlo rollouts strictly for labeled counterfactual exploration |
| Data Leakage & Temporal Validation [7], [8] | Features must respect prediction-time information boundaries and chronology | Random lifetime splits and post-cutoff aggregates cause severe leakage | Enforce point-in-time cutoffs before `T` and chronological train/val/test partitions |
| Empirical Benchmark Selection [1] | Longitudinal visitor IDs and timestamps enable stateful sequence modeling | Merging disparate datasets breaks IDs and calibration | Use RetailRocket [1] solely as empirical universe; add calibrated synthetic channels |

At this Project Work-I stage, this literature synthesis defines our complete scientific boundary and architectural plan; dataset ingestion, model training, and empirical verification will be executed in Project Work-II.
