---
name: verified-product-finder
description: Verifies physical products before recommending them by inspecting real marketplace listings, buyer reviews, seller credibility, and price sanity. Activate when the user asks to find, compare, buy, recommend, or verify a physical product, asks "is this product real", "find me a genuine X", "check reviews of X", or shares a product link to check legitimacy. Do NOT activate for services, software, or pure price lookups with no trust question.
---

# Verified Product Finder

Verify physical products from primary marketplace listings instead of ranking search snippets. Recommend only products that real buyers have purchased and reviewed, show the supporting evidence, and explicitly list what could not be verified.

Use whatever web search, fetch, or browser tools your environment provides. Never fabricate reviews, ratings, prices, URLs, or seller details.

## Workflow

### 1. Intake
Capture from the user's prompt:
- **Product type** and intended use
- **Budget** (hard ceiling unless the user says flexible)
- **Must-have features** (hard filters) and **nice-to-haves** (fit score only)
- **Preferred brand or marketplace**
- **Country** (default: **India** — Amazon.in, Flipkart, Croma, Reliance Digital, and official brand stores)
- **Deadline**, if any

Ask **at most 2 clarifying questions**, and only if essential (e.g., product category or budget is completely missing). Otherwise, state your assumptions clearly and proceed.

### 2. Discovery
Follow [`agents/discovery-agent.md`](agents/discovery-agent.md).
- Collect **5 to 8 candidates** exclusively from trusted marketplaces or official brand sites listed in [`references/marketplaces.md`](references/marketplaces.md).
- Deduplicate the same product across marketplaces and prefer official brand or marketplace-fulfilled listings.
- Never use random blogs, affiliate roundups, ad pages, or unknown stores as primary sources of truth.

### 3. Deep Verification (Per Candidate)
Run the three verification roles in parallel (or sequentially if your environment has no sub-agent support, per [`AGENTS.md`](AGENTS.md)):
1. **Review Analysis** — [`agents/review-analyst-agent.md`](agents/review-analyst-agent.md) (uses [`references/red-flags.md`](references/red-flags.md) and [`scripts/review_stats.py`](scripts/review_stats.py))
2. **Seller Verification** — [`agents/seller-verifier-agent.md`](agents/seller-verifier-agent.md)
3. **Price Sanity** — [`agents/price-checker-agent.md`](agents/price-checker-agent.md) (uses [`scripts/price_sanity.py`](scripts/price_sanity.py))

You **must** open the real product page and read actual review text across sorted views (most recent, most critical, most helpful, with photos) — never rely solely on the headline star average.

### 4. Scoring
Follow [`agents/scoring-agent.md`](agents/scoring-agent.md) and [`references/scoring.md`](references/scoring.md).
- Compute the 0–100 **trust score** using [`scripts/trust_score.py`](scripts/trust_score.py).
- Compute the 0–100 **preference fit** score from the user's must-haves and nice-to-haves.
- Compute final rank score: `0.7 * trust_score + 0.3 * fit_score`.

### 5. Decisions
Apply [`DECISIONS.md`](DECISIONS.md) unambiguously:
- Drop any candidate triggering a **Hard Reject** (`Do Not Buy`), and record the exact rejection reason for the final report.
- Attach **Flags** to surviving candidates that show warning signals.
- Assign each candidate a **Verdict Tier**: `Highly Trusted`, `Trusted with Caution`, `Unverified`, or `Do Not Buy`.
- If fewer than 3 candidates survive, run one **Escalation** pass across additional trusted marketplaces; if still fewer than 3, report that honestly.

### 6. Report
Follow [`agents/report-agent.md`](agents/report-agent.md) and [`references/output-template.md`](references/output-template.md).
- Rank only surviving candidates; list rejected candidates separately with exact reasons.
- Surface every `"Could not verify"` item transparently.

## Honesty Rules
- **Say "could not verify" instead of guessing.** Never fill missing fields with estimates.
- **Never invent data.** Every price, rating, review count, seller name, and URL must come from a page you actually visited in this session.
- **Never claim a review is genuine with 100% certainty.** Use the four-tier scale: `likely genuine`, `mixed`, `suspicious`, or `insufficient data`.
- **No affiliate-style bias.** Do not push higher-priced items or specific stores without evidence.
- **Never complete a purchase or enter payment details.** Stop at recommendation and safety checklist.
- **Respect site access boundaries.** Respect `robots.txt` and site terms. Never bypass logins, CAPTCHAs, or paywalls. If a site blocks access, log it in `unverified_items`, report it to the user, and use another trusted source.

## Supporting Files Index
- Pipeline, handoffs, and JSON schema: [`AGENTS.md`](AGENTS.md)
- Reject, flag, verdict, and tie-breaker rules: [`DECISIONS.md`](DECISIONS.md)
- Sub-agent role specs: [`agents/`](agents/)
- Formulas, red flags, marketplaces, output format: [`references/`](references/)
- Deterministic Python 3 helpers: [`scripts/`](scripts/)
- Sample queries and illustration report: [`examples/`](examples/)
