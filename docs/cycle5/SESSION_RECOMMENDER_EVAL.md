# Session-Based Recommender Evaluation (Separate Protocol)

> **Protocol Separation Warning:** SEPARATE PROTOCOL: Evaluates next-session any-event (view/addtocart/transaction) interactions across multi-session September visitors; MUST NOT be compared directly with the September transaction-only temporal holdout.

## Scope

- Protocol: Session-based next-session holdout (30-minute inactivity gap, events >= 2015-09-01)
- Session inactivity boundary: `1800 s` (`30 minutes`, `1,800,000 ms`)
- September 2015 events analyzed: `303,710`
- Multi-session visitors evaluated: `16,281`
- Next-session pairs evaluated: `28,023`
- Total distinct catalog items: `235,061`

## Accuracy, Coverage & Popularity Metrics (@10)

| Metric | Hybrid Recommender | Popularity Baseline | Paired Difference / Ratio |
|---|---:|---:|---|
| HitRate@10 | `0.009920` | `0.008457` | `+0.001457` (95% CI `[+0.000481, +0.002374]`, `p=0.0000`) |
| MRR@10 | `0.004279` | `0.005662` | `-0.001385` (95% CI `[-0.002101, -0.000679]`, `p=0.0000`) |
| Catalog Coverage | `0.004241` (`997` items) | `0.000043` (`10` items) | `99.7x` catalog breadth |
| Mean Item Popularity (ARP) | `1608.7` | `2007.1` | `19.9%` lower popularity concentration |
| Median Item Popularity | `1501.0` | `1757.0` | — |
| Non-Top-100 Share | `0.0364` | `0.0000` | Tail diversification above baseline |

## Paired Significance (Exact McNemar on Session Pairs)

- Hybrid-only session hits: `120`
- Popularity-only session hits: `79`
- Total discordant pairs: `199`
- Exact two-sided McNemar `p`: `4.4550e-03`
