#!/usr/bin/env python3
"""Check price sanity against a list of trusted marketplace prices.

Input JSON format:
{
  "candidate_price": 1499.0,
  "marketplace_prices": [
    {"marketplace": "Amazon.in", "price": 1499.0},
    {"marketplace": "Flipkart", "price": 2499.0},
    {"marketplace": "Croma", "price": 2599.0}
  ]
}
Or a bare list of numeric prices (the first price is treated as candidate_price unless --candidate-price is passed).
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from typing import Any, Dict, List


def _parse_price(val: Any) -> float | None:
    """Parse numeric or formatted currency string (e.g. '₹2,199') into positive float."""
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val) if val > 0 else None
    if isinstance(val, str):
        cleaned = re.sub(r"[^\d.]", "", val.replace(",", ""))
        if not cleaned:
            return None
        try:
            num = float(cleaned)
            return num if num > 0 else None
        except ValueError:
            return None
    return None


def check_price_sanity(
    candidate_price: float,
    prices: List[float],
    threshold_pct: float = -30.0,
) -> Dict[str, Any]:
    """Compute market median, percentage deviation, and too-good-to-be-true flag."""
    valid_prices = [p for p in (_parse_price(x) for x in prices) if p is not None]
    cand_val = _parse_price(candidate_price)
    if not valid_prices or cand_val is None:
        return {
            "candidate_price": candidate_price,
            "market_median": None,
            "deviation_pct": None,
            "too_good_to_be_true": False,
            "hard_reject_price_threshold": False,
            "sample_count": 0,
        }

    median_price = float(statistics.median(valid_prices))
    deviation_pct = ((cand_val - median_price) / median_price) * 100.0
    return {
        "candidate_price": round(cand_val, 2),
        "market_median": round(median_price, 2),
        "deviation_pct": round(deviation_pct, 2),
        "too_good_to_be_true": deviation_pct < threshold_pct,
        "hard_reject_price_threshold": deviation_pct < -40.0,
        "sample_count": len(valid_prices),
    }


def _extract_prices(payload: Any, override_candidate: float | None) -> tuple[float, List[float]]:
    if isinstance(payload, dict):
        cand = override_candidate if override_candidate is not None else (_parse_price(payload.get("candidate_price")) or 0.0)
        items = payload.get("marketplace_prices", [])
        prices = [p for x in items if (p := _parse_price(x["price"] if isinstance(x, dict) else x)) is not None]
        return cand, prices
    if isinstance(payload, list):
        prices = [p for x in payload if (p := _parse_price(x["price"] if isinstance(x, dict) else x)) is not None]
        if not prices and override_candidate is None:
            return 0.0, []
        cand = override_candidate if override_candidate is not None else prices[0]
        return cand, prices
    raise ValueError("Input JSON must be an object or list.")


def _selftest() -> None:
    """Run built-in unit tests."""
    normal = check_price_sanity(2499.0, [2499.0, 2599.0, 2699.0])
    assert normal["market_median"] == 2599.0
    assert normal["too_good_to_be_true"] is False

    suspicious = check_price_sanity(1200.0, [1200.0, 2499.0, 2599.0])
    assert suspicious["market_median"] == 2499.0
    assert suspicious["too_good_to_be_true"] is True
    assert suspicious["hard_reject_price_threshold"] is True

    assert check_price_sanity(0.0, [])["market_median"] is None
    assert _extract_prices([], None) == (0.0, [])
    assert _extract_prices({"candidate_price": "₹2,199", "marketplace_prices": [{"price": "₹2,299"}]}, None) == (2199.0, [2299.0])
    print("price_sanity.py selftest passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check cross-marketplace price sanity.")
    parser.add_argument("--input", "-i", help="Path to JSON input (defaults to stdin).")
    parser.add_argument("--candidate-price", type=float, help="Override candidate price.")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        return 0

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    payload = json.loads(raw)
    cand, prices = _extract_prices(payload, args.candidate_price)
    print(json.dumps(check_price_sanity(cand, prices), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
