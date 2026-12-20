#!/usr/bin/env python3
"""Generate Mermaid xychart-beta and ASCII bar graphs for buying activity and prices.

Uses Python 3 standard library only. Accepts a candidate JSON record (or a payload
containing ``activity_series``, ``compared_prices``, and ``price_history_points``)
and outputs clean Markdown-ready Mermaid + ASCII charts.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List


def _ascii_bar(value: float, max_val: float, width: int = 24) -> str:
    if max_val <= 0 or value <= 0:
        return ""
    filled = max(1, int(round((value / max_val) * width)))
    return "#" * filled


def build_buying_activity_chart(
    product_name: str, activity_series: List[Dict[str, Any]]
) -> Dict[str, str]:
    """Build Mermaid and ASCII charts for review/buying activity over time."""
    if not activity_series:
        msg = "Could not verify time-series buying/review activity (insufficient dated data)."
        return {"mermaid": "", "ascii": msg}

    periods = [str(item.get("period", "?")) for item in activity_series]
    totals = [int(item.get("review_count", 0) or 0) for item in activity_series]
    verified = [int(item.get("verified_count", 0) or 0) for item in activity_series]
    max_val = max(totals) if totals else 1

    x_labels = ", ".join(f'"{p}"' for p in periods)
    total_vals = ", ".join(str(v) for v in totals)
    ver_vals = ", ".join(str(v) for v in verified)
    y_max = max(5, int(max_val * 1.2) + 1)

    safe_name = product_name[:48].replace('"', "'")
    mermaid = "\n".join(
        [
            "```mermaid",
            "xychart-beta",
            f'    title "Buying & Review Activity: {safe_name}"',
            f"    x-axis [{x_labels}]",
            f'    y-axis "Reviews / Verified Buys" 0 --> {y_max}',
            f"    bar [{total_vals}]",
            f"    line [{ver_vals}]",
            "```",
        ]
    )

    lines = ["Period     | Total | Verified | Chart", "-----------+-------+----------+--------------------------"]
    for p, t, v in zip(periods, totals, verified):
        bar = _ascii_bar(t, max_val)
        lines.append(f"{p:<10} | {t:>5} | {v:>8} | {bar}")
    ascii_chart = "```text\n" + "\n".join(lines) + "\n```"

    return {"mermaid": mermaid, "ascii": ascii_chart}


def build_price_chart(
    product_name: str,
    currency: str,
    compared_prices: List[Dict[str, Any]],
    price_history_points: List[Dict[str, Any]] | None = None,
) -> Dict[str, str]:
    """Build Mermaid and ASCII charts for cross-marketplace prices and price history."""
    price_history_points = price_history_points or []
    sections_mermaid: List[str] = []
    sections_ascii: List[str] = []

    if compared_prices:
        valid_cmp = [
            (str(item.get("marketplace", "?")), float(item.get("price", 0) or 0))
            for item in compared_prices
            if isinstance(item.get("price"), (int, float)) and not isinstance(item.get("price"), bool) and item.get("price") > 0
        ]
        if valid_cmp:
            labels = [lbl for lbl, _ in valid_cmp]
            prices = [p for _, p in valid_cmp]
            max_p = max(prices)
            y_max = int(max_p * 1.15) + 1
            x_labels = ", ".join(f'"{lbl}"' for lbl in labels)
            p_vals = ", ".join(f"{p:.0f}" if p.is_integer() else f"{p:.2f}" for p in prices)

            safe_name = " ".join(product_name[:40].replace('"', "'").split())
            sections_mermaid.append(
                "\n".join(
                    [
                        "```mermaid",
                        "xychart-beta",
                        f'    title "Marketplace Prices ({currency}): {safe_name}"',
                        f"    x-axis [{x_labels}]",
                        f'    y-axis "Price ({currency})" 0 --> {y_max}',
                        f"    bar [{p_vals}]",
                        "```",
                    ]
                )
            )

            lines = [
                f"Marketplace      | Price ({currency}) | Chart",
                "-----------------+-------------+--------------------------",
            ]
            for lbl, p in zip(labels, prices):
                bar = _ascii_bar(p, max_p)
                lines.append(f"{lbl:<16} | {p:>11.2f} | {bar}")
            sections_ascii.append("```text\n" + "\n".join(lines) + "\n```")

    if price_history_points:
        valid_hist = [
            (str(pt.get("date", "?")), float(pt.get("price", 0) or 0))
            for pt in price_history_points
            if isinstance(pt.get("price"), (int, float)) and not isinstance(pt.get("price"), bool) and pt.get("price") > 0
        ]
        if valid_hist:
            dates = [d for d, _ in valid_hist]
            h_prices = [p for _, p in valid_hist]
            max_hp = max(h_prices)
            y_max_h = int(max_hp * 1.15) + 1
            x_dates = ", ".join(f'"{d}"' for d in dates)
            hp_vals = ", ".join(f"{p:.0f}" if p.is_integer() else f"{p:.2f}" for p in h_prices)

            safe_name_h = " ".join(product_name[:38].replace('"', "'").split())
            sections_mermaid.append(
                "\n".join(
                    [
                        "```mermaid",
                        "xychart-beta",
                        f'    title "Observed Price History ({currency}): {safe_name_h}"',
                        f"    x-axis [{x_dates}]",
                        f'    y-axis "Price ({currency})" 0 --> {y_max_h}',
                        f"    line [{hp_vals}]",
                        "```",
                    ]
                )
            )

            h_lines = [
                f"Date       | Price ({currency}) | Trend",
                "-----------+-------------+--------------------------",
            ]
            for d, p in zip(dates, h_prices):
                bar = _ascii_bar(p, max_hp)
                h_lines.append(f"{d:<10} | {p:>11.2f} | {bar}")
            sections_ascii.append("```text\n" + "\n".join(h_lines) + "\n```")

    if not sections_mermaid:
        msg = "Could not verify marketplace comparison or price history points."
        return {"mermaid": "", "ascii": msg}

    return {
        "mermaid": "\n\n".join(sections_mermaid),
        "ascii": "\n\n".join(sections_ascii),
    }


def build_all_graphs(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Generate both buying activity and price graphs from a candidate JSON record."""
    name = str(payload.get("name", "Product"))
    currency = str(payload.get("currency", "INR"))

    review_findings = payload.get("review_findings") or {}
    purchase_signals = review_findings.get("purchase_signals") or {}
    activity_series = (
        payload.get("activity_series")
        or purchase_signals.get("activity_series")
        or review_findings.get("activity_series")
        or []
    )

    price_findings = payload.get("price_findings") or {}
    compared_prices = payload.get("compared_prices") or price_findings.get("compared_prices") or []
    price_history = payload.get("price_history_points") or price_findings.get("price_history_points") or []

    return {
        "buying_activity_chart": build_buying_activity_chart(name, activity_series),
        "price_chart": build_price_chart(name, currency, compared_prices, price_history),
    }


def _selftest() -> None:
    """Run built-in unit tests."""
    sample = {
        "name": "VoltCore Pro 20000mAh",
        "currency": "INR",
        "review_findings": {
            "purchase_signals": {
                "activity_series": [
                    {"period": "2026-10", "review_count": 14, "verified_count": 12},
                    {"period": "2026-11", "review_count": 19, "verified_count": 16},
                    {"period": "2026-12", "review_count": 11, "verified_count": 10},
                ]
            }
        },
        "price_findings": {
            "compared_prices": [
                {"marketplace": "Amazon.in", "price": 2199.0},
                {"marketplace": "Flipkart", "price": 2299.0},
                {"marketplace": "Croma", "price": 2349.0},
            ],
            "price_history_points": [
                {"date": "2026-10-20", "price": 2499.0},
                {"date": "2026-11-20", "price": 2299.0},
                {"date": "2026-12-20", "price": 2199.0},
            ],
        },
    }
    out = build_all_graphs(sample)
    assert "xychart-beta" in out["buying_activity_chart"]["mermaid"]
    assert "2026-11" in out["buying_activity_chart"]["ascii"]
    assert "Amazon.in" in out["price_chart"]["ascii"]
    assert "Observed Price History" in out["price_chart"]["mermaid"]
    print("graph_builder.py selftest passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Mermaid and ASCII buying/price graphs.")
    parser.add_argument("--input", "-i", help="Path to candidate JSON file (defaults to stdin).")
    parser.add_argument("--selftest", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.selftest:
        _selftest()
        return 0

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    payload = json.loads(raw)
    print(json.dumps(build_all_graphs(payload), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
