---
name: verified-product-finder
description: Verifies up to 3 physical products per run from real marketplace listings, latest buyers, purchase volume, top helpful-voted reviews, seller credibility, price graphs, and cheaper alternatives, cross-checked by a Judge sub-agent. Activate when the user asks to find, compare, buy, recommend, or verify a physical product, asks for price/buying graphs, or pastes a shopping link. Do NOT activate for services, software, or pure price lookups with no trust question.
---

# Verified Product Finder

Verify **exactly 3 products per run** from real marketplace pages—never endless search loops.

## Hard Run Bounds (Anti-Loop Rule)
- **3-product cap:** Shortlist and verify **at most 3 products** per run.
- **1-pass pipeline:** 1 Discovery pass → 1 Verification pass per product → 1 Scoring/Graph pass → 1 Judge pass → Deliver report.
- **Never loop on blocks:** If a page or review sort is behind login/CAPTCHA, log `"Could not verify"` and move on.
- **No repeats on follow-ups:** Keep a compact `seen_products` summary (`name`, `url`, `verdict`). On any re-run ("show more", "not satisfied", "more options"), **exclude all `seen_products`** and pick **3 brand-new products** never discussed before.

## Workflow

### 1. Intake
Capture (ask at most 2–3 crisp questions only if missing; otherwise state defaults and run):
- **Budget ceiling** (default: India / INR, hard ceiling unless marked flexible)
- **Minimum star rating** (e.g., `4★ & above`, `3★ & above`, `5★ only`; default `4★ & above`)
- **Must-have compatibility/features** (e.g., Android/iOS) or **pasted product URL**

### 2. Discovery (Max 3 Products) — [`agents/discovery-agent.md`](agents/discovery-agent.md)
- If a URL is pasted, open it first as Candidate 1, then find 2 comparable alternatives (including ≥1 cheaper option) from [`references/marketplaces.md`](references/marketplaces.md).
- Otherwise, shortlist the **top 3** unseen candidates matching budget and minimum star rating (including ≥1 cheaper option).

### 3. Deep Verification (Per Candidate)
Run in parallel (or sequentially if no sub-agents, per [`AGENTS.md`](AGENTS.md)):
1. **Reviews** — [`agents/review-analyst-agent.md`](agents/review-analyst-agent.md) + [`scripts/review_stats.py`](scripts/review_stats.py): latest buyers, `"bought in past month"`, **3–4 top helpful-voted reviews** (positive, negative, mixed) with links, and [`references/red-flags.md`](references/red-flags.md).
2. **Seller** — [`agents/seller-verifier-agent.md`](agents/seller-verifier-agent.md): seller name, age, rating, brand authorization, fulfilment, return/warranty, off-platform payment check.
3. **Price** — [`agents/price-checker-agent.md`](agents/price-checker-agent.md) + [`scripts/price_sanity.py`](scripts/price_sanity.py): compare ≥2 trusted marketplaces + visible price history points.

### 4. Score, Decide & Graph
- Run [`scripts/trust_score.py`](scripts/trust_score.py) per [`references/scoring.md`](references/scoring.md) and [`agents/scoring-agent.md`](agents/scoring-agent.md).
- Apply [`DECISIONS.md`](DECISIONS.md) (Hard Rejects, Flags, Verdict Tiers).
- Run [`scripts/graph_builder.py`](scripts/graph_builder.py) for buying-activity and price charts.

### 5. Judge Gate (1 Pass) — [`agents/judge-verifier-agent.md`](agents/judge-verifier-agent.md)
Cross-verify visited URLs, script math, `DECISIONS.md` rules, top-voted reviews, graph data, and `"Could not verify"` items. Only deliver on `PASS`.

### 6. Report — [`agents/report-agent.md`](agents/report-agent.md) & [`references/output-template.md`](references/output-template.md)
Include the **Compact `seen_products` Summary** at the end so follow-up runs never repeat these 3 products.

## Honesty Rules
- Say `"Could not verify"` instead of guessing; never invent prices, ratings, buyer names, vote counts, or URLs.
- Use `likely genuine`, `mixed`, `suspicious`, or `insufficient data`—never claim 100% certainty.
- Never bypass logins, CAPTCHAs, or paywalls; never complete checkout or enter payment details.
