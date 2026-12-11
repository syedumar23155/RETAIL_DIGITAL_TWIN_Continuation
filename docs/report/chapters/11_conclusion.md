# 11. CONCLUSION

## 11.1 Summary

The twelve-week internship at the Centre for Artificial Intelligence and Machine Learning, Osmania University, provided an opportunity to apply computer science and machine-learning concepts to the project “F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation.”

My work focused on the project’s data and machine-learning pipeline. I analysed the historical RetailRocket dataset, developed customer-level behavioural features and Digital Twin profiles, investigated future-purchase prediction models, identified purchase-derived feature leakage and rebuilt the prediction workflow using point-in-time behavioural information. I also contributed to the hybrid recommendation workflow and the presentation of analytical outputs.

An important outcome of the work was learning to evaluate model results critically. The first prediction models produced perfect or nearly perfect scores, but review of their features revealed that purchase-derived information could disclose the target. Rebuilding the feature workflow and using a temporal evaluation approach provided a more responsible basis for interpreting the results. The recommendation evaluation similarly used a later period to test against prior interactions.

The project used historical RetailRocket data and did not connect to a live retail feed. Offline and mobile channel information, where represented, was synthetic. The results should therefore be understood within the limits of the dataset and evaluation periods rather than as an indication of live retail performance.

## 11.2 Future Scope

Further work could improve the reliability and usefulness of the project in several ways:

1. Evaluate prediction models across additional time periods and continue to assess performance using metrics suitable for the imbalanced purchase outcome.
2. Test the recommendation workflow across additional temporal holdouts and compare ranking methods using consistent evaluation measures.
3. Validate the customer profiles and models on additional real retail datasets, subject to appropriate access and privacy safeguards.
4. Improve the analytical interface so that historical analysis, model limitations and synthetic channel examples are clearly distinguished.
5. Consider integration with live retail data only if a suitable feed, permissions and privacy controls become available.

These are possible directions for continued development. They were not required to complete the principal analytical work documented for the internship.
