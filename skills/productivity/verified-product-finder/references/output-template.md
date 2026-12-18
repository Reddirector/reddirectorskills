# Final Report Template (`output-template.md`)

Use this exact structure for the final report. Keep language short, plain, and evidence-backed. Never include `Do Not Buy` products in the Ranked Recommendations table.

```markdown
## Search Summary
Searched <N> listings across <marketplaces> for <product type>. Assumptions: <country, budget ceiling, must-haves, and any stated defaults>.

## Ranked Recommendations

| Rank | Product | Marketplace | Price | Trust Score | Verdict | Direct Link |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| 1 | <Exact Product Name> | <Marketplace> | <Currency Price> | <Score>/100 | <Verdict> | [View Listing](<visited_url>) |

*(If 0 products survived, omit this table and explain why no candidates met the safety and preference bar.)*

## Verification Details (Top Products)

### 1. <Exact Product Name> — <Verdict> (<Trust Score>/100)
- **Why it is trusted:** <Verified purchase %> verified purchases, <photo review count> customer photo reviews, review authenticity rated **<likely genuine / mixed / suspicious / insufficient data>**.
- **Top praises:** <3 concise paraphrased points with evidence counts>
- **Top complaints:** <3 concise paraphrased points with evidence counts>
- **Seller details:** <Seller name>, <marketplace-fulfilled / self-shipped>, <brand-authorized status>, <seller age & rating if verified>, <return window & warranty>.
- **Price sanity:** Listed at <price>; market median across <N> marketplaces is <median> (<deviation%>).
- **Red flags found:** <None, or list each flag ID + plain-English explanation>.
- **Could not verify:** <List every unverified item explicitly, or "None">.

*(Repeat for each surviving top product.)*

## Rejected Products (Do Not Buy)

| Product | Marketplace | Price | Exact Rejection Reason |
| :--- | :--- | :---: | :--- |
| <Product Name> | <Marketplace> | <Price> | **<Rule ID>:** <Plain-English reason observed on listing> |

*(If none were rejected, write: "No candidates triggered a hard reject rule.")*

## Final Recommendation & Safety Checklist
- **Best match for your needs:** <1–2 sentences matching the #1 (or runner-up) pick to the user's stated budget, must-haves, and nice-to-haves>.
- **Safety checklist before buying:**
  - Pay **only** inside the official marketplace checkout (never via external UPI, WhatsApp, or bank transfer).
  - Confirm the **return/replacement window** on the checkout page and record an unboxing video for high-value items.
  - Keep the **GST/tax invoice** for manufacturer warranty claims.
```
