"""
Probabilistic Markov Journey Simulation Engine & Counterfactual Policy Simulator.

Models sequential customer navigation, basket intent, checkout, and conversion
using empirical transition probabilities calibrated on 2.75M RetailRocket events.

Key Properties:
- State Machine / Markov chain: P(next_event | current_event, segment, intervention)
- Probabilistic sampling (Monte Carlo path generation)
- State mutation driven by StatefulCustomerTwin: S_(t+1) = U(S_t, e_t)
- Provenance separation:
    - Base transitions: DERIVED (from 2.75M RetailRocket events)
    - Simulated paths: SIMULATED (Markov Monte Carlo)
    - Interventions: SIMULATED (counterfactual policy projections)
"""

from __future__ import annotations

import copy
import random
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from backend.core.stateful_digital_twin import StatefulCustomerTwin, DigitalTwinStore
from backend.data.duckdb_engine import DuckDBEngine


# =====================================================================
# Empirical RetailRocket Event-to-Event Transition Probabilities (DERIVED)
# Measured directly from 2,756,101 events across all 5 behavioral segments.
# 30-minute inactivity boundary defines session exit ('session_end').
# =====================================================================

EMPIRICAL_TRANSITION_MATRICES: Dict[str, Dict[str, Dict[str, float]]] = {
    "Power Buyer": {
        "view": {
            "view": 0.81376,
            "addtocart": 0.10061,
            "session_end": 0.07357,
            "transaction": 0.01205,
        },
        "addtocart": {
            "transaction": 0.45107,
            "view": 0.37765,
            "addtocart": 0.13516,
            "session_end": 0.03613,
        },
        "transaction": {
            "view": 0.61645,
            "transaction": 0.26741,
            "session_end": 0.10813,
            "addtocart": 0.00801,
        },
    },
    "Buyer": {
        "view": {
            "view": 0.59988,
            "session_end": 0.23463,
            "addtocart": 0.13180,
            "transaction": 0.03368,
        },
        "addtocart": {
            "transaction": 0.43761,
            "view": 0.34519,
            "addtocart": 0.13746,
            "session_end": 0.07973,
        },
        "transaction": {
            "session_end": 0.58202,
            "view": 0.21171,
            "transaction": 0.19436,
            "addtocart": 0.01190,
        },
    },
    "Engaged Browser": {
        "view": {
            "view": 0.56157,
            "session_end": 0.24992,
            "addtocart": 0.18851,
        },
        "addtocart": {
            "session_end": 0.42565,
            "view": 0.39408,
            "addtocart": 0.18027,
        },
        "transaction": {
            "session_end": 0.50000,
            "view": 0.50000,
        },
    },
    "Window Shopper": {
        "view": {
            "view": 0.65612,
            "session_end": 0.34388,
        },
        "addtocart": {
            "view": 0.50000,
            "session_end": 0.50000,
        },
        "transaction": {
            "session_end": 1.00000,
        },
    },
    "Passive Visitor": {
        "view": {
            "session_end": 0.80869,
            "view": 0.19131,
        },
        "addtocart": {
            "session_end": 0.70000,
            "view": 0.30000,
        },
        "transaction": {
            "session_end": 1.00000,
        },
    },
    "POPULATION": {
        "view": {
            "session_end": 0.65009,
            "view": 0.32955,
            "addtocart": 0.01866,
            "transaction": 0.00171,
        },
        "addtocart": {
            "view": 0.37867,
            "session_end": 0.28323,
            "transaction": 0.17504,
            "addtocart": 0.16306,
        },
        "transaction": {
            "session_end": 0.44503,
            "view": 0.32872,
            "transaction": 0.21548,
            "addtocart": 0.01078,
        },
    },
}

# =====================================================================
# Counterfactual Intervention Policy Definitions (SIMULATED)
# Parametric shifts applied to baseline transition probabilities.
# =====================================================================

INTERVENTION_POLICIES: Dict[str, Dict[str, Any]] = {
    "NONE": {
        "name": "Baseline Policy (No Intervention)",
        "description": "Standard browsing without promotional intervention.",
        "trigger": "NONE",
        "provenance": "DERIVED",
        "multipliers": {},
    },
    "FREE_SHIPPING_NUDGE": {
        "name": "Free Shipping Threshold Nudge",
        "description": "Prompts customer with free shipping threshold upon cart addition to reduce checkout friction.",
        "trigger": "INTENT",  # triggers when in addtocart / INTENT stage
        "provenance": "SIMULATED",
        "multipliers": {
            # Lowers cart abandonment by 35%, shifts mass into transaction (+25%) and additional addtocart (+10%)
            "addtocart": {
                "session_end": 0.65,
                "transaction": 1.25,
                "addtocart": 1.10,
            }
        },
    },
    "DISCOUNT_10PCT": {
        "name": "Exit-Intent 10% Discount Offer",
        "description": "Deploys a targeted 10% coupon when browsing fatigue or cart stall is detected.",
        "trigger": "INTENT",
        "provenance": "SIMULATED",
        "multipliers": {
            "addtocart": {
                "session_end": 0.55,
                "transaction": 1.35,
                "addtocart": 1.10,
            },
            "view": {
                "session_end": 0.75,
                "addtocart": 1.20,
            }
        },
    },
    "PERSONALIZED_RECOMMENDATION": {
        "name": "Category-Affinity Recommendations",
        "description": "Surfaces high-affinity collaborative and category recommendations during browsing.",
        "trigger": "EVALUATION",
        "provenance": "SIMULATED",
        "multipliers": {
            "view": {
                "addtocart": 1.40,
                "session_end": 0.85,
            }
        },
    },
}


class MarkovJourneyEngine:
    """
    Probabilistic Journey Simulation Engine driven by customer Digital Twin state.
    """

    @classmethod
    def get_matrix_for_segment(cls, segment: str) -> Dict[str, Dict[str, float]]:
        """Return empirical transition matrix for the given segment (or POPULATION fallback)."""
        return EMPIRICAL_TRANSITION_MATRICES.get(segment, EMPIRICAL_TRANSITION_MATRICES["POPULATION"])

    @classmethod
    def apply_intervention_to_matrix(
        cls,
        base_matrix: Dict[str, Dict[str, float]],
        intervention_name: str,
    ) -> Dict[str, Dict[str, float]]:
        """
        Derive the counterfactual transition matrix by applying policy multipliers and normalizing.
        """
        policy = INTERVENTION_POLICIES.get(intervention_name, INTERVENTION_POLICIES["NONE"])
        multipliers = policy.get("multipliers", {})
        if not multipliers:
            return copy.deepcopy(base_matrix)

        modified = copy.deepcopy(base_matrix)
        for from_event, mods in multipliers.items():
            if from_event in modified:
                for to_event, factor in mods.items():
                    if to_event in modified[from_event]:
                        modified[from_event][to_event] *= factor

                # Re-normalize row probabilities to sum to 1.0
                row_sum = sum(modified[from_event].values())
                if row_sum > 0:
                    for to_event in modified[from_event]:
                        modified[from_event][to_event] = round(modified[from_event][to_event] / row_sum, 5)

        return modified

    @classmethod
    def sample_next_event(
        cls,
        current_event: str,
        transition_row: Dict[str, float],
        rng: np.random.Generator,
    ) -> str:
        """Sample next event according to transition probability distribution."""
        events = list(transition_row.keys())
        probs = np.array(list(transition_row.values()), dtype=float)
        probs = probs / probs.sum()  # ensure exact sum to 1
        return str(rng.choice(events, p=probs))

    @classmethod
    def simulate_path(
        cls,
        visitor_id: int,
        max_steps: int = 15,
        intervention: str = "NONE",
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Run a single stochastic journey simulation starting from customer's Digital Twin state.
        Returns the step-by-step path, sequence of states, and final terminal outcome.
        """
        rng = np.random.default_rng(seed)

        # 1. Initialize starting state from baseline digital twin
        base_twin = StatefulCustomerTwin.from_baseline(visitor_id)
        if not base_twin:
            raise ValueError(f"Customer {visitor_id} not found in database.")

        segment = base_twin.identity.customer_segment
        base_matrix = cls.get_matrix_for_segment(segment)
        active_matrix = cls.apply_intervention_to_matrix(base_matrix, intervention)

        # 2. Starting state & context
        current_event = "view"  # Sessions begin with a browse/view action
        path_steps: List[Dict[str, Any]] = []
        terminal_status = "HORIZON_REACHED"

        # Channels available in omnichannel simulation
        channels = ["web", "mobile", "store"]
        channel_weights = [0.70, 0.20, 0.10] if segment in ["Power Buyer", "Buyer"] else [0.85, 0.12, 0.03]

        start_time_ms = int(time.time() * 1000)

        for step in range(1, max_steps + 1):
            row = active_matrix.get(current_event, active_matrix.get("view", {}))
            next_event = cls.sample_next_event(current_event, row, rng)

            # Sample channel and realistic synthetic item ID
            channel = str(rng.choice(channels, p=channel_weights))
            sample_item_id = int(rng.integers(1000, 450000))
            sample_price = round(float(rng.uniform(19.99, 149.99)), 2)

            if next_event == "session_end":
                terminal_status = "ABANDONED"
                path_steps.append({
                    "step": step,
                    "channel": channel,
                    "event": "session_end",
                    "action": "Exited session / Abandoned",
                    "stage": "CHURNED",
                    "itemId": None,
                    "price": None,
                    "propensity": round(base_twin.prediction.buy_probability, 4),
                    "nextBestAction": "REENGAGE_EMAIL_CART" if len(base_twin.session.cart_items) > 0 else "STANDARD_BROWSING",
                    "cartItems": list(base_twin.session.cart_items),
                    "cartValue": round(base_twin.session.cart_value, 2),
                    "provenance": "SIMULATED",
                })
                break

            # Apply state mutation via transition operator: S_(t+1) = U(S_t, e_t)
            event_payload = {
                "channel": channel,
                "event": next_event,
                "itemid": sample_item_id,
                "price": sample_price,
                "timestamp": start_time_ms + step * 30000,
                "provenance": "SIMULATED",
            }
            base_twin.apply_event(event_payload)

            action_labels = {
                "view": "Browsed product",
                "addtocart": "Added item to basket",
                "transaction": "Completed order / Checkout",
            }

            path_steps.append({
                "step": step,
                "channel": channel,
                "event": next_event,
                "action": action_labels.get(next_event, next_event),
                "stage": base_twin.journey.current_stage,
                "itemId": sample_item_id,
                "price": sample_price,
                "propensity": round(base_twin.prediction.buy_probability, 4),
                "nextBestAction": base_twin.prediction.next_best_action,
                "cartItems": list(base_twin.session.cart_items),
                "cartValue": round(base_twin.session.cart_value, 2),
                "provenance": "SIMULATED",
            })

            # Check absorbing conversion
            if next_event == "transaction":
                terminal_status = "CONVERTED"
                break

            current_event = next_event

        return {
            "visitorId": visitor_id,
            "segment": segment,
            "intervention": intervention,
            "stepsCount": len(path_steps),
            "terminalStatus": terminal_status,
            "converted": terminal_status == "CONVERTED",
            "abandoned": terminal_status == "ABANDONED",
            "finalStage": path_steps[-1]["stage"] if path_steps else "AWARENESS",
            "finalPropensity": path_steps[-1]["propensity"] if path_steps else 0.0,
            "steps": path_steps,
        }

    @classmethod
    def simulate_monte_carlo(
        cls,
        visitor_id: int,
        num_simulations: int = 100,
        max_steps: int = 15,
        intervention: str = "NONE",
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Run N independent stochastic simulations to produce an empirical outcome distribution.
        """
        t0 = time.perf_counter()

        # Retrieve starting profile for context
        eng = DuckDBEngine.get_instance()
        profile = eng.get_twin_profile(visitor_id)
        if not profile:
            raise ValueError(f"Customer {visitor_id} not found.")

        segment = profile["customer_segment"]
        base_matrix = cls.get_matrix_for_segment(segment)
        active_matrix = cls.apply_intervention_to_matrix(base_matrix, intervention)

        converted_count = 0
        abandoned_count = 0
        horizon_count = 0
        step_lengths: List[int] = []
        all_journeys: List[Dict[str, Any]] = []

        base_seed = seed or int(time.time() * 1000) % 100000

        for i in range(num_simulations):
            if i < 5:
                path_res = cls.simulate_path(
                    visitor_id=visitor_id,
                    max_steps=max_steps,
                    intervention=intervention,
                    seed=base_seed + i,
                )
                step_lengths.append(path_res["stepsCount"])
                converted = path_res["converted"]
                abandoned = path_res["abandoned"]
                all_journeys.append(path_res)
            else:
                # Fast Markov sampling for Monte Carlo statistics (identical transition matrix)
                rng = np.random.default_rng(base_seed + i)
                current_event = "view"
                steps_n = 0
                converted = False
                abandoned = False
                for step in range(1, max_steps + 1):
                    steps_n = step
                    row = active_matrix.get(current_event, active_matrix.get("view", {}))
                    next_event = cls.sample_next_event(current_event, row, rng)
                    if next_event == "session_end":
                        abandoned = True
                        break
                    if next_event == "transaction":
                        converted = True
                        break
                    current_event = next_event
                step_lengths.append(steps_n)

            if converted:
                converted_count += 1
            elif abandoned:
                abandoned_count += 1
            else:
                horizon_count += 1

        exec_time_ms = round((time.perf_counter() - t0) * 1000, 2)

        purchase_prob = round(converted_count / num_simulations, 4)
        abandon_prob = round(abandoned_count / num_simulations, 4)
        horizon_prob = round(horizon_count / num_simulations, 4)

        # 95% Wilson score confidence interval for binomial conversion probability
        z = 1.96
        p_hat = converted_count / max(num_simulations, 1)
        denom = 1.0 + (z ** 2) / max(num_simulations, 1)
        center = (p_hat + (z ** 2) / (2.0 * max(num_simulations, 1))) / denom
        half = (
            z * np.sqrt((p_hat * (1.0 - p_hat) + (z ** 2) / (4.0 * max(num_simulations, 1))) / max(num_simulations, 1))
        ) / denom
        ci_low = round(float(max(0.0, center - half)), 4)
        ci_high = round(float(min(1.0, center + half)), 4)

        policy_info = INTERVENTION_POLICIES.get(intervention, INTERVENTION_POLICIES["NONE"])

        return {
            "visitorId": f"C-{visitor_id}",
            "rawId": visitor_id,
            "customerSegment": segment,
            "clvTier": profile["clv_tier"],
            "baselineBuyProbability": round(float(profile["buy_probability"]), 4),
            "numSimulations": num_simulations,
            "maxSteps": max_steps,
            "executionTimeMs": exec_time_ms,
            "outcomeDistribution": {
                "converted": converted_count,
                "abandoned": abandoned_count,
                "horizonReached": horizon_count,
            },
            "metrics": {
                "purchaseProbability": purchase_prob,
                "ciLow": ci_low,
                "ciHigh": ci_high,
                "confidenceLevel": 0.95,
                "abandonmentProbability": abandon_prob,
                "horizonProbability": horizon_prob,
                "avgJourneySteps": round(float(np.mean(step_lengths)), 2),
                "medianJourneySteps": float(np.median(step_lengths)),
                "minJourneySteps": int(np.min(step_lengths)),
                "maxJourneySteps": int(np.max(step_lengths)),
            },
            "intervention": {
                "policy": intervention,
                "name": policy_info["name"],
                "description": policy_info["description"],
                "provenance": policy_info["provenance"],
            },
            "transitionMatrix": active_matrix,
            "sampleJourneys": all_journeys,
            "provenance": {
                "baselineTransitionMatrix": "DERIVED (Empirical RetailRocket 2.75M event sequences)",
                "simulationMethodology": "SIMULATED (Stochastic Markov Monte Carlo)",
                "interventionEffect": "SIMULATED (Parametric Counterfactual Policy Scenario)",
            },
        }

    @classmethod
    def compare_interventions(
        cls,
        visitor_id: int,
        interventions: Optional[List[str]] = None,
        num_simulations: int = 100,
        max_steps: int = 15,
        seed: Optional[int] = 42,
    ) -> Dict[str, Any]:
        """
        Run comparative counterfactual policy simulation: Baseline vs Policy Interventions.
        """
        if interventions is None:
            interventions = ["NONE", "FREE_SHIPPING_NUDGE", "DISCOUNT_10PCT", "PERSONALIZED_RECOMMENDATION"]

        results: List[Dict[str, Any]] = []
        baseline_purchase_prob = 0.0

        for pol in interventions:
            sim = cls.simulate_monte_carlo(
                visitor_id=visitor_id,
                num_simulations=num_simulations,
                max_steps=max_steps,
                intervention=pol,
                seed=seed,
            )
            prob = sim["metrics"]["purchaseProbability"]
            if pol == "NONE":
                baseline_purchase_prob = prob

            lift = round((prob - baseline_purchase_prob) * 100, 2) if pol != "NONE" else 0.0
            se_diff = float(
                np.sqrt(
                    (prob * (1.0 - prob) / max(num_simulations, 1))
                    + (baseline_purchase_prob * (1.0 - baseline_purchase_prob) / max(num_simulations, 1))
                )
            )
            lift_ci_half = round(1.96 * se_diff * 100, 2) if pol != "NONE" else 0.0

            results.append({
                "policy": pol,
                "name": sim["intervention"]["name"],
                "purchaseProbability": prob,
                "ciLow": sim["metrics"]["ciLow"],
                "ciHigh": sim["metrics"]["ciHigh"],
                "abandonmentProbability": sim["metrics"]["abandonmentProbability"],
                "avgSteps": sim["metrics"]["avgJourneySteps"],
                "simulatedLift": lift,
                "liftCiLow": round(lift - lift_ci_half, 2) if pol != "NONE" else 0.0,
                "liftCiHigh": round(lift + lift_ci_half, 2) if pol != "NONE" else 0.0,
                "provenance": "SIMULATED",
            })

        return {
            "visitorId": f"C-{visitor_id}",
            "rawId": visitor_id,
            "numSimulations": num_simulations,
            "comparison": results,
            "scientificNote": (
                "Counterfactual projections are simulated mathematical comparisons, "
                "not causal real-world empirical measurements."
            ),
            "provenance": "SIMULATED",
        }
