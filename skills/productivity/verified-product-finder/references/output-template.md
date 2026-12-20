# Final Report Template (`output-template.md`)

```markdown
## Search Summary
Verified <N ≤ 3> products across <marketplaces> for <product type>. Filters: <country, budget, min_star_rating, must-haves>. Excluded from prior runs: <none | count>.
**Judge Cross-Verification:** `PASS` (<count> benchmarks verified).

## Ranked Recommendations
| Rank | Product | Marketplace | Price | Trust Score | Verdict | Direct Link |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| 1 | <Product> | <Marketplace> | <Price> | <Score>/100 | <Verdict> | [View Listing](<url>) |

## Verification Details (3 Products)
### 1. <Product> — <Verdict> (<Score>/100)
- **Purchase volume & latest buyers:** <bought_count_label>. Latest buyers: <Buyer (date, rating, variant)>.
- **Why it is trusted:** <verified %> verified, <photo count> photo reviews, authenticity **<tier>**.
- **Top helpful-voted reviews:**
  - **Positive (<votes> helpful, <rating>★, <date>):** <Summary> — *<Reviewer>* ([Read](<review_url>))
  - **Negative/Mixed (<votes> helpful, <rating>★, <date>):** <Summary> — *<Reviewer>* ([Read](<review_url>))
- **Praises / Complaints:** <Top 3 praises> | <Top 3 complaints>
- **Seller & Price:** <Seller, fulfilment, auth, return/warranty> | <Price vs median>
- **Red flags / Could not verify:** <Flags> | <Unverified items>

## Buying Activity & Price Graphs
<Mermaid xychart-beta + ASCII bar charts from scripts/graph_builder.py with source links>

## Cheaper Well-Reviewed Alternatives
| Product | Marketplace | Price (Savings) | Trust Score | Verdict | Key Trade-off | Direct Link |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |

## Rejected Products (`Do Not Buy`)
| Product | Marketplace | Price | Exact Rejection Reason |
| :--- | :--- | :---: | :--- |

## Recommendation & Safety Checklist
- **Best pick:** <1–2 sentences>
- **Safety:** Pay inside marketplace checkout; verify return/replacement window; keep GST invoice.

## Seen Products (Excluded on Next Run)
- `<Name>` | `<URL>` | `<Verdict>`
```
