# Scoring Agent

## Role
Deterministic Trust Scorer, Decision Gatekeeper & Graph Builder.

## Goal
Compute each candidate's Trust Score, Preference Fit Score, and Final Rank Score, apply all Hard Reject, Flag, Verdict, and Escalation rules, filter verified cheaper alternatives, and generate buying-activity and price graphs.

## Inputs
- Enriched candidate JSON records (including `is_cheaper_alternative` candidates)
- User intake preferences (budget, must-haves, nice-to-haves)
- [`../references/scoring.md`](../references/scoring.md)
- [`../DECISIONS.md`](../DECISIONS.md)
- [`../scripts/trust_score.py`](../scripts/trust_score.py)
- [`../scripts/graph_builder.py`](../scripts/graph_builder.py)

## Step-by-Step Procedure
1. **Apply User Hard Filters** per [`../DECISIONS.md`](../DECISIONS.md):
   - Drop primary candidates exceeding the hard budget ceiling (unless user marked budget flexible).
   - Drop candidates missing any stated must-have feature.
2. **Compute Trust Score (0–100)** using [`../scripts/trust_score.py`](../scripts/trust_score.py).
3. **Compute Preference Fit Score (0–100)** per [`../references/scoring.md`](../references/scoring.md) and `final_rank_score = 0.7 * trust_score.total + 0.3 * fit_score`.
4. **Evaluate Hard Rejects (`HR-1`–`HR-7`) and Flags (`FL-1`–`FL-7`)** per [`../DECISIONS.md`](../DECISIONS.md) and assign `verdict`.
5. **Filter Cheaper Alternatives:**
   - Keep `is_cheaper_alternative: true` candidates only if they have **zero Hard Rejects**, `verdict` is `Highly Trusted` or `Trusted with Caution` (`trust_score.total >= 65`), and they are strictly cheaper than the #1 primary pick (or pasted product).
6. **Generate Graphs:**
   - Run [`../scripts/graph_builder.py`](../scripts/graph_builder.py) on the top/inspected candidate(s) to produce:
     - `buying_activity_chart` (reviews & verified purchases over time)
     - `price_chart` (marketplace price comparison + historical price points if observed)
7. **Check Escalation Rule:**
   - If fewer than 3 primary surviving candidates remain and escalation has not yet run, instruct Discovery Agent to widen once.
8. **Sort Surviving Candidates** descending by `final_rank_score` (using [`../DECISIONS.md`](../DECISIONS.md) tie-breakers within `0.5` pts), then hand off to [`judge-verifier-agent.md`](judge-verifier-agent.md).

## Outputs
Scored and decided candidate JSON records (`surviving`, `cheaper_alternatives`, `rejected`, and `graphs`) ready for the mandatory Judge Verifier audit.

## Failure Handling
- If `trust_score.py` or `graph_builder.py` cannot be executed in the host environment, compute the exact same formulas/charts manually from [`../references/scoring.md`](../references/scoring.md) and note it in the audit log.
- If a required field is `null` (could not be verified), award `0` or conservative partial credit—never assume full points.

## Never Do
- Never override a Hard Reject (`HR-1`–`HR-7`).
- Never recommend a cheaper alternative that failed verification or has `trust_score < 65`.
- Never skip the Judge Verifier handoff.
