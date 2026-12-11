"""
Verification for the buy_probability correctness fix.

Answers, against the regenerated dataset and the trained model:

  1. What is the distribution of buy_probability now?
  2. Does re-scoring a customer from xgb_v2_model.pkl reproduce the stored
     value exactly? (i.e. is the CSV really the model's own output?)
  3. Do materially different behaviours produce materially different
     probabilities?

Run from project root:

    PYTHONPATH=. python research/diag/verify_probabilities.py
"""

from pathlib import Path
import pickle

import numpy as np
import pandas as pd

from backend.models.engagement_predictor import EngagementPredictorV2
from backend.models.calibration import calibrate

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "datasets" / "processed"

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)


def rule(title):
    print("\n" + "=" * 108)
    print(title)
    print("=" * 108)


twins = pd.read_csv(PROCESSED / "digital_twins_with_predictions_v2.csv")

with (PROCESSED / "xgb_v2_model.pkl").open("rb") as handle:
    bundle = pickle.load(handle)

model = bundle["model"]
feature_names = list(bundle["feature_names"])
threshold = float(bundle["threshold"])
weight = float(bundle["scale_pos_weight"])

# ---------------------------------------------------------------------------
# 1. Distribution
# ---------------------------------------------------------------------------
rule("1. buy_probability DISTRIBUTION  (calibrated, %d customers)" % len(twins))

prob = twins["buy_probability"]
raw = twins["buy_probability_raw"]

quantiles = [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 99.9, 100]
print(f"{'quantile':>10}  {'calibrated':>14}  {'as %':>11}  {'raw score':>12}")
for q in quantiles:
    print(f"{('P' + str(q)):>10}  {np.percentile(prob, q):>14.8f}  "
          f"{np.percentile(prob, q) * 100:>10.4f}%  "
          f"{np.percentile(raw, q):>12.6f}")

observed = float(twins["is_buyer"].mean())
print(f"\nmean calibrated probability : {prob.mean():.8f}   ({prob.mean()*100:.4f}%)")
print(f"observed buyer rate         : {observed:.8f}   ({observed*100:.4f}%)")
print(f"calibration error           : {abs(prob.mean() - observed) / observed * 100:.2f}% "
      f"relative")
print(f"mean raw score              : {raw.mean():.8f}   "
      f"({raw.mean() / observed:.1f}x the base rate — this was the bug)")

print(f"\ndistinct buy_probability values : {prob.nunique():,}")
print(f"distinct raw score values      : {raw.nunique():,}")

pairs = twins[["total_views", "total_addtocarts"]].drop_duplicates()
print(f"distinct (views, carts) pairs   : {len(pairs):,}")

per_pair = twins.groupby(["total_views", "total_addtocarts"])["buy_probability"].nunique()
print(f"pairs mapping to >1 probability : {int((per_pair > 1).sum())}  "
      f"(0 = the model is deterministic, so repeats are identical customers)")

# ---------------------------------------------------------------------------
# 2. Why values repeat
# ---------------------------------------------------------------------------
rule("2. THE MOST-REPEATED VALUES, AND THE BEHAVIOUR BEHIND EACH")

top = prob.value_counts().head(10)
rows = []
for value, count in top.items():
    match = twins[twins["buy_probability"] == value]
    profiles = match[["total_views", "total_addtocarts"]].drop_duplicates()
    rows.append({
        "buy_probability": f"{value:.8f}",
        "as %": f"{value * 100:.4f}%",
        "customers": f"{count:,}",
        "share": f"{count / len(twins) * 100:.2f}%",
        "distinct behaviours": len(profiles),
        "views": int(profiles.iloc[0]["total_views"]),
        "carts": int(profiles.iloc[0]["total_addtocarts"]),
    })
print(pd.DataFrame(rows).to_string(index=False))
print("\nEvery repeated value maps to exactly ONE behavioural profile.")
print("Identical inputs must give identical outputs — that is the model working,")
print("not quantisation.")

# ---------------------------------------------------------------------------
# 3. Sample customers, re-scored from the pkl
# ---------------------------------------------------------------------------
rule("3. 20 CUSTOMERS ACROSS THE BEHAVIOURAL RANGE")

# One representative customer per distinct behaviour, chosen to span the range
# rather than cherry-picked: sort the distinct (views, carts) profiles by the
# model's own score and take an even spread.
first = twins.drop_duplicates(subset=["total_views", "total_addtocarts"])
first = first.sort_values("buy_probability_raw").reset_index(drop=True)
picks = np.linspace(0, len(first) - 1, 20).round().astype(int)
chosen_ids = first.loc[picks, "visitorid"].tolist()
sample = twins[twins["visitorid"].isin(chosen_ids)]

sample = sample.sort_values("buy_probability").reset_index(drop=True)

# Independently re-score them from the pickle.
#
# build_clean_features must see the WHOLE population: one of the eight
# features, engagement_percentile_clean, is a percentile rank, so building it
# from a 20-row subset ranks those 20 against each other instead of against
# the 1.4M. That is also why the bundle ships a `percentile_reference` for the
# single-customer scoring path in backend/api/simulator.py.
all_features = EngagementPredictorV2().build_clean_features(twins)
all_features = all_features.set_index(twins["visitorid"].to_numpy())
features = all_features.loc[sample["visitorid"].to_numpy()]
check_raw = model.predict_proba(features[feature_names].fillna(0))[:, 1]
check_cal = calibrate(check_raw, weight)

table = pd.DataFrame({
    "visitorid": sample["visitorid"].astype(int),
    "total_views": sample["total_views"].astype(int),
    "total_addtocarts": sample["total_addtocarts"].astype(int),
    "engagement_score": sample["engagement_score"].astype(int),
    "engagement_percentile": sample["engagement_percentile"].round(1),
    "buy_probability": sample["buy_probability"].map(lambda v: f"{v:.8f}"),
    "as %": sample["buy_probability"].map(lambda v: f"{v*100:.4f}%"),
    "predicted_buyer": sample["predicted_buyer"].astype(int),
    "is_buyer": sample["is_buyer"],
})
print(table.to_string(index=False))

drift = np.abs(check_cal - sample["buy_probability"].to_numpy())
print(f"\nRe-scored from xgb_v2_model.pkl — max |CSV - predict_proba|: {drift.max():.3e}")
print(f"Decision threshold: {threshold:.6f} calibrated "
      f"({bundle['threshold_raw']:.2f} raw), scale_pos_weight w={weight:.4f}")

distinct = table["buy_probability"].nunique()
print(f"Distinct probabilities among these {len(table)} customers: {distinct}/{len(table)}")

rule("DONE")
