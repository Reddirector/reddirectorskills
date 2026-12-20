# Agent Pipeline & Coordination (`AGENTS.md`)

This document defines the multi-agent architecture, handoff schema, parallelization rules, single-agent fallback, Judge verification gate, and global evidence rules for `verified-product-finder`.

## Pipeline Overview

```
User Query / Pasted Product URL
   │
   ▼
[1. Coordinator / Intake]
   │
   ▼
[2. Discovery Agent]  ──(max 3 candidates per run, incl. ≥1 cheaper alternative)──┐
                                                                      │
   ┌──────────────────────────────────────────────────────────────────┘
   ▼ (Per candidate, run 3 verifiers in parallel)
   ├──► [3a. Review Analyst Agent]   (latest buyers, bought count, top-voted reviews, stats)
   ├──► [3b. Seller Verifier Agent]  (seller age, rating, auth, fulfilment, policy)
   └──► [3c. Price Checker Agent]    (cross-marketplace prices + price history points)
   │
   ▼ (Merged candidate JSON records)
[4. Scoring Agent] ──(trust_score.py + DECISIONS.md + graph_builder.py)──┐
                                                                         │
   ┌─────────────────────────────────────────────────────────────────────┘
   ▼
[5. Judge Verifier Agent] ──(PASS / FAIL audit against benchmarks & evidence)
   │ (only on PASS)
   ▼
[6. Report Agent] ──► Final User Report
```

## Roles & Handoffs

| Role | Spec File | Input | Output Added to Record | Runs In Parallel? |
| :--- | :--- | :--- | :--- | :--- |
| **Discovery** | [`agents/discovery-agent.md`](agents/discovery-agent.md) | User intake constraints or pasted URL, [`references/marketplaces.md`](references/marketplaces.md) | Initial candidate records + `cheaper_alternatives` candidates | Sequential (first) |
| **Review Analyst** | [`agents/review-analyst-agent.md`](agents/review-analyst-agent.md) | Candidate `url`, [`references/red-flags.md`](references/red-flags.md), [`scripts/review_stats.py`](scripts/review_stats.py) | `review_findings` (incl. `purchase_signals`, `latest_buyers`, `top_voted_reviews`), `unverified_items` | **Yes** (with Seller & Price per candidate) |
| **Seller Verifier** | [`agents/seller-verifier-agent.md`](agents/seller-verifier-agent.md) | Candidate `url`, `seller`, `marketplace` | `seller_findings`, `unverified_items` | **Yes** (with Review & Price per candidate) |
| **Price Checker** | [`agents/price-checker-agent.md`](agents/price-checker-agent.md) | Candidate `name`, `price`, `currency`, [`scripts/price_sanity.py`](scripts/price_sanity.py) | `price_findings` (incl. `price_history_points`), `unverified_items` | **Yes** (with Review & Seller per candidate) |
| **Scoring** | [`agents/scoring-agent.md`](agents/scoring-agent.md) | Completed records, [`references/scoring.md`](references/scoring.md), [`DECISIONS.md`](DECISIONS.md), [`scripts/trust_score.py`](scripts/trust_score.py), [`scripts/graph_builder.py`](scripts/graph_builder.py) | `trust_score`, `fit_score`, `final_rank_score`, `flags`, `verdict`, `reject_reasons`, `graphs` | Sequential (after all 3 verifiers) |
| **Judge Verifier** | [`agents/judge-verifier-agent.md`](agents/judge-verifier-agent.md) | All scored records, evidence log, `DECISIONS.md`, `references/scoring.md` | `judge_audit` (`status: PASS | FAIL`, checked benchmarks, gaps) | Sequential (mandatory gate before Report) |
| **Report** | [`agents/report-agent.md`](agents/report-agent.md) | Judge-approved records, [`references/output-template.md`](references/output-template.md) | Final user-facing Markdown report with graphs & links | Sequential (last, only after Judge `PASS`) |

## Single-Agent Fallback

If the host agent environment does not support spawning sub-agents (or parallel tool calls are unavailable), execute each role sequentially as phases in the exact order above—including **Phase 5 (Judge Self-Audit)** using [`agents/judge-verifier-agent.md`](agents/judge-verifier-agent.md) before writing the final report.

## Shared JSON Candidate Record

```json
{
  "name": "Exact product title from listing",
  "url": "https://www.amazon.in/dp/EXAMPLE",
  "marketplace": "Amazon.in",
  "price": 2499.0,
  "currency": "INR",
  "rating": 4.3,
  "rating_count": 1240,
  "seller": "Appario Retail Private Ltd",
  "is_cheaper_alternative": false,
  "review_findings": {
    "authenticity": "likely genuine",
    "purchase_signals": {
      "bought_count_label": "1K+ bought in past month",
      "latest_buyers": [
        {
          "buyer": "Rahul S.",
          "date": "2026-12-16",
          "rating": 5,
          "verified": true,
          "variant": "Black / 20000mAh"
        }
      ],
      "activity_series": [
        {"period": "2026-10", "review_count": 14, "verified_count": 12},
        {"period": "2026-11", "review_count": 19, "verified_count": 16},
        {"period": "2026-12", "review_count": 11, "verified_count": 10}
      ]
    },
    "top_voted_reviews": [
      {
        "reviewer": "Ananya M.",
        "rating": 5,
        "helpful_votes": 142,
        "verified": true,
        "date": "2026-11-18",
        "sentiment": "positive",
        "summary": "Delivered 3 full phone charges with 22.5W PD confirmed on USB meter.",
        "review_url": "https://www.amazon.in/gp/customer-reviews/EXAMPLE1"
      }
    ],
    "verified_purchase_pct": 82.0,
    "photo_review_pct": 14.5,
    "photo_review_count": 18,
    "avg_review_length_chars": 145,
    "rating_distribution": {"5": 62, "4": 20, "3": 8, "2": 4, "1": 6},
    "burst_7d_max_share": 0.12,
    "duplicate_similarity_ratio": 0.04,
    "feature_consistency": true,
    "reviewer_history_notes": "Sampled reviewers have varied past categories",
    "top_praises": ["Battery lasts 8+ hours", "Solid hinge build", "Fast USB-C charging"],
    "top_complaints": ["Gets warm under heavy load", "Short included cable", "No carrying pouch"],
    "detected_patterns": []
  },
  "seller_findings": {
    "seller_name": "Appario Retail Private Ltd",
    "seller_age_days": 1825,
    "seller_rating_pct": 94.0,
    "brand_authorized": true,
    "fulfilment": "marketplace-fulfilled",
    "return_window_days": 7,
    "warranty_info": "1 year manufacturer warranty",
    "scam_reports_found": false,
    "off_platform_payment_requested": false
  },
  "price_findings": {
    "compared_prices": [
      {"marketplace": "Amazon.in", "price": 2499.0, "url": "https://..."},
      {"marketplace": "Flipkart", "price": 2599.0, "url": "https://..."}
    ],
    "price_history_points": [
      {"date": "2026-10-20", "price": 2699.0},
      {"date": "2026-11-20", "price": 2549.0},
      {"date": "2026-12-20", "price": 2499.0}
    ],
    "market_median": 2549.0,
    "deviation_pct": -1.96,
    "too_good_to_be_true": false,
    "price_history_note": "Steady between 2499 and 2699 over 60 days",
    "taxes_included": true
  },
  "trust_score": {
    "total": 86.5,
    "breakdown": {
      "review_authenticity": 31.0,
      "verified_and_photos": 18.0,
      "seller_credibility": 14.0,
      "rating_volume_distribution": 9.0,
      "price_sanity": 9.5,
      "return_warranty": 5.0
    }
  },
  "fit_score": 85.0,
  "final_rank_score": 86.05,
  "flags": [],
  "reject_reasons": [],
  "verdict": "Highly Trusted",
  "graphs": {
    "buying_activity_chart": "...",
    "price_chart": "..."
  },
  "judge_audit": {
    "status": "PASS",
    "verified_benchmarks": [
      "All URLs visited in session",
      "trust_score.py output matches breakdown",
      "DECISIONS.md rules HR-1..HR-7 and FL-1..FL-7 checked",
      "Top-voted reviews and graph points match observed listing data"
    ],
    "gaps_found": []
  },
  "unverified_items": [
    "Could not verify long-term durability beyond 6 months"
  ]
}
```

## Global Rules

1. **Evidence required for every claim.** Every praise, complaint, buyer name, bought count, helpful-vote count, graph point, seller age, price, and flag must trace back to a page or tool output observed in the current run.
2. **Visited links only.** Every `url` and `review_url` in the candidate record and final report must be a URL the agent actually opened and read—never reconstructed from memory or search snippets alone.
3. **Audit trail.** Log both what was checked and what could not be checked (`unverified_items`).
4. **Judge sign-off required.** Do not deliver the final report until the Judge Verifier Agent returns `PASS`.
