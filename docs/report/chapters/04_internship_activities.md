# 4. INTERNSHIP ACTIVITIES

## 4.1 Programme Structure

The internship commenced on 8 May 2026 and followed a twelve-week period of work on “F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation.” The programme required me to apply artificial-intelligence and machine-learning concepts to a practical retail problem and to document the work carried out during the internship.

The project work progressed through the following broad areas:

1. Problem study and project setup.
2. Study and exploratory analysis of the RetailRocket dataset.
3. Development of customer Digital Twin profiles.
4. Development and refinement of future-purchase prediction models.
5. Detection and correction of target-data leakage.
6. Development of a hybrid recommendation engine.
7. Preparation of the dashboard and analytical views.

## 4.2 Week-wise Summary of Activities

Table 4.1: Week-wise summary of activities

| Week | Dates in 2026 | Topics and work completed |
|---|---|---|
| Week 1 | 8 May - 14 May | I studied the project problem, internship objectives and the role of artificial intelligence in retail personalisation. I reviewed the intended modules, identified the main customer-journey questions and began studying suitable machine-learning and data-processing methods. |
| Week 2 | 15 May - 21 May | I studied customer behaviour analysis, event logs and recommendation concepts. I reviewed the Digital Twin idea and prepared a working plan for data loading, feature engineering, prediction and recommendation. |
| Week 3 | 22 May - 28 May | I set up the Python and notebook environment and studied the structure of the RetailRocket dataset. I reviewed the raw event fields and planned the conversions, cleaning steps and exploratory calculations required for the project. |
| Week 4 | 29 May - 4 June | I began preparing the project workspace and dataset-processing workflow. I examined the visitor, item and category relationships and planned the modules for exploratory analysis and customer profiling. |
| Week 5 | 5 June - 11 June | I carried out Module 1 exploratory analysis. I analysed the event counts, event types, visitor activity, item popularity, daily activity and conversion funnel. I prepared the first data-quality findings and aggregates for the team’s implementation work. |
| Week 6 | 12 June - 18 June | I developed the customer-level features required for Module 2. I worked on view counts, cart additions, purchases, engagement scores and behavioural classification, and generated the Digital Twin profile structure. |
| Week 7 | 19 June - 25 June | I developed and organised the future-purchase prediction data prepared for Module 3. I tested customer and behavioural features with Logistic Regression, Random Forest, XGBoost and Gradient Boosting. |
| Week 8 | 26 June - 2 July | I reviewed the prediction results and identified purchase-derived features that allowed the models to learn information too closely related to the purchase outcome. I rebuilt the prediction features in a leakage-controlled V2 approach using point-in-time customer activity. |
| Week 9 | 3 July - 9 July | I studied the customer and item interactions required for Module 4 and contributed to the hybrid recommendation workflow. I worked with popularity, collaborative and customer-segment information and prepared the temporal recommendation evaluation. |
| Week 10 | 10 July - 16 July | I refined the recommendation notebook and held-out evaluation, separating the historical training period from the September test transactions. I prepared the result tables and began organising the analytical dashboard views. |
| Week 11 | 17 July - 23 July | I integrated the Digital Twin and model outputs into the project presentation workflow. I reviewed the profile fields, prediction results and recommendation outputs for consistency and prepared the analytical visualisations for the dashboard. |
| Week 12 | 24 July - 30 July | I consolidated and documented the work completed in the first twelve weeks. I reviewed the exploratory findings, Digital Twin modules, prediction workflow and recommendation outputs and prepared them for team review and internship reporting. |

## 4.3 Exploratory Data Analysis

The exploratory phase focused on understanding the historical RetailRocket event log. The dataset contained 2,756,101 events, 1,407,580 unique visitors and 235,061 unique items. The event records were divided into views, add-to-cart actions and transactions.

I analysed the customer funnel and the distribution of events over time. The recorded conversion results were 2.60 percent for view-to-cart, 32.39 percent for cart-to-purchase and 0.843 percent for view-to-purchase. I also examined popular items and visitor-level behaviour so that the later modules could use aggregated customer features rather than individual event records.

The resulting data was used to calculate customer activity, purchase frequency, engagement scores and funnel indicators. This stage also helped me identify the data-quality and feature-selection considerations that affected the Digital Twin and prediction modules.

## 4.4 Digital Twin Development

I developed the Digital Twin profile as a customer-level representation of observed behaviour. Each profile summarised the customer’s interactions through fields such as:

- total views;
- add-to-cart actions;
- completed purchases;
- engagement score and engagement percentile;
- customer segment;
- funnel position;
- purchase-intent score;
- customer-value tier;
- behavioural type.

The profile-generation workflow produced 1,407,580 customer twins. It identified 11,719 customers with purchases and divided the population into behavioural categories such as Passive Visitor, Window Shopper, Engaged Browser, Buyer and Power Buyer.

This work converted raw event sequences into structured profiles that could be used for scoring, segment comparison and recommendation. The Digital Twin therefore became the shared behavioural basis for the project rather than a single-purpose analytical output.

## 4.5 Future-Purchase Prediction Work

The future-purchase prediction work began with customer-level behavioural features. The initial models included Logistic Regression, Random Forest, XGBoost and Gradient Boosting. The first notebook outputs reported perfect or nearly perfect scores.

The unusually strong results indicated a problem in the feature design. I found that purchase-derived features could reveal the outcome to the model, allowing the initial evaluation to give misleadingly optimistic scores. I identified this leakage and rebuilt the prediction workflow as the leakage-controlled V2 implementation.

The V2 model used eight point-in-time behavioural features, including engagement score, engagement percentile, cart activity, prior event totals and the view-to-cart rate. These features were constructed from observations before the prediction cutoff, rather than from full-lifetime Digital Twin totals. The training and test periods were separated so that future purchase activity was not included in the observation features:

- the validation observation period ended before 15 August 2015, with purchases from 15 August to 31 August 2015 used as the target;
- the test observation period ended before 1 September 2015, with later transactions used as the target.

The temporal XGBoost result was 0.9993 accuracy, 0.0437 precision, 0.1322 recall, 0.0657 F1 and 0.7581 ROC-AUC on a test set of 1,250,856 customers containing 227 purchasers. These V2 figures were materially lower than the initial perfect model results because they reflected a future-purchase temporal split rather than purchase-derived lifetime features.

A later stricter temporal re-evaluation confirmed that the prediction problem remained difficult and that much lower precision and recall were realistic for this highly imbalanced historical setting. This re-evaluation was treated as a methodological limitation and follow-up activity, not as the main internship result.

## 4.6 Recommendation-Engine Work

The team developed a hybrid recommendation approach that combined collaborative signals, customer-segment patterns and item popularity. I prepared and used the item, customer and transaction information needed to evaluate the recommendations consistently.

The recommender used a temporal holdout: May-August 2015 interactions formed the prior period, while September 2015 transactions formed the test period. The evaluation covered 1,290 September customers and recorded 44 hits.

The hybrid recommender achieved HitRate@10 of 0.0341, compared with 0.0302 for a popularity baseline. It also recorded Precision@10 of 0.0035 and a 12.9 percent recorded uplift. The temporal split was intended to prevent future September transactions from being used during model preparation.

## 4.7 Dashboard and Analytical Presentation

During the later part of the twelve-week period, I began preparing analytical views that could present Digital Twin segments, event and funnel information, prediction outputs and recommendation results clearly. The dashboard work required the analytical outputs to be organised consistently and to avoid presenting the initial leakage-affected prediction values as final results.

The dashboard was developed as an early interface for the project analysis and presentation of the core data and model work.

## 4.8 Weekly Project Challenges

Table 4.2: Weekly project challenges

| Week | Challenge | Work carried out |
|---|---|---|
| Week 1 | Understanding the retail-personalisation problem | Studied the project objectives, customer-journey concepts and the role of a Digital Twin |
| Week 2 | Translating customer behaviour into measurable features | Reviewed event types and planned profile fields and engagement indicators |
| Week 3 | Working with a large historical dataset | Planned data loading, timestamp processing and exploratory aggregation |
| Week 4 | Structuring the project workflow | Organised the data-processing, notebook and module sequence |
| Week 5 | Understanding the retail funnel | Calculated event counts, conversion rates and item and visitor distributions |
| Week 6 | Creating meaningful customer profiles | Designed customer-level features and behavioural segments |
| Week 7 | Building a reliable prediction pipeline | Prepared features and compared several machine-learning models |
| Week 8 | Avoiding misleading prediction scores | Identified purchase-derived leakage and rebuilt the point-in-time feature set |
| Week 9 | Preventing future information from affecting recommendations | Applied a temporal holdout and separated prior interactions from test purchases |
| Week 10 | Comparing recommender methods fairly | Calculated the hybrid recommender and popularity-baseline metrics |
| Week 11 | Keeping analysis outputs consistent | Reviewed profile, prediction and recommender fields for presentation |
| Week 12 | Consolidating twelve weeks of work | Prepared the technical summary and final records of internship activities |

## 4.9 Additional Work and Later Extensions

The project team also completed an initial Flask API and React dashboard integration during the broader internship period. This integration is recorded separately from the weekly analytical sequence rather than being assigned to a specific week.

Post-internship project extensions included DuckDB-based analytics, SQLite-backed persistent Digital Twin state, a Markov journey engine, a synthetic omnichannel event generator, authentication, temporal retraining and further prediction evaluation, OpenAPI documentation and automated tests. These features are not included among the twelve weekly activities above.

## 4.10 Principal Internship Deliverables

The principal work completed during the twelve-week period was:

1. A study of the project problem and a prepared technical workflow.
2. Exploratory analysis of the RetailRocket event dataset.
3. Feature engineering for customer Digital Twin profiles.
4. Generation of behavioural customer segments and twin fields.
5. Development and comparison of future-purchase prediction models.
6. Detection and correction of purchase-derived feature leakage.
7. A point-in-time temporal prediction approach.
8. Development and temporal evaluation of a hybrid recommendation workflow.
9. Preparation of analytical dashboard views and project documentation.
