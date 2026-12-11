# 5. WORK ACCOMPLISHED

## 5.1 Title

F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation

## 5.2 Objective

The project was framed as a data-driven retail customer-journey simulation. During the internship, the work focused on four analytical modules: exploratory data analysis, Digital Twin profile generation, future-purchase prediction and hybrid recommendation.

The objective of my personal work was to lead the machine-learning and data-pipeline work. I prepared and analysed customer-event data, engineered behavioural features, developed Digital Twin profiles, investigated prediction leakage and temporal evaluation, and contributed to the hybrid recommendation workflow and analytical output.

## 5.3 Dataset and Project Context

The only empirical dataset used in the project was RetailRocket [1]. The dataset contained 2,756,101 historical event records collected from 1,407,580 unique visitors and 235,061 unique items. The event types were view, add-to-cart and transaction.

The dataset represents past retail activity and does not provide a live external retail feed. Offline and mobile channel data were synthetic and were not treated as observed customer behaviour. The project therefore focused on historical customer interactions and on the derivation of reproducible customer profiles and model features.

Table 5.1: Dataset summary

| Item | Recorded value |
|---|---:|
| Event records | 2,756,101 |
| Unique visitors | 1,407,580 |
| Unique items | 235,061 |
| View events | 2,664,312 |
| Cart-addition events | 69,332 |
| Transaction events | 22,457 |
| Customers with purchases | 11,719 |

## 5.4 System and Module Architecture

The project was organised as a data pipeline that moved from raw event records to customer profiles and analytical outputs. The raw event log supported exploratory analysis and customer aggregation. Customer-level aggregates were used to create Digital Twin profiles; prediction and recommendation evaluations used time-bounded interaction data to keep future outcomes separate from prior observations.

Figure 5.1: Project architecture

![Project architecture](../figures/figure_5_1_project_architecture.png)

The analytical modules were:

1. Module 1 - Exploratory data analysis.
2. Module 2 - Customer Digital Twin generation.
3. Module 3 - Future-purchase prediction.
4. Module 4 - Hybrid recommendation.

The architecture was designed so that customer-level features were derived once and reused across the profile, prediction and recommendation modules. This separation supported easier interpretation and reduced repeated data-processing steps.

The project also received an initial Flask API and React dashboard integration as a team activity. This is distinguished from my principal analytical contributions and is described in Section 5.9.

## 5.5 Methodology

Figure 5.2: Work methodology

![Work methodology](../figures/figure_5_2_methodology.png)

### 5.5.1 Exploratory Data Analysis

I loaded the RetailRocket event data and analysed event types, unique visitors, items, timestamps and conversion behaviour. I calculated the overall view, cart and purchase counts and examined the distribution of activity over time.

The main funnel results were:

- view-to-cart rate: 2.60 percent;
- cart-to-purchase rate: 32.39 percent;
- view-to-purchase rate: 0.843 percent.

I also prepared the visitor-level aggregates used to determine total views, cart additions, purchases and engagement. These aggregates became the base features for Digital Twin generation.

### 5.5.2 Digital Twin Engine

I used the customer aggregates to create a behavioural Digital Twin for every visitor. Each twin represented the customer through lifetime activity counts, conversion rates, percentile rankings, engagement level, funnel position and behavioural segment.

The Digital Twin fields included:

- total views;
- total add-to-cart actions;
- completed purchases;
- total events;
- engagement score and engagement percentile;
- view-to-cart, cart-to-purchase and view-to-purchase rates;
- customer segment;
- funnel position;
- purchase-intent score;
- customer-value tier;
- behavioural type.

The engine generated 1,407,580 customer profiles. The 11,719 purchasers were represented separately from non-purchasing visitors. The segment logic classified customers as Passive Visitor, Window Shopper, Engaged Browser, Buyer or Power Buyer according to interaction and purchase patterns.

### 5.5.3 Future-Purchase Prediction Methodology

The prediction work began with Logistic Regression, Random Forest, XGBoost and Gradient Boosting models. The first notebook outputs reported approximately perfect scores. Further review showed that the feature construction used purchase-derived information that could be available in the same lifetime period as the target, making the results leakage-affected.

I therefore identified and removed purchase-derived target information from the feature set and rebuilt the workflow as a leakage-controlled V2 model. The V2 implementation used eight point-in-time behavioural features, constructed from activity available before the relevant prediction cutoff rather than from full-lifetime profile totals:

1. total views;
2. total add-to-cart actions;
3. view-to-cart rate;
4. cart-activity flag;
5. engagement score;
6. total prior events;
7. activity ratio;
8. engagement percentile.

Figure 5.3: Temporal prediction split

![Temporal prediction split](../figures/figure_5_3_temporal_prediction_split.png)

The temporal split separated observations from future targets:

- validation observation: customer activity before 15 August 2015;
- validation target: purchases from 15 August through 31 August 2015;
- test observation: customer activity before 1 September 2015;
- test target: future transactions from 1 September 2015 onward.

This method ensured that future purchases were not used to construct the observation features.

### 5.5.4 Hybrid Recommendation Methodology

The hybrid recommendation workflow combined:

- popularity-based item ranking;
- item co-occurrence and collaborative signals;
- customer-segment patterns;
- the prediction-derived purchase propensity for selecting recommendation strategy weights.

The recommender used only prior events to build the interaction history. The temporal holdout used May-August 2015 events for training information and September 2015 transactions for test evaluation. This separated the test purchases from the recommendation-building period.

## 5.6 My Role

I led the ML and data-pipeline work for the project. My principal responsibilities were:

1. Preparing and validating the historical event dataset.
2. Designing customer-level behavioural features.
3. Developing the Digital Twin profile structure.
4. Building and comparing the initial future-purchase prediction workflow.
5. Identifying purchase-derived data leakage.
6. Rebuilding the point-in-time V2 feature set.
7. Preparing temporal model and recommender evaluations.
8. Organising model and profile outputs for the analytical views and report.

Where work was shared, I worked with the project team to combine data analysis, machine-learning results and dashboard presentation. My personal work did not include presenting mobile or offline behaviour as real operational data: those channels were synthetic in the project.

## 5.7 Evaluation Results

### 5.7.1 Digital Twin Results

The Digital Twin workflow produced a reusable profile for each of the 1,407,580 RetailRocket visitors. The profile supplied behavioural values that could be compared between segments and used as feature inputs. The purchaser population was 11,719 customers, and the generated records included the engagement score, percentile and customer segment.

Table 5.2: Digital Twin result summary

| Result | Value |
|---|---:|
| Generated customer profiles | 1,407,580 |
| Customers with purchases | 11,719 |
| Main behavioural segments | Passive Visitor, Window Shopper, Engaged Browser, Buyer, Power Buyer |
| Main profile fields | Counts, conversion rates, engagement, funnel position, segment and value tier |

### 5.7.2 Prediction Results

The initial perfect or nearly perfect prediction scores were not used as final results because they were affected by purchase-derived features. The temporal V2 XGBoost evaluation result is shown below.

Table 5.3: Temporal V2 XGBoost prediction result

| Metric | Result |
|---|---:|
| Accuracy | 0.9993 |
| Precision | 0.0437 |
| Recall | 0.1322 |
| F1 | 0.0657 |
| ROC-AUC | 0.7581 |
| Test set size | 1,250,856 |
| Purchasers in test set | 227 |

The accuracy was high because the customer population was highly imbalanced, while the precision and recall showed that future purchaser identification remained difficult. The ROC-AUC of 0.7581 showed useful ranking behaviour, but it did not imply that all customers could be classified correctly.

A later and stricter temporal re-evaluation produced substantially lower values under the broader implementation. It was retained as a limitation and follow-up result rather than as the principal internship-period result.

### 5.7.3 Recommendation Results

The recommendation evaluation used a temporal holdout based on May-August 2015 training interactions and September 2015 test transactions. The hybrid recommender was compared with a popularity baseline.

Table 5.4: Temporal recommendation result

| Metric | Hybrid recommender | Popularity baseline |
|---|---:|---:|
| HitRate@10 | 0.0341 | 0.0302 |
| Precision@10 | 0.0035 | 0.0030 |
| Customers evaluated | 1,290 | 1,290 |
| Total hits | 44 | Not separately reported |
| Recorded uplift | 12.9 percent | Reference baseline |

The temporal hybrid recommender achieved a higher HitRate@10 than the popularity baseline. The absolute values were low, reflecting the sparse nature of the event data and the difficult held-out recommendation task.

## 5.8 Limitations

1. The project used the historical RetailRocket dataset only. No live retail feed was used, and its findings cannot be assumed to represent the current behaviour of any specific retailer.
2. The dataset was highly imbalanced: only 227 buyers were present in the 1,250,856-customer temporal test set.
3. The initial prediction results were affected by purchase-derived leakage and were not treated as final model results.
4. The corrected temporal model showed lower precision and recall than the initial models, indicating that a high accuracy value did not represent strong purchaser detection.
5. The recommender evaluation used a small historical September holdout and generated low absolute hit and precision values.
6. Offline and mobile channel information was synthetic and was not presented as observed real-world channel behaviour.
7. The Digital Twin and analytical outputs described historical customer patterns rather than live, continuous customer journeys.
8. The dashboard, API, persistent state and additional project extensions should be validated as a complete system before being described as an operational implementation.

## 5.9 Later Extensions and Follow-up Work

After the principal twelve-week analytical work, the project was further extended with DuckDB-based analytics, SQLite-backed twin persistence, a Markov journey engine, synthetic omnichannel event generation, authentication, OpenAPI documentation, temporal retraining and automated tests.

These components are post-internship extensions and are not presented as twelve-week internship activities. Streamlit and Plotly belong to legacy or abandoned interface work and are not current implementation components.

## 5.10 Project Screenshots

Figures 5.4-5.6 show selected project interfaces. They are illustrative screenshots and do not imply that every displayed interface was completed during the twelve-week internship. Figure 5.6 shows an interactive scenario simulation using historical project data, not a live retail feed.

**Figure 5.4: Executive overview of the customer Digital Twin portfolio.**

![Executive overview of the customer Digital Twin portfolio](../figures/figure_5_4_executive_overview.png)

**Figure 5.5: Representative Digital Twin profile based on historical visitor activity.**

![Representative Digital Twin profile](../figures/figure_5_5_digital_twin_explorer.png)

**Figure 5.6: Journey scenario simulation and simulated purchase-probability response.**

![Journey scenario simulation](../figures/figure_5_6_journey_simulator.png)
