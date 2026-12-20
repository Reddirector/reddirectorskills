# Agent Pipeline & Shared Record (`AGENTS.md`)

## Pipeline (1 Bounded Pass per Run)

```
Intake (Budget + Min Stars + Must-Haves)
   │
   ▼
Discovery Agent (3 unseen products max, incl. ≥1 cheaper option)
   │
   ├──► Review Analyst Agent   (parallel per product)
   ├──► Seller Verifier Agent  (parallel per product)
   └──► Price Checker Agent    (parallel per product)
   │
   ▼
Scoring Agent (trust_score.py + DECISIONS.md + graph_builder.py)
   │
   ▼
Judge Verifier Agent (1-pass audit → PASS / fix gaps)
   │
   ▼
Report Agent (output-template.md + compact seen_products summary)
```

**Single-agent fallback:** If sub-agents or parallel calls are unavailable, run the exact same steps sequentially and perform the Judge audit as a self-check before replying.

**Follow-up memory (`seen_products`):** Every run outputs a compact list of inspected products (`{name, url, price, verdict}`). Any subsequent run in the conversation **must exclude** all `seen_products` and select 3 new products.

## Shared JSON Candidate Record

```json
{
  "name": "Exact listing title",
  "url": "https://www.amazon.in/dp/EXAMPLE",
  "marketplace": "Amazon.in",
  "price": 2499.0,
  "currency": "INR",
  "rating": 4.0,
  "rating_count": 1785,
  "seller": "VRP Telematics",
  "is_cheaper_alternative": false,
  "review_findings": {
    "authenticity": "likely genuine | mixed | suspicious | insufficient data",
    "purchase_signals": {
      "bought_count_label": "900+ bought in past month",
      "latest_buyers": [{"buyer": "Name", "date": "YYYY-MM-DD", "rating": 5, "verified": true, "variant": "Black"}],
      "activity_series": [{"period": "YYYY-MM", "review_count": 5, "verified_count": 5}]
    },
    "top_voted_reviews": [
      {"reviewer": "Name", "rating": 5, "helpful_votes": 165, "verified": true, "date": "YYYY-MM-DD", "sentiment": "positive", "summary": "...", "review_url": "https://..."}
    ],
    "verified_purchase_pct": 100.0,
    "photo_review_pct": 33.3,
    "photo_review_count": 4,
    "avg_review_length_chars": 60.0,
    "rating_distribution": {"5": 33.3, "4": 33.3, "3": 8.3, "2": 0.0, "1": 25.0},
    "burst_7d_max_share": 0.25,
    "duplicate_similarity_ratio": 0.0,
    "feature_consistency": true,
    "top_praises": [],
    "top_complaints": [],
    "detected_patterns": []
  },
  "seller_findings": {
    "seller_name": "VRP Telematics",
    "seller_age_days": null,
    "seller_rating_pct": null,
    "brand_authorized": true,
    "fulfilment": "marketplace-fulfilled",
    "return_window_days": 10,
    "warranty_info": "1 Year Warranty",
    "scam_reports_found": false,
    "off_platform_payment_requested": false
  },
  "price_findings": {
    "compared_prices": [{"marketplace": "Amazon.in", "price": 2499.0, "url": "https://..."}],
    "price_history_points": [],
    "market_median": null,
    "deviation_pct": null,
    "too_good_to_be_true": false,
    "taxes_included": true
  },
  "trust_score": {"total": 91.0, "breakdown": {}},
  "fit_score": 85.0,
  "final_rank_score": 89.2,
  "flags": [],
  "reject_reasons": [],
  "verdict": "Highly Trusted",
  "graphs": {"buying_activity_chart": {}, "price_chart": {}},
  "judge_audit": {"status": "PASS", "verified_benchmarks": [], "gaps_found": []},
  "unverified_items": []
}
```

## Global Rules
1. Every claim, number, and URL must come from a page or script output observed in this run.
2. Mark missing or login-blocked fields `"Could not verify"`—never guess or retry endlessly.
