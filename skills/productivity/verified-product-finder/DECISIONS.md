# Decision Logic (`DECISIONS.md`)

All reject, flag, verdict, tie-breaker, escalation, and preference rules live here. Apply them deterministically after verification and scoring.

---

## 1. Hard Reject Rules (Drop Immediately → Verdict: `Do Not Buy`)

If **any** condition below is true, mark `verdict = "Do Not Buy"`, record the exact rule in `reject_reasons`, and exclude the product from the ranked recommendations (list it in the Rejected Products section instead).

| ID | Condition | Threshold / Exact Trigger |
| :--- | :--- | :--- |
| **HR-1** | **No real reviews at all** | `rating_count == 0` OR zero readable buyer reviews on the listing. |
| **HR-2** | **Too few reviews + suspiciously cheap** | `rating_count < 10` **AND** price is `> 40%` below market median (`deviation_pct < -40`). |
| **HR-3** | **Review burst** | More than `50%` of sampled/visible dated reviews fall within any single `7-day` window (`burst_7d_max_share > 0.50`). |
| **HR-4** | **New unauthorized seller** | `seller_age_days < 90` **AND** `brand_authorized == false`. |
| **HR-5** | **Stock/AI-only imagery with weak proof** | Product images are only stock or AI-looking with `0` customer photos **AND** few verified purchases (`verified_purchase_pct < 20%` or `< 5` verified reviews). |
| **HR-6** | **Off-platform payment request** | Listing, seller bio, or Q&A asks to pay outside the marketplace (e.g., UPI to a stranger, WhatsApp order, direct bank transfer). |
| **HR-7** | **Mismatched specs** | Clear contradiction between product title, product images, and description/spec table (e.g., title says 10000mAh, spec sheet or photos show 5000mAh or a different item). |

---

## 2. Flag Rules (Keep Candidate, Warn User)

Flags do **not** automatically reject a product, but they **must** be listed in `flags` and shown in the final report. A candidate with one or more **Major** flags cannot receive `Highly Trusted`.

| ID | Severity | Condition | Exact Trigger |
| :--- | :--- | :--- | :--- |
| **FL-1** | Major | **Suspiciously high rating on low volume** | `rating > 4.8` **AND** `rating_count < 100`. |
| **FL-2** | Major | **Near-identical review texts** | `duplicate_similarity_ratio >= 0.25` (or 3+ reviews sharing identical/templated phrasing). |
| **FL-3** | Major | **Reviews mention a different product** | Readable reviews describe a different item, model, or category (classic listing hijacking). |
| **FL-4** | Moderate | **Polarized 5★ / 1★ split** | Combined `5★ + 1★` share `> 80%` while middle ratings (`2★ + 3★ + 4★`) are `< 15%`. |
| **FL-5** | Major | **Recently changed title or variant merge** | Evidence of title rewrite, unrelated Q&A history, or merged variants sharing reviews across different products. |
| **FL-6** | Minor | **Brand-official sources only** | Only official brand store listings exist; no independent third-party marketplace reviews available. |
| **FL-7** | Moderate | **Too-good-to-be-true price** | Price is `> 30%` below market median (`deviation_pct < -30`) without triggering HR-2. |

---

## 3. Verdict Tiers

Evaluate in order from top to bottom:

| Verdict | Criteria |
| :--- | :--- |
| **Do Not Buy** | Any **Hard Reject** (`HR-1` through `HR-7`) is triggered. |
| **Unverified** | No hard rejects, **AND** (`trust_score.total < 65` **OR** `review_findings.authenticity == "insufficient data"` **OR** critical fields like seller and reviews could not be accessed). |
| **Trusted with Caution** | No hard rejects, `trust_score.total` is `65–79` (inclusive), **OR** `trust_score.total >= 80` but has at least one **Major** flag (`FL-1`, `FL-2`, `FL-3`, `FL-5`) or `authenticity == "mixed"`. |
| **Highly Trusted** | No hard rejects, `trust_score.total >= 80` (`80–100`), **AND** zero Major flags, **AND** `review_findings.authenticity == "likely genuine"`. |

---

## 4. Tie-Breakers

When two surviving candidates have the same `final_rank_score` (within `0.5` points), rank using this strict order:
1. **More verified purchases** (higher verified purchase count / percentage)
2. **More customer photos** (higher `photo_review_count`)
3. **Lower return rate / better return policy** (e.g., no "high return item" warning, longer/easier return window)
4. **Better price** (lower landed price in target currency)

---

## 5. Escalation Rule

- After running discovery (**max 3 candidates per run**; hard benchmark cap) and applying Hard Rejects + User Hard Filters:
  - If **2 or more** candidates survive → proceed to Report.
  - If **fewer than 2** candidates survive → widen discovery **once** (up to 3 replacement candidates max) to additional trusted marketplaces from [`references/marketplaces.md`](references/marketplaces.md).
  - If **still fewer than 2** survive after the second pass → do **not** lower the bar or include `Do Not Buy` items as recommendations. Report the surviving items (even if 0 or 1) and explain honestly why the pool was narrow.

---

## 6. User Preference Handling

| Constraint Type | Rule |
| :--- | :--- |
| **Budget** | **Hard ceiling** by default. Drop candidates above budget unless the user explicitly states the budget is flexible (e.g., "around ₹5,000, can stretch"). |
| **Must-have features** | **Hard filter.** Drop candidates missing any stated must-have feature. If feature presence cannot be confirmed on the listing, mark it in `unverified_items` and do not assume it exists. |
| **Nice-to-have features** | **Soft preference.** Never reject for missing nice-to-haves; adjust the `fit_score` (0–100) per [`references/scoring.md`](references/scoring.md). |
