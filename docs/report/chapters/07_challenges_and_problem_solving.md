# 7. CHALLENGES AND PROBLEM SOLVING

## 7.1 Challenges Encountered

The project involved analysing a large historical event dataset and converting it into customer-level profiles, prediction features and product recommendations. The main challenges were ensuring that the derived features represented customer behaviour consistently and that model evaluations reflected information available at the time of prediction.

### 7.1.1 Understanding and Summarising Event Data

The RetailRocket dataset recorded individual views, add-to-cart actions and transactions for a large number of visitors and items. These event records had to be interpreted before they could support the project objectives. I analysed the event types and visitor activity, then used customer-level summaries to make the data more suitable for profiling and modelling.

This helped me understand how raw events could be transformed into interpretable measures such as activity counts, conversion rates and engagement. It also provided a consistent starting point for the Digital Twin and later analytical modules.

### 7.1.2 Representing Customers Through Digital Twin Profiles

A customer profile needed to summarise different kinds of activity without reducing behaviour to a single measure. I worked with fields such as views, cart additions, purchases, engagement, funnel position and behavioural segment. A challenge was to make these fields useful across the project while keeping the profile understandable.

I addressed this by using a structured customer-level profile and by deriving engagement and segment information from the observed interaction patterns. The profiles supported segmentation and recommendation, while prediction used separate time-bounded features to avoid using full-lifetime behaviour as if it were known in advance.

### 7.1.3 Detecting Purchase-Related Feature Leakage

The first prediction models produced perfect or nearly perfect scores. These results appeared unusually strong for the task, so I reviewed how the prediction features related to the purchase outcome. I found that purchase-derived information could reveal the target to the model, making the initial scores unreliable.

I rebuilt the feature workflow as a leakage-controlled V2 approach. The revised features were based on behavioural information available before the prediction period, rather than on the future purchase outcome. I also used a time-based separation between observation data and future transactions. This produced more realistic results and made the limitations of the prediction task clearer.

### 7.1.4 Interpreting Results for an Imbalanced Prediction Task

Purchasers formed a small minority of the test population. As a result, accuracy alone could make a model appear effective even when it identified relatively few future purchasers. I therefore considered precision, recall, F1 and ROC-AUC alongside accuracy when reviewing the V2 results.

This comparison showed why a high accuracy value should not be interpreted as strong purchaser identification. It also helped me communicate the model’s performance more carefully and avoid presenting the initial leakage-affected scores as final results.

### 7.1.5 Preventing Future Information in Recommendation Evaluation

The recommendation workflow also required a clear separation between historical interactions used to form recommendations and transactions used to evaluate them. Without a temporal holdout, information from future purchases could influence the recommendation process and overstate its usefulness.

I used May-August 2015 interactions as the prior period and September 2015 transactions as the test period. I compared the hybrid recommender with a popularity baseline using the same evaluation period. This provided a more meaningful comparison, while the low absolute recommendation scores remained an important limitation.

### 7.1.6 Presenting Analytical Outputs Clearly

The project produced outputs from several modules, including exploratory analysis, customer profiles, prediction and recommendations. A further challenge was to organise these outputs so that they could be reviewed together without confusing preliminary results with the corrected prediction workflow.

I organised the analytical information around the customer profile and the module outputs, and treated the dashboard as a presentation layer for the analysis. The initial prediction scores were not used as final results after the leakage issue was identified.

## 7.2 Problem-Solving Approach

The challenges helped me develop a repeatable approach to technical problem solving:

1. Understand the source data and the meaning of its fields.
2. Convert event-level records into customer-level features appropriate to the task.
3. Check whether each feature would genuinely be available at prediction time.
4. Investigate results that appear inconsistent with the problem context.
5. Separate historical observations from future outcomes during evaluation.
6. Compare suitable metrics and explain limitations rather than relying on a single score.
7. Present analytical outputs in a form that distinguishes the different project modules.

This process made the modelling work more reliable and improved the clarity of the project results.

## 7.3 Key Lessons Learned

The most important lesson was that a model’s numerical score is only meaningful when the data preparation and evaluation design are appropriate. The initial prediction results demonstrated that feature leakage can produce impressive but misleading performance. Reviewing feature provenance and using a time-based split helped me identify and address that problem.

I also learned that imbalanced data requires careful metric selection, that recommendations should be evaluated on interactions held out from the recommendation-building period, and that customer profiles must be both analytically useful and interpretable. These lessons strengthened my approach to data analysis, machine learning and responsible reporting.
