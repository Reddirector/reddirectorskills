# Decision Logic (`DECISIONS.md`)

All reject, flag, verdict, tie-breaker, and run-cap rules in one place.

## 1. Hard Reject Rules (`Do Not Buy`)

| ID | Trigger |
| :--- | :--- |
| **HR-1** | `rating_count == 0` OR zero readable buyer reviews. |
| **HR-2** | `rating_count < 10` AND price `> 40%` below market median (`deviation_pct < -40`). |
| **HR-3** | Review burst: `dated_review_count >= 10` AND `burst_7d_max_share > 0.50` (>50% of dated reviews within 7 days). |
| **HR-4** | `seller_age_days < 90` AND `brand_authorized == false`. |
| **HR-5** | Stock/AI-only images with `0` customer photos AND weak proof (`verified_purchase_pct < 20%` or `< 5` verified reviews). |
| **HR-6** | Off-platform payment requested (external UPI, WhatsApp, direct bank transfer). |
| **HR-7** | Clear spec contradiction between title, images, and description. |

## 2. Flag Rules (Keep Candidate, Warn User)

| ID | Severity | Trigger |
| :--- | :--- | :--- |
| **FL-1** | Major | `rating > 4.8` AND `rating_count < 100`. |
| **FL-2** | Major | `duplicate_similarity_ratio >= 0.25` (or 3+ near-identical reviews). |
| **FL-3** | Major | Reviews describe a different product (listing hijacking). |
| **FL-4** | Moderate | Polarized split: `(5★ + 1★) > 80%` while `(2★ + 3★ + 4★) < 15%`. |
| **FL-5** | Major | Recently changed title or merged unrelated variants. |
| **FL-6** | Minor | Only brand-official sources available (no independent marketplace reviews). |
| **FL-7** | Moderate | Price `> 30%` below market median (`deviation_pct < -30`) without HR-2. |

## 3. Verdict Tiers

| Verdict | Criteria |
| :--- | :--- |
| **Do Not Buy** | Any Hard Reject (`HR-1`–`HR-7`) triggered. |
| **Unverified** | No hard rejects AND (`trust_score.total < 65` OR `authenticity == "insufficient data"`). |
| **Trusted with Caution** | No hard rejects AND (`65 <= trust_score.total <= 79` OR any Major flag OR `authenticity == "mixed"`). |
| **Highly Trusted** | No hard rejects, `trust_score.total >= 80`, zero Major flags, AND `authenticity == "likely genuine"`. |

## 4. Tie-Breakers, Run Cap & User Filters
- **Tie-breakers (within 0.5 pts):** more verified purchases → more customer photos → better return policy → lower price.
- **Run cap:** Always inspect **at most 3 products per run**. If fewer than 2 survive Hard Rejects, report the surviving/rejected results honestly and let the user trigger a follow-up run (which automatically excludes `seen_products`). Never loop endlessly.
- **User filters:** Budget and minimum star rating are **hard filters**; must-have features are **hard filters**; nice-to-haves adjust `fit_score` only.
