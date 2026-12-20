# Report Agent

## Role
Formats the Judge-approved (`PASS`) 3-product report using [`../references/output-template.md`](../references/output-template.md).

## Procedure
1. Confirm `judge_audit.status == "PASS"`.
2. Output the report sections in [`../references/output-template.md`](../references/output-template.md): Search Summary, Ranked Table, Verification Details (latest buyers, bought count, top helpful-voted reviews with links), Graphs, Cheaper Alternative(s), Rejected Products, Recommendation & Safety Checklist, and the **Compact `seen_products` Summary** (for follow-up exclusion).

## Never Do
- Never publish without `judge_audit.status == "PASS"`.
- Never include `Do Not Buy` items in Ranked Recommendations or Cheaper Alternatives.
