# PROJECT WORK - I SEMINAR REPORT

## Title Page

**PROJECT WORK - I SEMINAR REPORT**

**F2 - RETAIL DIGITAL TWIN FOR HYPER-PERSONALIZED CUSTOMER JOURNEY SIMULATION**

Submitted as part of VII Semester curriculum requirement

by

1. Furqan Ahmed (1604-23-733-141)
2. Darzi Khaja Saleem Ahmed (1604-23-733-146)
3. Syed Umar (1604-23-733-155)

**COMPUTER SCIENCE AND ENGINEERING DEPARTMENT**

**MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY**

**2026-27**

## Certificate

**MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY**

**Department of Computer Science and Engineering**

**CERTIFICATE**

This is to certify that the Project Work-I seminar report entitled “F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation” has been submitted by:

1. Furqan Ahmed (1604-23-733-141)
2. Darzi Khaja Saleem Ahmed (1604-23-733-146)
3. Syed Umar (1604-23-733-155)

under the supervision of **Mr. Mohiuddin Sir**, and is a bona fide work carried out by them as part of the partial fulfillment of the requirements of Project Work-I of the B.E. (CSE) curriculum.

| Guide | Project Coordinator | HEAD1 | HEAD2 |
|---|---|---|---|
| Mr. Mohiuddin Sir | Mrs. Tasneem Bano Rehman | Dr. Shabeer Ahmed | Dr. Maniza Hijab |

## Abstract

Retail platforms generate vast volumes of customer interaction logs, yet raw clickstream events do not natively provide a stateful customer representation or a structured environment for simulating omnichannel journeys. This Project Work-I seminar report presents the initial literature research, architectural design, technology selection, innovative modeling concepts, and implementation plan for **F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation**. No software implementation, model training, or empirical evaluation has been executed yet; this report documents solely what has been researched, planned, and decided for the upcoming Project Work-II implementation phase.

Through comparative dataset analysis, we selected the RetailRocket e-commerce dataset [1] as our single coherent empirical universe rather than merging disjoint public datasets with incompatible visitor and item namespaces. To overcome the absence of mobile-app and physical-store telemetry in web clickstreams without misrepresenting synthetic events, we designed a strict four-tier data provenance taxonomy (Observed, Derived, Synthetic, and Simulated) coupled with a unified omnichannel event schema.

Our planned architecture replaces static customer rows with a mutable stateful Digital Twin S(t) = <I, M, C, J, P> updated incrementally via S(t+1) = U(S(t), e(t)). The design integrates leakage-free point-in-time purchase prediction, a multi-signal hybrid recommender enriched with category-hierarchy semantics, and a Markov and Monte Carlo journey simulation engine for counterfactual policy exploration. For scalability and responsiveness, we selected DuckDB for analytical queries, SQLite for operational twin state, Flask with Server-Sent Events for chronological event replay and simulation streaming, and React with TypeScript for the dashboard, all governed by a four-phase implementation and verification roadmap.

**Abstract word count: 253**
