"""
Retail Digital Twin — probability calibration for the Module 3 V2 model.

Why this module exists
----------------------
`EngagementPredictorV2` trains XGBoost with

    scale_pos_weight = n_negative / n_positive        (119.1153 on this dataset)

to cope with the 0.83% buyer base rate. That reweighting is the right call for
the *classifier* — it is what gets the model to 0.974 ROC-AUC with usable
recall — but it changes what `predict_proba` means. The trained model no longer
estimates P(buyer) on the real customer population; it estimates it on a
synthetic population where buyers are over-represented 119x.

Measured on the held-out test split (211,137 customers, 1,758 real buyers,
`research/diag/calib_experiment.py`):

    variant     ROC-AUC    Brier      LogLoss    ECE        mean p     observed
    raw          0.9740    0.030570   0.15314    0.09056    0.09888    0.00833
    corrected    0.9740    0.005893   0.02061    0.00037    0.00821    0.00833

The raw score overstates purchase probability by ~11.9x on average, so a
customer with a single page view — 999,269 of the 1,407,580 twins — was being
reported at 3.67% when the observed purchase rate for that behaviour is 0.03%.
That is the defect this module corrects.

The correction
--------------
Over-weighting the positive class by w during training multiplies the odds of
the positive class by w. Dividing the odds back out is therefore the exact
analytic inverse:

    odds_true = odds_weighted / w
    p_true    = p / (p + w * (1 - p))

Properties that matter here:

* **Zero fitted parameters.** w is read straight off the trained model, so
  nothing is estimated from data at inference time and no outcome information
  (`total_purchases`, `is_buyer`, purchase percentiles) is involved. The
  leakage-free 8-feature design is untouched.
* **Strictly increasing on [0, 1] for w > 0.** ROC-AUC, every ranking and —
  given the matching threshold transform — every classification decision are
  preserved exactly. `predicted_buyer` does not move.
* **Not noise, not a UI transform, not a hardcoded range.** It is a closed form
  fully determined by the model's own training configuration.
"""
from __future__ import annotations

import numpy as np

#: Stored in the model bundle so consumers can tell which correction was applied.
CALIBRATION_ID = "prior_shift_inverse_scale_pos_weight"


def implied_positive_weight(model, y_train=None) -> float:
    """
    Recover the factor by which the positive class was over-weighted in
    training, so it can be divided back out.

    XGBoost exposes it directly as `scale_pos_weight`. scikit-learn models
    spell the same idea as `class_weight='balanced'`, which needs the training
    labels to reconstruct. An unweighted model returns 1.0, which makes
    :func:`calibrate` a no-op.
    """
    params = model.get_params() if hasattr(model, "get_params") else {}

    weight = params.get("scale_pos_weight")
    if weight:
        return float(weight)

    if params.get("class_weight") == "balanced":
        if y_train is None:
            raise ValueError(
                "class_weight='balanced' needs y_train to recover the "
                "positive-class weight"
            )
        labels = np.asarray(y_train)
        positives = float((labels == 1).sum())
        return float((labels == 0).sum()) / max(positives, 1.0)

    return 1.0


def calibrate(probability, scale_pos_weight):
    """
    Map a reweighted `predict_proba` output back onto the real base rate.

    Accepts a scalar or any array-like and returns the same shape. Also used to
    move the decision threshold into the calibrated space — a threshold is just
    a probability, and applying the same monotone map to both sides of
    ``p >= t`` leaves the comparison unchanged.
    """
    weight = float(scale_pos_weight)

    if not np.isfinite(weight) or weight <= 0:
        raise ValueError(
            f"scale_pos_weight must be finite and positive, got {weight!r}"
        )

    values = np.asarray(probability, dtype="float64")
    calibrated = values / (values + weight * (1.0 - values))

    return calibrated.item() if calibrated.ndim == 0 else calibrated
