# 1. INTRODUCTION

## 1.1 Overview of the Internship

I undertook a twelve-week summer internship at the Centre for Artificial Intelligence and Machine Learning (CoE, AIML), Osmania University, beginning on 8 May 2026. The internship was carried out as part of the academic requirements of the B.E. Computer Science and Engineering programme of Muffakham Jah College of Engineering and Technology (MJCET), Osmania University, for the academic year 2025-2026.

The assigned project was titled **F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation**. It was carried out by a three-member team, and I led the machine-learning and data-pipeline work.

The project focused on the analysis of historical RetailRocket customer-event data [1] and the development of a digital representation of customer behaviour. During the internship period, the work included exploratory data analysis, Digital Twin profile generation, future-purchase prediction, a hybrid recommendation engine and preparation of analytical views.

## 1.2 Problem Statement

The project addressed how historical retail-event data could be transformed into interpretable customer profiles and used to support future-purchase analysis and product recommendations. The technical challenge was to represent customer behaviour from views, cart additions and transactions while ensuring that information from future purchases did not leak into prediction or recommendation evaluation.

## 1.3 Objectives of the Internship

The objectives of the internship were:

1. To obtain practical experience of applying computer science, data engineering and machine-learning concepts to a retail analytics problem.
2. To work with a large historical retail-event dataset and understand its structure, quality and limitations.
3. To develop customer Digital Twin profiles from observed behaviour and purchase patterns.
4. To study the effect of temporal splitting and leakage control in future-purchase prediction and recommendation.
5. To gain experience in developing analytical pipelines and preparing dashboard components that communicate project findings.
6. To improve the ability to investigate, document and present technical work in a team environment.
7. To connect the knowledge obtained during the internship with the subjects and programme outcomes of the B.E. Computer Science and Engineering curriculum.

### 1.3.1 Project-Specific Objectives

1. To analyse the RetailRocket dataset and create a reliable customer-level feature set based on views, cart additions and transactions.
2. To generate customer Digital Twin profiles using engagement, purchase and behavioural attributes.
3. To develop and evaluate future-purchase prediction and hybrid recommendation models using temporally separated data.

## 1.4 Purpose

The purpose of this internship was to connect classroom learning with practical data-engineering and machine-learning work. Retail data analysis requires more than isolated model training. It involves understanding a dataset, defining features, preserving the chronology of observations, evaluating models under realistic conditions and presenting results clearly.

The Retail Digital Twin project provided a setting in which these activities were carried out together. My role was to lead the machine-learning and data-pipeline work, understand how model outputs could support customer-journey analysis and contribute to the project’s analytical presentation.

The work also supported professional skills in team coordination, technical documentation, model evaluation and critical interpretation of results. This report describes the work carried out and the limitations identified during the project.

## 1.5 Scope

The scope of the internship and this report includes the following areas:

1. Exploratory analysis of the historical RetailRocket event dataset.
2. Engineering customer-level behaviour features and generating Digital Twin profiles.
3. Development and evaluation of future-purchase prediction models.
4. Identifying and correcting purchase-derived feature leakage through time-aware feature construction.
5. Development of a hybrid recommendation approach using customer behaviour and temporal holdout evaluation.
6. Preparation of analytical dashboard views for presenting the project findings.
7. Documentation of project work, limitations and individual contribution.
8. Weekly and final reporting of the work carried out within the internship period.

The project used RetailRocket as the historical empirical dataset. Offline and mobile channels, where represented, are synthetic rather than observations from a live retail environment. The system does not use a live external customer or transaction feed.

## 1.6 Limitations

The following limitations apply to the internship and report:

1. RetailRocket is a historical dataset collected in 2015 and cannot demonstrate present-day live customer behaviour.
2. The dataset contains anonymous customer and item identifiers, which limit product-level explanation and direct real-world interpretation.
3. Offline and mobile event streams are synthetic and do not represent observed store or app activity.
4. The project does not use a live external retail data feed.
5. Customer and item-level sparse interactions limit the ability to evaluate individual recommendations with high confidence.
6. The analytical views reflect processed historical data and model outputs rather than real-time operational performance.

