# Sample Report (`sample-report.md`)

> **Illustration Only:** All product names, buyer names, prices, sellers, URLs, helpful-vote counts, and review figures below are **placeholder data** created to demonstrate the output format in [`../references/output-template.md`](../references/output-template.md). They do not represent real products.

---

## Search Summary
Verified 3 products across Amazon.in and Flipkart for a 20000mAh USB-C PD power bank (≥22.5W). Filters: Country = India (INR), hard budget ceiling = ₹2,500, min rating = 4★ & above, must-have = 20000mAh + USB-C PD ≥22.5W. Excluded from prior runs: none.
**Judge Cross-Verification:** `PASS` (7/7 benchmarks verified against visited URLs and deterministic scripts).

## Ranked Recommendations

| Rank | Product | Marketplace | Price | Trust Score | Verdict | Direct Link |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| 1 | VoltCore Pro 20000mAh 22.5W Power Bank (Placeholder) | Amazon.in | ₹2,199 | 91.5/100 | Highly Trusted | [View Listing](https://www.amazon.in/dp/PLACEHOLDER01) |
| 2 | ChargeGrid 20K PD 30W (Placeholder) | Flipkart | ₹2,399 | 74.0/100 | Trusted with Caution | [View Listing](https://www.flipkart.com/p/PLACEHOLDER02) |

## Verification Details (Top Products)

### 1. VoltCore Pro 20000mAh 22.5W Power Bank (Placeholder) — Highly Trusted (91.5/100)
- **Purchase volume & latest buyers:** `1K+ bought in past month`. Latest verified buyers: `Rahul S.` (2026-12-16, Black / 20000mAh), `Priya K.` (2026-12-14, Black / 20000mAh), `Arjun V.` (2026-12-12, Blue / 20000mAh).
- **Why it is trusted:** 84% verified purchases (across 30 sampled reviews), 22 customer photo reviews, review authenticity rated **likely genuine**.
- **Top helpful-voted reviews (balanced mix):**
  - **Positive (142 helpful, 5★, 2026-11-18):** Delivered 3 full phone charges with 22.5W PD confirmed on a USB meter — *Ananya M.* ([Read Review](https://www.amazon.in/gp/customer-reviews/PLACEHOLDER-R1))
  - **Mixed (64 helpful, 3★, 2026-11-05):** Fast output and solid casing, but the included 20cm USB-C cable is too short for desk use — *Karthik R.* ([Read Review](https://www.amazon.in/gp/customer-reviews/PLACEHOLDER-R2))
  - **Negative (39 helpful, 1★, 2026-10-29):** Unit stopped fast-charging after 3 weeks; replacement via 7-day window was smooth only within week 1 — *Neha D.* ([Read Review](https://www.amazon.in/gp/customer-reviews/PLACEHOLDER-R3))
- **Top praises:** Delivers ~3 full phone charges (8 verified reviews), fast 22.5W USB-C PD charging confirmed with meter photos (5 reviews), sturdy matte shell (6 reviews).
- **Top complaints:** Heavy at ~410g for pocket carry (5 reviews), included USB-C cable is short at 20cm (4 reviews), slow recharge on a 10W adapter (3 reviews).
- **Seller details:** VoltCore Official Store (India), Fulfilled by Amazon, brand-authorized, seller active 4+ years with 95% positive rating, 7-day replacement, 1-year manufacturer warranty.
- **Price sanity:** Listed at ₹2,199; market median across 3 marketplaces (Amazon.in ₹2,199, Flipkart ₹2,299, Croma ₹2,349) is ₹2,299 (-4.35%).
- **Red flags found:** None.
- **Could not verify:** Long-term battery cell degradation beyond 12 months.

## Buying Activity & Price Graphs

### Buying / Review Activity Over Time (VoltCore Pro 20000mAh)
```mermaid
xychart-beta
    title "Buying & Review Activity: VoltCore Pro 20000mAh"
    x-axis ["2026-10", "2026-11", "2026-12"]
    y-axis "Reviews / Verified Buys" 0 --> 23
    bar [14, 19, 11]
    line [12, 16, 10]
```
```text
Period     | Total | Verified | Chart
-----------+-------+----------+--------------------------
2026-10    |    14 |       12 | ##################
2026-11    |    19 |       16 | ########################
2026-12    |    11 |       10 | ##############
```
Source: [Product Reviews](https://www.amazon.in/dp/PLACEHOLDER01#customerReviews)

### Price Comparison & History (VoltCore Pro 20000mAh)
```mermaid
xychart-beta
    title "Marketplace Prices (INR): VoltCore Pro 20000mAh"
    x-axis ["Amazon.in", "Flipkart", "Croma"]
    y-axis "Price (INR)" 0 --> 2702
    bar [2199, 2299, 2349]
```
```text
Marketplace      | Price (INR) | Chart
-----------------+-------------+--------------------------
Amazon.in        |     2199.00 | ######################
Flipkart         |     2299.00 | #######################
Croma            |     2349.00 | ########################
```
Sources: [Amazon.in](https://www.amazon.in/dp/PLACEHOLDER01) | [Flipkart](https://www.flipkart.com/p/PLACEHOLDER01F) | [Croma](https://www.croma.com/p/PLACEHOLDER01C)

## Cheaper Well-Reviewed Alternatives

| Product | Marketplace | Price (Savings) | Trust Score | Verdict | Key Trade-off | Direct Link |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| PocketJuice 20K 22.5W Slim (Placeholder) | Flipkart | ₹1,599 (-₹600) | 82.0/100 | Highly Trusted | Plastic shell, 1 USB-C port instead of 2 | [View Listing](https://www.flipkart.com/p/PLACEHOLDER-ALT1) |
| LiteCell 10000mAh 22.5W PD (Placeholder) | Amazon.in | ₹1,199 (-₹1,000) | 80.5/100 | Highly Trusted | Half the capacity (10000mAh vs 20000mAh) | [View Listing](https://www.amazon.in/dp/PLACEHOLDER-ALT2) |

## Rejected Products (Do Not Buy)

| Product | Marketplace | Price | Exact Rejection Reason |
| :--- | :--- | :---: | :--- |
| UltraMax 30000mAh Pocket Brick (Placeholder) | Flipkart | ₹699 | **HR-2:** Only 6 reviews and priced 69% below market median. **HR-7:** Title claims 30000mAh, spec table lists 10000mAh. |
| NovaPower 20K Fast (Placeholder) | Amazon.in | ₹1,899 | **HR-3:** Review burst detected (64% of sampled reviews posted within a single 7-day window). |
| DirectDeal 20K PD (Placeholder) | Unknown Store | ₹1,299 | **HR-6:** Checkout page asks for direct UPI transfer to a personal ID instead of marketplace checkout. |

## Final Recommendation & Safety Checklist
- **Best match for your needs:** Choose **VoltCore Pro 20000mAh 22.5W Power Bank (Placeholder)** at ₹2,199 for full 20000mAh + dual-port 22.5W PD, or **PocketJuice 20K 22.5W Slim (Placeholder)** at ₹1,599 to save ₹600 with verified 4.3★ reviews.
- **Safety checklist before buying:**
  - Pay **only** inside the official marketplace checkout (never via external UPI, WhatsApp, or bank transfer).
  - Confirm the **return/replacement window** on the checkout page and record an unboxing video.
  - Keep the **GST/tax invoice** for manufacturer warranty claims.

## Seen Products (Excluded on Next Run)
- `VoltCore Pro 20000mAh 22.5W Power Bank (Placeholder)` | `https://www.amazon.in/dp/PLACEHOLDER01` | `Highly Trusted`
- `ChargeGrid 20K PD 30W (Placeholder)` | `https://www.flipkart.com/p/PLACEHOLDER02` | `Trusted with Caution`
- `PocketJuice 20K 22.5W Slim (Placeholder)` | `https://www.flipkart.com/p/PLACEHOLDER-ALT1` | `Highly Trusted`
