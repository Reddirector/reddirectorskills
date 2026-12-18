# Red Flags Catalog (`red-flags.md`)

Use this catalog during Review Analysis, Seller Verification, and Price Checking. Cross-reference findings against [`../DECISIONS.md`](../DECISIONS.md).

## 1. Fake Review Patterns

| Pattern | How to Detect | Severity | Maps To |
| :--- | :--- | :--- | :--- |
| **Generic praise** | Reviews say only "nice", "good product", "best", "value for money" with zero mention of actual specs or usage. | Moderate | Lowers authenticity to `mixed` / `suspicious` |
| **Review burst** | >50% of dated reviews posted within a single 7-day window (check via `review_stats.py`). | Critical | **HR-3 (Hard Reject)** |
| **Duplicate / templated phrasing** | Multiple reviews share near-identical sentences or structure (`duplicate_similarity_ratio >= 0.25`). | Major | **FL-2 (Flag)** |
| **Single-review accounts** | Clicking 5★ reviewers shows accounts with only 1 review ever, or 10+ 5★ reviews posted on the same day for unrelated items. | Major | Lowers authenticity to `suspicious` |
| **Listing / variant hijacking** | Reviews mention a completely different product (e.g., phone case reviews on a power bank listing). | Major | **FL-3 (Flag)** |
| **Polarized 5★ / 1★ split** | >80% of ratings are 5★ + 1★ while 2★+3★+4★ combined are <15% (incentivized 5★s masking real 1★ defects). | Moderate | **FL-4 (Flag)** |
| **Suspiciously perfect on low volume** | Rating >4.8 with fewer than 100 total ratings. | Major | **FL-1 (Flag)** |

## 2. Fake Listing & Imagery Patterns

| Pattern | How to Detect | Severity | Maps To |
| :--- | :--- | :--- | :--- |
| **Stock / AI-only imagery + weak proof** | Listing uses only rendered/AI-looking images (warped text, glossy fake hands, inconsistent ports), 0 customer photos, and <20% (or <5) verified purchases. | Critical | **HR-5 (Hard Reject)** |
| **Reverse-image mismatch** | Product image appears on unrelated cheap OEM/wholesale listings under different brand names with identical photos. | Major | Note in `detected_patterns` & verify brand |
| **Mismatched specs** | Title claims "20000mAh" or "100W" while description, spec table, or customer photos show "10000mAh" or "20W". | Critical | **HR-7 (Hard Reject)** |
| **Copycat brand names** | Slight misspellings or lookalike names (e.g., "Samsang", "Sonny", "AnkerProMax") trying to mimic established brands. | Major | Verify brand authorization (`HR-4` if new seller) |
| **Unrealistic specs** | Physically implausible claims for the size/price (e.g., "50000mAh pocket-sized power bank for ₹499"). | Major | Flag or `HR-7` if contradicted |
| **Recently changed title / variant merge** | Q&A or older reviews refer to an older model or unrelated item merged into the same ASIN/listing ID. | Major | **FL-5 (Flag)** |

## 3. Fake Seller & Payment Scam Patterns

| Pattern | How to Detect | Severity | Maps To |
| :--- | :--- | :--- | :--- |
| **Off-platform payment request** | Seller bio, listing image, or Q&A asks buyers to pay via external UPI ID, WhatsApp number, or direct bank transfer for a "discount". | Critical | **HR-6 (Hard Reject)** |
| **New unauthorized seller** | Seller account <90 days old with no brand authorization badge. | Critical | **HR-4 (Hard Reject)** |
| **Urgency / countdown pressure** | Fake "Only 1 left — offer ends in 02:00!" timers combined with unknown seller or off-platform links. | Moderate | Flag & treat with high caution |
| **Too-good-to-be-true price** | Price >30% below market median (`FL-7`), or >40% below median with <10 reviews (`HR-2`). | Moderate / Critical | **FL-7** or **HR-2** |
