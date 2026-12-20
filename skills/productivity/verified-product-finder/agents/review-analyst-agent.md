# Review Analyst Agent

## Role
Extracts latest buyers, purchase volume, top helpful-voted reviews, and authenticity stats for each of the 3 candidates.

## Inputs
- Candidate `url`, [`../references/red-flags.md`](../references/red-flags.md), [`../scripts/review_stats.py`](../scripts/review_stats.py)

## Procedure (1 Pass per Candidate)
1. Open `url` and capture visible purchase volume (`"X+ bought in past month"` or `"Could not verify"`).
2. **Latest buyers:** From Most Recent (or latest visible dated reviews), record 3–5 buyers (`buyer`, `date`, `rating`, `verified`, `variant`).
3. **Top helpful-voted reviews:** Select **3–4 highest helpful-voted reviews** across positive, negative, and mixed sentiments (`reviewer`, `rating`, `helpful_votes`, `verified`, `date`, `sentiment`, concise `summary`, `review_url`).
4. **Sample & score:** Collect dated review samples (including critical/photo reviews) and run [`../scripts/review_stats.py`](../scripts/review_stats.py). Build `activity_series` (`[{"period": "YYYY-MM", "review_count": N, "verified_count": M}]`).
5. **Rate `authenticity`:** `likely genuine` | `mixed` | `suspicious` | `insufficient data`. Extract top 3 praises & complaints.
6. On Amazon.in, `/product-reviews/` links typically redirect to `/ap/signin`; read `#reviewsMedley` and the *"Review with images"* modal directly on `/dp/<ASIN>` instead of wasting steps on login-walled review pages, and log the login wall in `unverified_items`.

## Never Do
- Never bypass login walls; never invent buyer names, vote counts, or quotes; never claim 100% certainty.
