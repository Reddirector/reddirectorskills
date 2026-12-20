#!/usr/bin/env python3
"""Compute review statistics and fake-review signals from a list of review objects.

Each review object supports:
- ``date`` (str, ISO ``YYYY-MM-DD``)
- ``rating`` (int/float, 1..5)
- ``verified`` (bool)
- ``has_photo`` (bool)
- ``text`` (str)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from typing import Any, Dict, List


def _parse_date(date_str: Any) -> datetime | None:
    if not isinstance(date_str, str) or not date_str.strip():
        return None
    m = re.search(
        r"(\d{4}[-/]\d{2}[-/]\d{2}|\d{2}-\d{2}-\d{4}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
        date_str.strip(),
    )
    if not m:
        return None
    s = m.group(1)
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def compute_burst_7d_max_share(dates: List[datetime]) -> float:
    """Return the maximum fraction of dated reviews falling in any 7-day window."""
    if not dates:
        return 0.0
    sorted_dates = sorted(dates)
    max_count = 0
    left = 0
    for right, d_right in enumerate(sorted_dates):
        while d_right - sorted_dates[left] > timedelta(days=6):
            left += 1
        max_count = max(max_count, right - left + 1)
    return round(max_count / len(sorted_dates), 4)


def compute_duplicate_similarity_ratio(texts: List[str], threshold: float = 0.80) -> float:
    """Return the fraction of non-empty reviews that are near-duplicates of another review."""
    cleaned = [" ".join(t.lower().split()) for t in texts if isinstance(t, str) and t.strip()]
    n = len(cleaned)
    if n < 2:
        return 0.0
    matched_indices = set()
    for i in range(n):
        for j in range(i + 1, n):
            if SequenceMatcher(None, cleaned[i], cleaned[j]).ratio() >= threshold:
                matched_indices.add(i)
                matched_indices.add(j)
    return round(len(matched_indices) / n, 4)


def analyze_reviews(reviews: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute aggregate review metrics from a list of review dicts."""
    total = len(reviews)
    if total == 0:
        return {
            "total_sampled": 0,
            "dated_review_count": 0,
            "verified_purchase_pct": 0.0,
            "photo_review_pct": 0.0,
            "photo_review_count": 0,
            "avg_review_length_chars": 0.0,
            "rating_distribution": {"5": 0.0, "4": 0.0, "3": 0.0, "2": 0.0, "1": 0.0},
            "burst_7d_max_share": 0.0,
            "duplicate_similarity_ratio": 0.0,
            "activity_series": [],
        }

    verified_count = sum(1 for r in reviews if r.get("verified") is True)
    photo_count = sum(1 for r in reviews if r.get("has_photo") is True)
    texts = [str(r.get("text") or "") for r in reviews]
    avg_len = sum(len(t.strip()) for t in texts) / total

    star_counts: Counter[str] = Counter()
    for r in reviews:
        rating = r.get("rating")
        if not isinstance(rating, bool) and isinstance(rating, (int, float)) and 1 <= int(round(rating)) <= 5:
            star_counts[str(int(round(rating)))] += 1

    rated_total = sum(star_counts.values()) or total
    rating_dist = {
        str(s): round((star_counts.get(str(s), 0) / rated_total) * 100, 1)
        for s in (5, 4, 3, 2, 1)
    }

    parsed_dates = []
    monthly: Dict[str, Dict[str, int]] = {}
    for r in reviews:
        d = _parse_date(r.get("date"))
        if d is not None:
            parsed_dates.append(d)
            key = d.strftime("%Y-%m")
            bucket = monthly.setdefault(key, {"review_count": 0, "verified_count": 0})
            bucket["review_count"] += 1
            if r.get("verified") is True:
                bucket["verified_count"] += 1

    activity_series = [
        {"period": k, "review_count": monthly[k]["review_count"], "verified_count": monthly[k]["verified_count"]}
        for k in sorted(monthly)
    ]
    burst_share = compute_burst_7d_max_share(parsed_dates)
    dup_ratio = compute_duplicate_similarity_ratio(texts)

    return {
        "total_sampled": total,
        "dated_review_count": len(parsed_dates),
        "verified_purchase_pct": round((verified_count / total) * 100, 1),
        "photo_review_pct": round((photo_count / total) * 100, 1),
        "photo_review_count": photo_count,
        "avg_review_length_chars": round(avg_len, 1),
        "rating_distribution": rating_dist,
        "burst_7d_max_share": burst_share,
        "duplicate_similarity_ratio": dup_ratio,
        "activity_series": activity_series,
    }


def _selftest() -> None:
    """Run built-in unit tests."""
    sample = [
        {"date": "2026-10-01", "rating": 5, "verified": True, "has_photo": True, "text": "Great battery life and fast charging."},
        {"date": "2026-10-02", "rating": 5, "verified": False, "has_photo": False, "text": "Best product ever, nice quality and fast delivery!"},
        {"date": "2026-10-03", "rating": 5, "verified": False, "has_photo": False, "text": "Best product ever, nice quality and fast delivery."},
        {"date": "2026-11-15", "rating": 3, "verified": True, "has_photo": False, "text": "Works fine but gets slightly warm during gaming."},
        {"date": "Reviewed in India on 4 December 2026", "rating": True, "verified": True, "has_photo": False, "text": "Works fine."},
    ]
    res = analyze_reviews(sample)
    assert res["total_sampled"] == 5
    assert res["dated_review_count"] == 5
    assert res["verified_purchase_pct"] == 60.0
    assert res["photo_review_count"] == 1
    assert res["burst_7d_max_share"] == 0.6, f"Expected 0.6, got {res['burst_7d_max_share']}"
    assert res["duplicate_similarity_ratio"] == 0.4, f"Expected 0.4, got {res['duplicate_similarity_ratio']}"
    assert len(res["activity_series"]) == 3
    assert analyze_reviews([])["activity_series"] == []
    print("review_stats.py selftest passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze sampled product reviews.")
    parser.add_argument("--input", "-i", help="Path to JSON list of reviews (defaults to stdin).")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        return 0

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    reviews = json.loads(raw)
    if not isinstance(reviews, list):
        raise ValueError("Input JSON must be a list of review objects.")
    print(json.dumps(analyze_reviews(reviews), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
