---
name: verified-product-finder
description: Verifies physical products before recommending them by inspecting real marketplace listings, latest buyers, purchase volume, top helpful-voted reviews, seller credibility, price graphs, and cheaper well-reviewed alternatives, cross-checked by a Judge sub-agent. Activate when the user asks to find, compare, buy, recommend, or verify a physical product, asks for price/buying graphs, or pastes an Amazon, Flipkart, or other shopping link to check legitimacy. Do NOT activate for services, software, or pure price lookups with no trust question.
---

# Verified Product Finder

Verify physical products from primary marketplace listings instead of ranking search snippets. Recommend only products that real buyers have purchased and reviewed, show the evidence (including latest buyers, purchase volume, top helpful-voted reviews, and buying/price graphs), suggest cheaper well-reviewed alternatives, and cross-verify everything through a Judge sub-agent before answering.

Use whatever web search, fetch, or browser tools your environment provides. Never fabricate reviews, ratings, prices, URLs, helpful-vote counts, buyer names, or seller details.

## Workflow

### 1. Intake
Capture from the user's prompt:
- **Product type** (or **pasted product URL** from Amazon, Flipkart, or any shopping platform)
- **Budget** (hard ceiling unless the user says flexible)
- **Must-have features** (hard filters) and **nice-to-haves** (fit score only)
- **Graph preference** (include buying-activity & price graphs by default when data exists; emphasize detailed price graphs if requested)
- **Country** (default: **India** — Amazon.in, Flipkart, Croma, Reliance Digital, and official brand stores)

Ask **at most 2 clarifying questions**, and only if essential. Otherwise, state assumptions clearly and proceed.

### 2. Discovery & Cheaper Alternatives
Follow [`agents/discovery-agent.md`](agents/discovery-agent.md).
- If a product URL is pasted, open that exact URL first and extract its specs, price, seller, and reviews, then find comparable listings on trusted marketplaces.
- Collect **exactly 3 candidates** (hard cap per run to avoid endless searching) from trusted marketplaces or official brand sites in [`references/marketplaces.md`](references/marketplaces.md), including at least **1 cheaper similar alternative** with strong ratings for comparison.
- Never use random blogs, affiliate roundups, ad pages, or unknown stores as primary sources of truth.

### 3. Deep Verification (Per Candidate)
Run the three verification roles in parallel (or sequentially if your environment has no sub-agent support, per [`AGENTS.md`](AGENTS.md)):
1. **Review Analysis** — [`agents/review-analyst-agent.md`](agents/review-analyst-agent.md): inspect latest buyers, purchase volume (`"X+ bought"` if shown), **top 3–4 highest helpful-voted reviews** (positive, negative, mixed) with direct links, and run [`scripts/review_stats.py`](scripts/review_stats.py).
2. **Seller Verification** — [`agents/seller-verifier-agent.md`](agents/seller-verifier-agent.md): verify seller age, rating, brand authorization, fulfilment, return/warranty, and off-platform payment risks.
3. **Price Sanity & History** — [`agents/price-checker-agent.md`](agents/price-checker-agent.md): compare across ≥2 trusted marketplaces, capture any visible price history points, and run [`scripts/price_sanity.py`](scripts/price_sanity.py).

### 4. Scoring, Decisions & Graphs
1. **Score & Decide** per [`agents/scoring-agent.md`](agents/scoring-agent.md), [`references/scoring.md`](references/scoring.md), [`scripts/trust_score.py`](scripts/trust_score.py), and [`DECISIONS.md`](DECISIONS.md).
2. **Verify Cheaper Alternatives:** Ensure suggested cheaper alternatives pass Hard Rejects and hold at least `Trusted with Caution` (score ≥ 65).
3. **Build Graphs:** Run [`scripts/graph_builder.py`](scripts/graph_builder.py) to generate Mermaid + ASCII charts for buying/review activity over time and marketplace/historical prices.

### 5. Mandatory Judge Cross-Verification Gate
Before generating the final user response, run [`agents/judge-verifier-agent.md`](agents/judge-verifier-agent.md).
- The Judge sub-agent audits every claim, visited URL, score calculation, decision rule, graph data point, top-voted review, and cheaper alternative against observed evidence.
- If the Judge returns `FAIL`, fix every cited gap before proceeding. Never present an unverified or failed draft to the user.

### 6. Report
Follow [`agents/report-agent.md`](agents/report-agent.md) and [`references/output-template.md`](references/output-template.md).

## Honesty Rules
- **Say "could not verify" instead of guessing.** Never fill missing fields (such as purchase count, buyer names, or price history) with estimates.
- **Never invent data.** Every price, rating, helpful-vote count, buyer detail, seller name, and URL must come from a page visited in this session.
- **Never claim a review is genuine with 100% certainty.** Use: `likely genuine`, `mixed`, `suspicious`, or `insufficient data`.
- **No affiliate-style bias, no checkout/payment entry.**
- **Respect site access boundaries.** Respect `robots.txt` and site terms; never bypass logins, CAPTCHAs, or paywalls. If a site blocks access, log it in `unverified_items`, report it, and use another trusted source.

## Supporting Files Index
- Pipeline, handoffs, and JSON schema: [`AGENTS.md`](AGENTS.md)
- Reject, flag, verdict, and tie-breaker rules: [`DECISIONS.md`](DECISIONS.md)
- Sub-agent role specs: [`agents/`](agents/)
- Formulas, red flags, marketplaces, output format: [`references/`](references/)
- Deterministic Python 3 helpers: [`scripts/`](scripts/)
- Sample queries and illustration report: [`examples/`](examples/)
