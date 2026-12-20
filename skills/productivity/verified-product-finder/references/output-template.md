# Final Report Template (`output-template.md`)

Use this exact structure for the final report after `judge_audit.status == "PASS"`. Keep language short, plain, and evidence-backed. Never include `Do Not Buy` products in Ranked Recommendations or Cheaper Alternatives.

```markdown
## Search Summary
Searched <N> listings across <marketplaces> for <product type>. Assumptions: <country, budget ceiling, must-haves, and any stated defaults>.
**Judge Cross-Verification:** `PASS` (<count> benchmarks verified against visited URLs and deterministic scripts).

## Ranked Recommendations

| Rank | Product | Marketplace | Price | Trust Score | Verdict | Direct Link |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| 1 | <Exact Product Name> | <Marketplace> | <Currency Price> | <Score>/100 | <Verdict> | [View Listing](<visited_url>) |

*(If 0 products survived, omit this table and explain why no candidates met the safety and preference bar.)*

## Verification Details (Top Products)

### 1. <Exact Product Name> — <Verdict> (<Trust Score>/100)
- **Purchase volume & latest buyers:** <bought_count_label or "Could not verify">. Latest verified buyers: <Buyer 1 (date, variant)>, <Buyer 2 (date, variant)>, <Buyer 3 (date, variant)>.
- **Why it is trusted:** <Verified purchase %> verified purchases, <photo review count> customer photo reviews, review authenticity rated **<likely genuine / mixed / suspicious / insufficient data>**.
- **Top helpful-voted reviews (balanced mix):**
  - **Positive (<helpful_votes> helpful, <rating>★, <date>):** <Concise paraphrase> — *<Reviewer>* ([Read Review](<review_url>))
  - **Negative / Critical (<helpful_votes> helpful, <rating>★, <date>):** <Concise paraphrase> — *<Reviewer>* ([Read Review](<review_url>))
  - **Mixed (<helpful_votes> helpful, <rating>★, <date>):** <Concise paraphrase> — *<Reviewer>* ([Read Review](<review_url>))
- **Top praises:** <3 concise paraphrased points with evidence counts>
- **Top complaints:** <3 concise paraphrased points with evidence counts>
- **Seller details:** <Seller name>, <marketplace-fulfilled / self-shipped>, <brand-authorized status>, <seller age & rating if verified>, <return window & warranty>.
- **Price sanity:** Listed at <price>; market median across <N> marketplaces is <median> (<deviation%>).
- **Red flags found:** <None, or list each flag ID + plain-English explanation>.
- **Could not verify:** <List every unverified item explicitly, or "None">.

*(Repeat for each surviving top product.)*

## Buying Activity & Price Graphs

### Buying / Review Activity Over Time (<Product Name>)
<Mermaid xychart-beta + ASCII bar chart from scripts/graph_builder.py>
Source: [Product Reviews](<visited_url>)

### Price Comparison & History (<Product Name>)
<Mermaid xychart-beta + ASCII bar chart from scripts/graph_builder.py>
Sources: <Clickable links to each compared marketplace listing>

## Cheaper Well-Reviewed Alternatives

| Product | Marketplace | Price (Savings) | Trust Score | Verdict | Key Trade-off | Direct Link |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| <Cheaper Alternative> | <Marketplace> | <Price> (-<Savings>) | <Score>/100 | <Verdict> | <1-line spec/feature difference> | [View Listing](<visited_url>) |

*(If no cheaper alternative passed verification, state that honestly.)*

## Rejected Products (Do Not Buy)

| Product | Marketplace | Price | Exact Rejection Reason |
| :--- | :--- | :---: | :--- |
| <Product Name> | <Marketplace> | <Price> | **<Rule ID>:** <Plain-English reason observed on listing> |

*(If none were rejected, write: "No candidates triggered a hard reject rule.")*

## Final Recommendation & Safety Checklist
- **Best match for your needs:** <1–2 sentences matching the #1 pick (or a cheaper verified alternative) to the user's stated preferences>.
- **Safety checklist before buying:**
  - Pay **only** inside the official marketplace checkout (never via external UPI, WhatsApp, or bank transfer).
  - Confirm the **return/replacement window** on the checkout page and record an unboxing video for high-value items.
  - Keep the **GST/tax invoice** for manufacturer warranty claims.
```
