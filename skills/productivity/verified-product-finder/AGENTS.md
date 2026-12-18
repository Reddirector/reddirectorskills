# Agent Pipeline & Coordination (`AGENTS.md`)

This document defines the multi-agent architecture, handoff schema, parallelization rules, single-agent fallback, and global evidence rules for `verified-product-finder`.

## Pipeline Overview

```
User Query
   │
   ▼
[1. Coordinator / Intake]
   │
   ▼
[2. Discovery Agent]  ──(5–8 candidate JSON records)──┐
                                                      │
   ┌──────────────────────────────────────────────────┘
   ▼ (Per candidate, run 3 verifiers in parallel)
   ├──► [3a. Review Analyst Agent]
   ├──► [3b. Seller Verifier Agent]
   └──► [3c. Price Checker Agent]
   │
   ▼ (Merged candidate JSON records)
[4. Scoring Agent] ──(trust_score.py + DECISIONS.md)──► [5. Report Agent]
```

## Roles & Handoffs

| Role | Spec File | Input | Output Added to Record | Runs In Parallel? |
| :--- | :--- | :--- | :--- | :--- |
| **Discovery** | [`agents/discovery-agent.md`](agents/discovery-agent.md) | User intake constraints, [`references/marketplaces.md`](references/marketplaces.md) | Initial candidate records (`name`, `url`, `marketplace`, `price`, `currency`, `rating`, `rating_count`, `seller`) | Sequential (first) |
| **Review Analyst** | [`agents/review-analyst-agent.md`](agents/review-analyst-agent.md) | Candidate `url`, [`references/red-flags.md`](references/red-flags.md), [`scripts/review_stats.py`](scripts/review_stats.py) | `review_findings`, `unverified_items` | **Yes** (with Seller & Price per candidate) |
| **Seller Verifier** | [`agents/seller-verifier-agent.md`](agents/seller-verifier-agent.md) | Candidate `url`, `seller`, `marketplace` | `seller_findings`, `unverified_items` | **Yes** (with Review & Price per candidate) |
| **Price Checker** | [`agents/price-checker-agent.md`](agents/price-checker-agent.md) | Candidate `name`, `price`, `currency`, [`scripts/price_sanity.py`](scripts/price_sanity.py) | `price_findings`, `unverified_items` | **Yes** (with Review & Seller per candidate) |
| **Scoring** | [`agents/scoring-agent.md`](agents/scoring-agent.md) | Completed candidate records, [`references/scoring.md`](references/scoring.md), [`DECISIONS.md`](DECISIONS.md), [`scripts/trust_score.py`](scripts/trust_score.py) | `trust_score`, `fit_score`, `final_rank_score`, `flags`, `verdict`, `reject_reasons` | Sequential (after all 3 verifiers) |
| **Report** | [`agents/report-agent.md`](agents/report-agent.md) | Scored & decided records, [`references/output-template.md`](references/output-template.md) | Final user-facing Markdown report | Sequential (last) |

## Single-Agent Fallback

If the host agent environment does not support spawning sub-agents (or parallel tool calls are unavailable), the single agent **must execute each role sequentially as phases** in the exact order above:
1. Phase 1: Intake
2. Phase 2: Discovery (collect 5–8 candidates)
3. Phase 3: For each candidate, run Review Analysis → Seller Verification → Price Check
4. Phase 4: Scoring & Decisions (`scripts/trust_score.py` + `DECISIONS.md`)
5. Phase 5: Report generation (`references/output-template.md`)

Do not skip any role's checklist or "Never do" constraints when running in single-agent mode.

## Shared JSON Candidate Record

Every role reads and enriches the same JSON structure per candidate:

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
  "review_findings": {
    "authenticity": "likely genuine | mixed | suspicious | insufficient data",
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
    "market_median": 2549.0,
    "deviation_pct": -1.96,
    "too_good_to_be_true": false,
    "price_history_note": "Steady between 2399 and 2699 over 30 days",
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
  "unverified_items": [
    "Could not verify long-term durability beyond 6 months"
  ]
}
```

## Global Rules

1. **Evidence required for every claim.** Every praise, complaint, seller age, price, and flag must trace back to a page or tool output observed in the current run.
2. **Visited links only.** Every `url` in the candidate record and final report must be a URL the agent actually opened and read — never reconstructed from memory or search snippets alone.
3. **Audit trail.** Log both what was checked (e.g., `"Sorted by Most Recent and Most Critical, read 25 reviews"`) and what could not be checked (e.g., `"Could not verify seller age: hidden behind login"` -> append to `unverified_items`).
4. **No cross-contamination.** Never copy findings from one product variant or seller onto another without verifying the exact listing URL.
