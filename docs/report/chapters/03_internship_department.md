# 3. INTERNSHIP DEPARTMENT AND WORK ENVIRONMENT

## 3.1 Department

The internship was undertaken in the Centre for Artificial Intelligence and Machine Learning (CoE, AIML), Osmania University. The assigned work was associated with artificial-intelligence and machine-learning development for a retail-customer analytics project.

The assigned work covered dataset preparation, exploratory analysis, Digital Twin feature engineering, prediction, recommendation and preparation of analytical outputs.

## 3.2 Roles and Responsibilities

The project was carried out by a three-member team. I led the machine-learning and data-pipeline work; work completed jointly is described as team work.

My responsibilities included:

1. Preparing and analysing the historical RetailRocket event dataset.
2. Developing customer-level behavioural features.
3. Generating customer Digital Twin profiles.
4. Investigating future-purchase prediction approaches and feature leakage.
5. Developing and evaluating the recommendation workflow.
6. Maintaining project notebooks and organizing data and model outputs.
7. Organising ML and data-pipeline results for the project dashboard and report.

## 3.3 Tools, Software and Technologies Used

### 3.3.1 Programming and Data Analysis

The primary programming language used in the project was Python. Core data-processing and numerical tools included Pandas, NumPy and Jupyter notebooks. Matplotlib and Seaborn were used for exploratory and analytical visualization.

The original project requirements also list Plotly and Streamlit. These belong to legacy or abandoned work and are not presented as core components of the final internship account.

### 3.3.2 Machine Learning

The machine-learning work used scikit-learn and XGBoost. The future-purchase prediction workflow compared Logistic Regression, Random Forest, XGBoost and Gradient Boosting models. Initial results were reviewed for feature leakage and temporal validity.

The recommendation work used historical interaction data and blended collaborative, segment-aware and popularity-based signals. The temporal evaluation of the recommender was based on a train and test separation involving May to August 2015 training events and September 2015 test transactions.

### 3.3.3 Backend and Dashboard

The project received an initial Flask API and React dashboard integration as a team activity. My principal contribution remained the analytical work and data pipeline; the report does not attribute the full integrated application to me individually.

### 3.3.4 Data Storage and Project Outputs

RetailRocket event and category data were used to produce customer-level and model outputs for analysis. Later project development also introduced DuckDB for analytical storage and SQLite for persistent state; these are not treated as principal internship deliverables in this chapter.

## 3.4 Work Environment

The project followed a practical, notebook-driven development process. Notebooks supported exploratory analysis and model experiments, while Python modules organized reusable data and machine-learning logic. The work moved from dataset preparation to Digital Twin generation, prediction, recommendation and analytical presentation.

## 3.5 Data Integrity and Evaluation

The team work required attention to source-data interpretation, temporal ordering, feature leakage and responsible reporting of model metrics. Features derived from the complete customer lifetime could not be used as if they represented information available before a future prediction period.

The project therefore separated prior observations from later purchase outcomes in its temporal prediction and recommendation evaluations.

## 3.6 Tools and Technology Table

| Category | Tool or technology | Use in the project |
|---|---|---|
| Programming language | Python | Data processing, machine learning and backend implementation |
| Data analysis | Pandas, NumPy | Dataset loading, feature engineering and aggregation |
| Notebooks | Jupyter | Exploratory analysis and module development |
| Visualization | Matplotlib, Seaborn | Data distribution and model visualization |
| ML libraries | scikit-learn, XGBoost | Future-purchase prediction and model comparison |
| Prediction | Logistic Regression, Random Forest, Gradient Boosting | Baseline and comparative model evaluation |
| Recommendation | Collaborative, segment-aware and popularity signals | Hybrid recommendation generation |
| Integrated dashboard | React, TypeScript, Vite | Used in a later integrated version of the project |
| Legacy UI | Streamlit, Plotly | Abandoned or legacy prototype work |
