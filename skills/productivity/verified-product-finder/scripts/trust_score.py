#!/usr/bin/env python3
"""Compute the 0-100 Trust Score and per-component breakdown for a candidate record.

Implements the exact weights and formulas defined in ``references/scoring.md``:
- Review authenticity: 35
- Verified-purchase and photo evidence: 20
- Seller credibility: 15
- Rating volume and distribution: 10
- Price sanity: 10
- Return / warranty policy: 10
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict


def score_review_authenticity(review_findings: Dict[str, Any]) -> float:
    """Return the 0-35 review authenticity component score."""
    auth_map = {
        "likely genuine": 35.0,
        "mixed": 20.0,
        "insufficient data": 10.0,
        "suspicious": 0.0,
    }
    auth = str(review_findings.get("authenticity", "insufficient data")).strip().lower()
    score = auth_map.get(auth, 10.0)

    burst = review_findings.get("burst_7d_max_share")
    if isinstance(burst, (int, float)) and burst > 0.30:
        score -= 10.0

    dup = review_findings.get("duplicate_similarity_ratio")
    if isinstance(dup, (int, float)) and dup >= 0.25:
        score -= 10.0

    if review_findings.get("feature_consistency") is False:
        score -= 10.0

    return max(0.0, round(score, 2))


def score_verified_and_photos(review_findings: Dict[str, Any]) -> float:
    """Return the 0-20 verified-purchase and customer photo evidence score."""
    verified_pct = review_findings.get("verified_purchase_pct")
    if isinstance(verified_pct, (int, float)) and verified_pct >= 0:
        verified_score = 12.0 * min(verified_pct / 80.0, 1.0)
    else:
        verified_score = 0.0

    photo_count = review_findings.get("photo_review_count")
    photo_pct = review_findings.get("photo_review_pct")
    count_val = photo_count if isinstance(photo_count, (int, float)) else 0
    pct_val = photo_pct if isinstance(photo_pct, (int, float)) else 0.0

    if count_val >= 10 or pct_val >= 10.0:
        photo_score = 8.0
    elif count_val >= 3:
        photo_score = 5.0
    elif count_val >= 1:
        photo_score = 2.0
    else:
        photo_score = 0.0

    return round(verified_score + photo_score, 2)


def score_seller_credibility(seller_findings: Dict[str, Any]) -> float:
    """Return the 0-15 seller credibility score."""
    score = 0.0
    if seller_findings.get("brand_authorized") is True:
        score += 6.0

    fulfilment = str(seller_findings.get("fulfilment", "")).strip().lower()
    if fulfilment == "marketplace-fulfilled":
        score += 4.0

    age = seller_findings.get("seller_age_days")
    if isinstance(age, (int, float)):
        if age >= 365:
            score += 3.0
        elif age >= 90:
            score += 1.5

    rating_pct = seller_findings.get("seller_rating_pct")
    if isinstance(rating_pct, (int, float)):
        if rating_pct >= 90.0:
            score += 2.0
        elif rating_pct >= 80.0:
            score += 1.0

    if seller_findings.get("scam_reports_found") is True:
        score -= 10.0

    return max(0.0, round(score, 2))


def score_rating_volume_distribution(
    candidate: Dict[str, Any], review_findings: Dict[str, Any]
) -> float:
    """Return the 0-10 rating volume and distribution health score."""
    rating_count = candidate.get("rating_count")
    if not isinstance(rating_count, (int, float)) or rating_count < 10:
        vol_score = 0.0
    elif rating_count >= 200:
        vol_score = 6.0
    elif rating_count >= 50:
        vol_score = 4.0
    else:
        vol_score = 2.0

    rating = candidate.get("rating")
    dist = review_findings.get("rating_distribution") or {}
    if isinstance(dist, dict) and dist:
        s5 = float(dist.get("5", 0) or 0)
        s4 = float(dist.get("4", 0) or 0)
        s3 = float(dist.get("3", 0) or 0)
        s2 = float(dist.get("2", 0) or 0)
        s1 = float(dist.get("1", 0) or 0)
        total = s5 + s4 + s3 + s2 + s1
        if total > 0:
            polarized = ((s5 + s1) / total > 0.80) and ((s2 + s3 + s4) / total < 0.15)
            middle_healthy = (s2 + s3 + s4) / total >= 0.15
        else:
            polarized = False
            middle_healthy = False
    else:
        polarized = False
        middle_healthy = False

    high_low_vol = isinstance(rating, (int, float)) and rating > 4.8 and (
        not isinstance(rating_count, (int, float)) or rating_count < 100
    )

    if polarized or high_low_vol:
        dist_score = 0.0
    elif middle_healthy:
        dist_score = 4.0
    else:
        dist_score = 2.0

    return round(vol_score + dist_score, 2)


def score_price_sanity(price_findings: Dict[str, Any]) -> float:
    """Return the 0-10 price sanity score."""
    median = price_findings.get("market_median")
    dev = price_findings.get("deviation_pct")
    if median is None or not isinstance(dev, (int, float)):
        return 6.0
    if -20.0 <= dev <= 15.0:
        return 10.0
    if (-30.0 <= dev < -20.0) or (15.0 < dev <= 30.0):
        return 7.0
    if dev < -30.0:
        return 2.0
    return 4.0


def score_return_warranty(seller_findings: Dict[str, Any]) -> float:
    """Return the 0-10 return and warranty policy score."""
    ret_days = seller_findings.get("return_window_days")
    if isinstance(ret_days, (int, float)):
        if ret_days >= 7:
            ret_score = 5.0
        elif ret_days > 0:
            ret_score = 2.0
        else:
            ret_score = 0.0
    else:
        ret_score = 0.0

    warranty = str(seller_findings.get("warranty_info") or "").strip().lower()
    if not warranty or warranty in {"none", "no warranty", "could not verify"}:
        war_score = 0.0
    elif "manufacturer" in warranty or "brand" in warranty or "year" in warranty:
        war_score = 5.0
    else:
        war_score = 2.0

    return round(ret_score + war_score, 2)


def compute_trust_score(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Compute full Trust Score and breakdown from a candidate JSON record."""
    review_findings = candidate.get("review_findings") or {}
    seller_findings = candidate.get("seller_findings") or {}
    price_findings = candidate.get("price_findings") or {}

    breakdown = {
        "review_authenticity": score_review_authenticity(review_findings),
        "verified_and_photos": score_verified_and_photos(review_findings),
        "seller_credibility": score_seller_credibility(seller_findings),
        "rating_volume_distribution": score_rating_volume_distribution(
            candidate, review_findings
        ),
        "price_sanity": score_price_sanity(price_findings),
        "return_warranty": score_return_warranty(seller_findings),
    }
    total = round(sum(breakdown.values()), 1)
    return {"total": total, "breakdown": breakdown}


def _selftest() -> None:
    """Run built-in unit tests."""
    strong = {
        "rating": 4.3,
        "rating_count": 1240,
        "review_findings": {
            "authenticity": "likely genuine",
            "verified_purchase_pct": 82.0,
            "photo_review_pct": 14.5,
            "photo_review_count": 18,
            "rating_distribution": {"5": 62, "4": 20, "3": 8, "2": 4, "1": 6},
            "burst_7d_max_share": 0.12,
            "duplicate_similarity_ratio": 0.04,
            "feature_consistency": True,
        },
        "seller_findings": {
            "brand_authorized": True,
            "fulfilment": "marketplace-fulfilled",
            "seller_age_days": 1825,
            "seller_rating_pct": 94.0,
            "scam_reports_found": False,
            "return_window_days": 7,
            "warranty_info": "1 year manufacturer warranty",
        },
        "price_findings": {"market_median": 2549.0, "deviation_pct": -1.96},
    }
    res_strong = compute_trust_score(strong)
    assert res_strong["total"] == 100.0, f"Expected 100.0, got {res_strong['total']}"

    weak = {
        "rating": 4.9,
        "rating_count": 15,
        "review_findings": {
            "authenticity": "suspicious",
            "verified_purchase_pct": 10.0,
            "photo_review_count": 0,
            "rating_distribution": {"5": 90, "4": 0, "3": 0, "2": 0, "1": 10},
            "burst_7d_max_share": 0.75,
            "duplicate_similarity_ratio": 0.50,
            "feature_consistency": False,
        },
        "seller_findings": {
            "brand_authorized": False,
            "fulfilment": "self-shipped",
            "seller_age_days": 30,
            "seller_rating_pct": 70.0,
            "scam_reports_found": True,
            "return_window_days": 0,
            "warranty_info": "None",
        },
        "price_findings": {"market_median": 2000.0, "deviation_pct": -45.0},
    }
    res_weak = compute_trust_score(weak)
    assert res_weak["total"] < 10.0, f"Expected <10.0, got {res_weak['total']}"
    print("trust_score.py selftest passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute candidate Trust Score.")
    parser.add_argument("--input", "-i", help="Path to candidate JSON file (defaults to stdin).")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        return 0

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    candidate = json.loads(raw)
    result = compute_trust_score(candidate)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
