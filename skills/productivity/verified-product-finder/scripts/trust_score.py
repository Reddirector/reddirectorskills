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
from pathlib import Path
from typing import Any, Dict, List

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from graph_builder import build_all_graphs
from price_sanity import _parse_price, check_price_sanity
from review_stats import analyze_reviews


def _num(val: Any) -> float | None:
    """Return float if val is a real number (excluding bool), else None."""
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return None
    return float(val)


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

    dated_count = _num(review_findings.get("dated_review_count"))
    burst = _num(review_findings.get("burst_7d_max_share"))
    if burst is not None and burst > 0.30 and (dated_count is None or dated_count >= 10):
        score -= 10.0

    dup = _num(review_findings.get("duplicate_similarity_ratio"))
    if dup is not None and dup >= 0.25:
        score -= 10.0

    if review_findings.get("feature_consistency") is False:
        score -= 10.0

    return max(0.0, round(score, 2))


def score_verified_and_photos(review_findings: Dict[str, Any]) -> float:
    """Return the 0-20 verified-purchase and customer photo evidence score."""
    verified_pct = _num(review_findings.get("verified_purchase_pct"))
    if verified_pct is not None and verified_pct >= 0:
        verified_score = 12.0 * min(verified_pct / 80.0, 1.0)
    else:
        verified_score = 0.0

    count_val = _num(review_findings.get("photo_review_count")) or 0.0
    pct_val = _num(review_findings.get("photo_review_pct")) or 0.0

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

    age = _num(seller_findings.get("seller_age_days"))
    if age is not None:
        if age >= 365:
            score += 3.0
        elif age >= 90:
            score += 1.5

    rating_pct = _num(seller_findings.get("seller_rating_pct"))
    if rating_pct is not None:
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
    rating_count = _num(candidate.get("rating_count"))
    if rating_count is None or rating_count < 10:
        vol_score = 0.0
    elif rating_count >= 200:
        vol_score = 6.0
    elif rating_count >= 50:
        vol_score = 4.0
    else:
        vol_score = 2.0

    rating = _num(candidate.get("rating"))
    dist = review_findings.get("rating_distribution") or {}
    if isinstance(dist, dict) and dist:
        s5 = _num(dist.get("5") if "5" in dist else dist.get(5)) or 0.0
        s4 = _num(dist.get("4") if "4" in dist else dist.get(4)) or 0.0
        s3 = _num(dist.get("3") if "3" in dist else dist.get(3)) or 0.0
        s2 = _num(dist.get("2") if "2" in dist else dist.get(2)) or 0.0
        s1 = _num(dist.get("1") if "1" in dist else dist.get(1)) or 0.0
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

    high_low_vol = rating is not None and rating > 4.8 and (
        rating_count is None or rating_count < 100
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
    dev = _num(price_findings.get("deviation_pct"))
    if median is None or dev is None:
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
    ret_days = _num(seller_findings.get("return_window_days"))
    if ret_days is not None:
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


def evaluate_decisions(candidate: Dict[str, Any], trust_total: float) -> Dict[str, Any]:
    """Deterministically apply DECISIONS.md Hard Rejects, Flags, and Verdict Tiers."""
    review_findings = candidate.get("review_findings") or {}
    seller_findings = candidate.get("seller_findings") or {}
    price_findings = candidate.get("price_findings") or {}

    rating_count = _num(candidate.get("rating_count"))
    rating = _num(candidate.get("rating"))
    dev = _num(price_findings.get("deviation_pct"))
    dated_count = _num(review_findings.get("dated_review_count"))
    burst = _num(review_findings.get("burst_7d_max_share"))
    dup = _num(review_findings.get("duplicate_similarity_ratio"))
    ver_pct = _num(review_findings.get("verified_purchase_pct"))
    photo_cnt = _num(review_findings.get("photo_review_count"))
    seller_age = _num(seller_findings.get("seller_age_days"))
    auth = str(review_findings.get("authenticity", "insufficient data")).strip().lower()

    hard_rejects: List[str] = []
    if rating_count is not None and rating_count == 0:
        hard_rejects.append("HR-1: Zero reviews on listing.")
    if rating_count is not None and rating_count < 10 and dev is not None and dev < -40.0:
        hard_rejects.append("HR-2: Fewer than 10 reviews and price >40% below market median.")
    if burst is not None and burst > 0.50 and (dated_count is None or dated_count >= 10):
        hard_rejects.append("HR-3: Review burst (>50% of dated reviews within 7 days).")
    if seller_age is not None and seller_age < 90 and seller_findings.get("brand_authorized") is False:
        hard_rejects.append("HR-4: Seller newer than 90 days with no brand authorization.")
    ver_cnt = _num(review_findings.get("verified_review_count"))
    if (
        review_findings.get("stock_or_ai_only_images") is True
        and (photo_cnt is None or photo_cnt == 0)
        and ((ver_pct is not None and ver_pct < 20.0) or (ver_cnt is not None and ver_cnt < 5))
    ):
        hard_rejects.append("HR-5: Stock/AI-only images with 0 customer photos and weak verified-purchase proof.")
    if seller_findings.get("off_platform_payment_requested") is True:
        hard_rejects.append("HR-6: Off-platform payment requested.")
    if review_findings.get("spec_mismatch") is True:
        hard_rejects.append("HR-7: Spec contradiction between title, images, and description.")

    flags: List[Dict[str, str]] = []
    if rating is not None and rating > 4.8 and (rating_count is None or rating_count < 100):
        flags.append({"id": "FL-1", "severity": "Major", "reason": "Rating >4.8 with fewer than 100 reviews."})
    if dup is not None and dup >= 0.25:
        flags.append({"id": "FL-2", "severity": "Major", "reason": "Near-identical/templated review phrasing detected."})
    if review_findings.get("feature_consistency") is False:
        flags.append({"id": "FL-3", "severity": "Major", "reason": "Reviews mention a different product (possible listing hijacking)."})

    dist = review_findings.get("rating_distribution") or {}
    if isinstance(dist, dict) and dist:
        s5 = _num(dist.get("5") if "5" in dist else dist.get(5)) or 0.0
        s4 = _num(dist.get("4") if "4" in dist else dist.get(4)) or 0.0
        s3 = _num(dist.get("3") if "3" in dist else dist.get(3)) or 0.0
        s2 = _num(dist.get("2") if "2" in dist else dist.get(2)) or 0.0
        s1 = _num(dist.get("1") if "1" in dist else dist.get(1)) or 0.0
        tot = s5 + s4 + s3 + s2 + s1
        if tot > 0 and ((s5 + s1) / tot > 0.80) and ((s2 + s3 + s4) / tot < 0.15):
            flags.append({"id": "FL-4", "severity": "Moderate", "reason": "Polarized 5-star and 1-star split with few middle ratings."})

    if review_findings.get("variant_or_title_hijack") is True:
        flags.append({"id": "FL-5", "severity": "Major", "reason": "Recently changed title or merged unrelated variants."})
    if seller_findings.get("brand_official_only") is True:
        flags.append({"id": "FL-6", "severity": "Minor", "reason": "Only brand-official sources available."})
    if dev is not None and dev < -30.0 and not any(hr.startswith("HR-2") for hr in hard_rejects):
        flags.append({"id": "FL-7", "severity": "Moderate", "reason": "Price >30% below market median."})

    has_major = any(f["severity"] == "Major" for f in flags)
    if hard_rejects:
        verdict = "Do Not Buy"
    elif trust_total < 65.0 or auth == "insufficient data":
        verdict = "Unverified"
    elif trust_total < 80.0 or has_major or auth == "mixed":
        verdict = "Trusted with Caution"
    else:
        verdict = "Highly Trusted"

    return {"hard_rejects": hard_rejects, "flags": flags, "verdict": verdict}


def hydrate_candidate(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Optionally compute review_findings / price_findings from raw lists if not already present."""
    hydrated = dict(candidate)
    if "reviews" in hydrated and not hydrated.get("review_findings"):
        stats = analyze_reviews(hydrated["reviews"])
        stats["authenticity"] = hydrated.get("authenticity", "mixed")
        hydrated["review_findings"] = stats
    if "marketplace_prices" in hydrated and not hydrated.get("price_findings"):
        cand_price = _parse_price(hydrated.get("price")) or 0.0
        prices = [
            p
            for x in hydrated["marketplace_prices"]
            if (p := _parse_price(x["price"] if isinstance(x, dict) else x)) is not None
        ]
        ps = check_price_sanity(cand_price, prices)
        ps["compared_prices"] = hydrated["marketplace_prices"]
        hydrated["price_findings"] = ps
    return hydrated


def compute_trust_score(candidate: Dict[str, Any], with_graphs: bool = False) -> Dict[str, Any]:
    """Compute full Trust Score, breakdown, DECISIONS.md verdict, and optional graphs."""
    cand = hydrate_candidate(candidate)
    review_findings = cand.get("review_findings") or {}
    seller_findings = cand.get("seller_findings") or {}
    price_findings = cand.get("price_findings") or {}

    breakdown = {
        "review_authenticity": score_review_authenticity(review_findings),
        "verified_and_photos": score_verified_and_photos(review_findings),
        "seller_credibility": score_seller_credibility(seller_findings),
        "rating_volume_distribution": score_rating_volume_distribution(
            cand, review_findings
        ),
        "price_sanity": score_price_sanity(price_findings),
        "return_warranty": score_return_warranty(seller_findings),
    }
    total = round(sum(breakdown.values()), 1)
    decisions = evaluate_decisions(cand, total)
    out: Dict[str, Any] = {
        "total": total,
        "breakdown": breakdown,
        "hard_rejects": decisions["hard_rejects"],
        "flags": decisions["flags"],
        "verdict": decisions["verdict"],
    }
    if with_graphs:
        out["graphs"] = build_all_graphs(cand)
    return out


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
    assert res_strong["verdict"] == "Highly Trusted"

    # Small sample (<10 dated reviews) must not trigger burst penalty or HR-3
    small_sample = {
        "rating": 4.0,
        "rating_count": 500,
        "review_findings": {
            "authenticity": "likely genuine",
            "dated_review_count": 5,
            "burst_7d_max_share": 0.60,
            "verified_purchase_pct": 80.0,
            "photo_review_count": 5,
        },
        "seller_findings": {"brand_authorized": True, "fulfilment": "marketplace-fulfilled", "return_window_days": 10, "warranty_info": "1 Year Warranty"},
        "price_findings": {"market_median": 2000.0, "deviation_pct": 0.0},
    }
    res_small = compute_trust_score(small_sample)
    assert res_small["breakdown"]["review_authenticity"] == 35.0
    assert not any(hr.startswith("HR-3") for hr in res_small["hard_rejects"])

    # Mixed authenticity >=80 must cap at Trusted with Caution
    mixed_high = dict(strong)
    mixed_high["review_findings"] = dict(strong["review_findings"], authenticity="mixed")
    res_mixed = compute_trust_score(mixed_high)
    assert res_mixed["verdict"] == "Trusted with Caution"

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
    assert res_weak["verdict"] == "Do Not Buy"

    res_empty = compute_trust_score({"rating": True, "rating_count": False})
    assert res_empty["total"] == 18.0, f"Expected 18.0, got {res_empty['total']}"
    assert res_empty["verdict"] == "Unverified"

    # End-to-end hydration + graphs test
    raw_pipe = {
        "name": "Test Watch",
        "price": 1299.0,
        "currency": "INR",
        "rating": 4.0,
        "rating_count": 839,
        "authenticity": "mixed",
        "reviews": [
            {"date": "16 December 2026", "rating": 5, "verified": True, "has_photo": True, "text": "Great watch."},
            {"date": "15 December 2026", "rating": 4, "verified": True, "has_photo": False, "text": "Good value."},
        ],
        "marketplace_prices": [{"marketplace": "Amazon.in", "price": 1299.0}, {"marketplace": "Flipkart", "price": 1599.0}],
        "seller_findings": {"brand_authorized": True, "fulfilment": "marketplace-fulfilled", "return_window_days": 10, "warranty_info": "1 Year Warranty"},
    }
    res_pipe = compute_trust_score(raw_pipe, with_graphs=True)
    assert res_pipe["verdict"] == "Trusted with Caution"
    assert "xychart-beta" in res_pipe["graphs"]["price_chart"]["mermaid"]
    assert "xychart-beta" in res_pipe["graphs"]["buying_activity_chart"]["mermaid"]
    print("trust_score.py selftest passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute candidate Trust Score.")
    parser.add_argument("--input", "-i", help="Path to candidate JSON file (defaults to stdin).")
    parser.add_argument("--with-graphs", action="store_true", help="Include buying & price graphs in output.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        return 0

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    candidate = json.loads(raw)
    result = compute_trust_score(candidate, with_graphs=args.with_graphs)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
