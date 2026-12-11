# Chapter 5: Dataset Description and Preparation

## 5.1 Dataset Overview

### 5.1.1 Introduction & purpose of the Dataset

Building a realistic Customer Digital Twin requires longitudinal, timestamped e-commerce interaction data linking persistent visitor identifiers to product interactions across the purchase funnel. During our planning phase, we defined three concrete roles for the empirical dataset in Project Work-II: (1) constructing historical customer profiles and estimating empirical Markov funnel-transition probabilities, (2) training and evaluating leakage-free future-purchase classifiers and hybrid recommenders, and (3) deriving behavioral distributions to calibrate our parametric synthetic omnichannel generator.

### 5.1.2 Dataset Source

We evaluated three widely used public e-commerce clickstream datasets—**RetailRocket**, **YooChoose**, and **Alibaba User Behavior**—and made a deliberate architectural decision to use **RetailRocket** [1] as our sole empirical universe while explicitly **rejecting dataset merging**. Merging disjoint datasets would introduce incompatible customer and item identifiers, misaligned schemas, divergent session dynamics, and domain shifts that invalidate probability calibration and journey modeling.

According to the RetailRocket Kaggle version 2 release documentation [1], uploaded by Roman Zykov under the CC BY-NC-SA 4.0 license, the dataset was collected from a real-world e-commerce website (anonymized in the release) and provides timestamped web events, item properties, and a product category hierarchy. Because the Kaggle listing does not cite an independent academic publication, our report cites the accessed Kaggle release directly [1].

## 5.2 Dataset Characteristics

### 5.2.1 Dataset Size and Structure

Per the published RetailRocket dataset documentation [1], the collection spans approximately 4.5 months of historical web clickstream activity from 2015 and comprises roughly 2.75 million timestamped events involving approximately 1.4 million unique anonymous visitors and 235,000 unique items. Each record in `events.csv` captures a visitor identifier, item identifier, millisecond timestamp, event type (`view`, `addtocart`, or `transaction`), and an optional transaction identifier for purchases. Companion files provide the parent–child category tree (`category_tree.csv`) and timestamped anonymized item attributes (`item_properties`).

No dataset ingestion, row counting, or exploratory profiling scripts have been executed by our team yet; Table 5.1 summarizes the publicly documented dataset components and their planned roles for Project Work-II.

**Table 5.1: Documented structure of the selected RetailRocket dataset**

| Dataset Component | Published Specification [1] | Planned Project Role |
|---|---|---|
| Event log (`events.csv`) | ~2.75 million timestamped web events across ~1.4M visitors and ~235K items | Empirical foundation for twin states, point-in-time prediction, recommendation, and Markov calibration |
| Observed event categories | `view`, `addtocart`, `transaction` | Core implicit-feedback funnel signals strictly tagged `OBSERVED` |
| Category taxonomy (`category_tree.csv`) | Parent–child category hierarchy graph | Planned semantic enrichment for hybrid ranking and decayed category affinity |
| Item properties (`item_properties`) | Timestamped anonymized item attribute snapshots | Optional auxiliary semantic signals (loaded selectively to limit memory overhead) |
| Temporal coverage | Approximately 4.5 months (2015) | Enables chronological training, validation, and out-of-time holdout partitioning |

Because RetailRocket captures exclusively web interactions and contains no genuine RFID, beacon, mobile-app, or physical point-of-sale (POS) telemetry, our data strategy isolates RetailRocket records strictly as `OBSERVED` data while modeling mobile and physical-store touchpoints through a separate `SYNTHETIC` event generator.

### 5.2.2 Attributes and Features

During Project Work-II data preparation, raw RetailRocket records and calibrated synthetic omnichannel events will be mapped into a common schema. Table 5.2 defines the raw attributes, planned derived feature groups, and mandatory provenance rules designed for the system.

**Table 5.2: Planned dataset attributes, derived feature groups, and provenance rules**

| Attribute or Feature Group | Planned Representation & Engineering | Provenance & Anti-Leakage Rule |
|---|---|---|
| Visitor & Item Identifiers | Anonymous integer IDs mapped to unified customer twin keys and catalog entries | `OBSERVED` directly from RetailRocket [1] |
| Timestamp & Session ID | Millisecond Unix timestamps segmented into sessions via a 30-minute inactivity rule | Raw timestamps `OBSERVED`; derived session IDs `DERIVED` |
| Channel & Unified Event Type | Channels (`WEB`, `MOBILE_APP`, `PHYSICAL_STORE`); actions (`VIEW`, `CART_ADD`, `SHELF_SCAN`, `POS_CHECKOUT`, etc.) | Web interactions `OBSERVED`; mobile and store interactions strictly `SYNTHETIC` |
| Behavioral Memory Features | Pre-cutoff rolling view/cart counts, recency, frequency, velocity, view-to-cart ratios, and decayed category affinity | `DERIVED` strictly from events before prediction cutoff `T` |
| Point-in-Time Target Labels | Binary purchase outcome within a defined future horizon strictly after cutoff `T` | Isolates future outcomes from inputs to eliminate target leakage [7], [8] |
| Mandatory Provenance Tag | Explicit enum (`OBSERVED`, `DERIVED`, `SYNTHETIC`, `SIMULATED`) attached to every record | Enforced across DuckDB, SQLite, REST/SSE payloads, and UI badges |

Exact verified row counts, buyer conversion rates, missing-value profiles, and temporal split sizes will be measured and documented during Phase 1 of implementation.
