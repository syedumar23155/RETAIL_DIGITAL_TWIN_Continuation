"""
Diagnostic: is the XGBoost V2 probability calibrated?

Reproduces the exact 70/15/15 split used by save_xgb_model.py (deterministic
given random_state=42), loads the ALREADY TRAINED xgb_v2_model.pkl, and
measures how far its predict_proba output is from the observed buy rate.

Compares three monotone corrections that all preserve the model's ranking and
the leakage-free 8-feature design:
  raw      - predict_proba as-is (what the CSV currently stores)
  prior    - analytic inverse of scale_pos_weight (zero fitted parameters)
  platt    - 1-D logistic fit on the VALIDATION labels only
  isotonic - isotonic fit on the VALIDATION labels only
"""
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from backend.utils.data_loader import load_twins
from backend.models.engagement_predictor import EngagementPredictorV2

twins = load_twins()
pred = EngagementPredictorV2()
feat = pred.build_clean_features(twins)
names = pred.feature_names
X, y = feat[names].copy(), feat["is_buyer"].astype(int)

X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=.30, random_state=42, stratify=y)
X_val, X_te, y_val, y_te = train_test_split(X_tmp, y_tmp, test_size=.50, random_state=42, stratify=y_tmp)
print(f"train {len(X_tr):,} | val {len(X_val):,} | test {len(X_te):,}")
print(f"base rate  train {y_tr.mean()*100:.4f}%  val {y_val.mean()*100:.4f}%  test {y_te.mean()*100:.4f}%")

bundle = pickle.load(open("datasets/processed/xgb_v2_model.pkl", "rb"))
model, w = bundle["model"], float(bundle["model"].get_params()["scale_pos_weight"])
print(f"scale_pos_weight baked into the trained model: {w:.4f}")

p_val = model.predict_proba(X_val[names])[:, 1]
p_te = model.predict_proba(X_te[names])[:, 1]

def prior(p):
    """Undo the positive-class reweighting: p/(p + w(1-p))."""
    return p / (p + w * (1.0 - p))

platt = LogisticRegression(C=1e10, solver="lbfgs")
platt.fit(np.log(np.clip(p_val, 1e-9, 1 - 1e-9) / (1 - np.clip(p_val, 1e-9, 1 - 1e-9))).reshape(-1, 1), y_val)
def platt_f(p):
    lg = np.log(np.clip(p, 1e-9, 1 - 1e-9) / (1 - np.clip(p, 1e-9, 1 - 1e-9)))
    return platt.predict_proba(lg.reshape(-1, 1))[:, 1]

iso = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0).fit(p_val, y_val)

def ece(p, yy, bins=20):
    """Expected calibration error, equal-count bins."""
    order = np.argsort(p); p, yy = p[order], np.asarray(yy)[order]
    parts = np.array_split(np.arange(len(p)), bins)
    return float(sum(len(ix) * abs(p[ix].mean() - yy[ix].mean()) for ix in parts if len(ix)) / len(p))

print("\n" + "=" * 96)
print(f"{'variant':<10}{'AUC':>9}{'Brier':>12}{'LogLoss':>11}{'ECE':>10}{'mean p':>10}"
      f"{'obs rate':>10}{'distinct':>10}{'p50':>9}{'p99':>9}{'max':>9}")
print("=" * 96)
for tag, fn in [("raw", lambda p: p), ("prior", prior), ("platt", platt_f), ("isotonic", iso.predict)]:
    q = np.asarray(fn(p_te), dtype=float)
    print(f"{tag:<10}{roc_auc_score(y_te, q):>9.4f}{brier_score_loss(y_te, q):>12.6f}"
          f"{log_loss(y_te, q, labels=[0,1]):>11.5f}{ece(q, y_te.to_numpy()):>10.5f}"
          f"{q.mean():>10.5f}{y_te.mean():>10.5f}{pd.Series(q).nunique():>10}"
          f"{np.percentile(q,50):>9.5f}{np.percentile(q,99):>9.5f}{q.max():>9.5f}")
print("=" * 96)

print("\nReliability on the held-out TEST set (10 equal-count buckets)")
print(f"{'bucket':<8}{'n':>9}{'raw mean':>11}{'prior mean':>12}{'platt mean':>12}"
      f"{'iso mean':>11}{'OBSERVED':>11}")
order = np.argsort(p_te)
yt = y_te.to_numpy()[order]
variants = {t: np.asarray(f(p_te), float)[order] for t, f in
            [("raw", lambda p: p), ("prior", prior), ("platt", platt_f), ("isotonic", iso.predict)]}
for k, ix in enumerate(np.array_split(np.arange(len(p_te)), 10), 1):
    print(f"{k:<8}{len(ix):>9,}" + "".join(f"{variants[t][ix].mean():>11.5f}" if t != 'prior'
          else f"{variants[t][ix].mean():>12.5f}" for t in ["raw", "prior", "platt", "isotonic"])
          + f"{yt[ix].mean():>11.5f}")
