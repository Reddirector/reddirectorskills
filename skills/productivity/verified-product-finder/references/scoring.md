# Scoring Formula & Weights (`scoring.md`)

`verified-product-finder` separates **Trust Score** (is this listing genuine and safe?) from **Preference Fit** (does it match what the user wants?).

---

## 1. Trust Score (0–100)

| Component | Max Points | Exact Scoring Rule |
| :--- | :---: | :--- |
| **1. Review Authenticity** | **35** | Based on `review_findings.authenticity` and penalty signals:<br>- `likely genuine`: **35**<br>- `mixed`: **20**<br>- `insufficient data`: **10**<br>- `suspicious`: **0**<br>Deductions: `-10` if `dated_review_count >= 10` and `burst_7d_max_share > 0.30`; `-10` if `duplicate_similarity_ratio >= 0.25`; `-10` if `feature_consistency == false` (floor at `0`). |
| **2. Verified-Purchase & Photo Evidence** | **20** | - **Verified Purchase % (max 12):** `12 * min(verified_purchase_pct / 80, 1.0)` (if `null`, `0`).<br>- **Customer Photos (max 8):** `8` if `photo_review_count >= 10` or `photo_review_pct >= 10%`; `5` if `photo_review_count >= 3`; `2` if `photo_review_count >= 1`; `0` if `0` or `null`. |
| **3. Seller Credibility** | **15** | - **Brand authorized or official store:** `+6`<br>- **Marketplace-fulfilled:** `+4`<br>- **Seller age:** `+3` if `>= 365` days, `+1.5` if `90–364` days, `0` if `< 90` days or `null`<br>- **Seller rating:** `+2` if `>= 90%`, `+1` if `80–89%`, `0` if `< 80%` or `null`<br>- **Scam reports found:** `-10` (floor at `0`). |
| **4. Rating Volume & Distribution** | **10** | - **Volume (max 6):** `6` if `rating_count >= 200`; `4` if `50–199`; `2` if `10–49`; `0` if `< 10` or `null`.<br>- **Distribution health (max 4):** `4` if natural curve (middle ratings `2★+3★+4★ >= 15%` and `rating <= 4.8`); `2` if slightly skewed; `0` if polarized (`5★+1★ > 80%` and middle `< 15%`) or `rating > 4.8` with `< 100` reviews. |
| **5. Price Sanity** | **10** | Based on `deviation_pct` from `market_median`:<br>- Within `-20%` to `+15%`: **10**<br>- `-30%` to `-20.01%` or `+15.01%` to `+30%`: **7**<br>- Below `-30%` (`too_good_to_be_true`): **2**<br>- Above `+30%` (overpriced): **4**<br>- Single-marketplace / `null` median: **6** (cannot cross-check). |
| **6. Return & Warranty Policy** | **10** | - **Return window:** `5` if `>= 7` days return/replacement; `2` if `< 7` days; `0` if non-returnable or `null`.<br>- **Warranty:** `5` if verified manufacturer warranty (`>= 1` year or official category standard); `2` if seller-only or `< 1` year; `0` if none or `null`. |

**Total Trust Score** = sum of all 6 components (0–100, rounded to 1 decimal place). Implemented deterministically in [`../scripts/trust_score.py`](../scripts/trust_score.py).

---

## 2. Preference Fit Score (0–100)

Only computed for candidates that pass hard constraints (budget ceiling and must-have features):
- **Base score (50 pts):** Passed all must-have features and budget ceiling.
- **Nice-to-have match (up to 30 pts):** `30 * (matched_nice_to_haves / total_nice_to_haves)` (award `30` if user listed no nice-to-haves).
- **Budget headroom (up to 10 pts):** `10 * ((budget - price) / budget)` clamped to `[0, 10]` (award `5` if budget was not specified).
- **Preferred brand / marketplace match (up to 10 pts):** `+5` for preferred brand match, `+5` for preferred marketplace match (award `10` if neither was specified).

---

## 3. Final Rank Score

$$\text{Final Rank Score} = 0.7 \times \text{Trust Score} + 0.3 \times \text{Fit Score}$$

---

## Worked Examples

### Example A: Strong Genuine Listing (`Highly Trusted`)
- **Review authenticity:** `likely genuine`, no burst/duplicates/mismatch → **35.0**
- **Verified & photos:** `82%` verified (`12.0`), `18` photo reviews (`8.0`) → **20.0**
- **Seller:** Brand authorized (`6`), marketplace-fulfilled (`4`), age `1825d` (`3`), rating `94%` (`2`), no scam reports → **15.0**
- **Volume & distribution:** `1240` ratings (`6`), healthy distribution (`4`) → **10.0**
- **Price sanity:** `-1.96%` from median → **10.0**
- **Return & warranty:** 7-day replacement (`5`), 1-year manufacturer warranty (`5`) → **10.0**
- **Trust Score = 100.0** (or if 85% verified & 10-day return, etc. → e.g., **86.5**).
- If `Fit Score = 85.0`, **Final Rank Score** = `0.7 * 100.0 + 0.3 * 85.0` = **95.5**.

### Example B: Polarized Listing with Unknown Seller Age (`Trusted with Caution`)
- **Review authenticity:** `mixed` → **20.0**
- **Verified & photos:** `60%` verified (`12 * 60/80 = 9.0`), `4` photo reviews (`5.0`) → **14.0**
- **Seller:** Not brand authorized (`0`), marketplace-fulfilled (`4`), age `null` (`0`), rating `88%` (`1`) → **5.0**
- **Volume & distribution:** `150` ratings (`4`), polarized 5★/1★ split (`0`) → **4.0**
- **Price sanity:** `-12%` from median → **10.0**
- **Return & warranty:** 7-day replacement (`5`), 1-year warranty (`5`) → **10.0**
- **Trust Score = 63.0** → Verdict: **Unverified** (below 65). If seller age were verified `> 365d` (`+3`) and rating `>= 90%` (`+1`), Trust Score becomes **67.0** → **Trusted with Caution**.
