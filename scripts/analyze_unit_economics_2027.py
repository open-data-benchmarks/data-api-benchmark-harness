#!/usr/bin/env python3
"""Reproducible aggregator and parity validator for the 2027 Data API Unit Economics dataset.

Zero external dependencies (Python 3.9+ standard library only).

Usage:
    python3 scripts/analyze_unit_economics_2027.py --check-parity
    python3 scripts/analyze_unit_economics_2027.py --emit-markdown
    python3 scripts/analyze_unit_economics_2027.py --json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON = ROOT / "data" / "unit_economics_2027.json"
DEFAULT_CSV = ROOT / "data" / "unit_economics_2027.csv"

REQUIRED_FIELDS = (
    "id",
    "vertical",
    "vertical_label",
    "capability",
    "provider",
    "tier",
    "billing_model",
    "list_usd_per_1k",
    "monthly_floor_usd",
    "notes",
    "source_url",
    "observed_at",
)

VERTICAL_ORDER = (
    "video_transcripts",
    "ecommerce",
    "maps_places",
    "search_serp",
    "social_media",
)


def percentile(sorted_vals: list[float], pct: float) -> float:
    """Linear-interpolated percentile (inclusive method) on a pre-sorted list."""
    if not sorted_vals:
        raise ValueError("Cannot compute percentile of empty list")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    rank = (pct / 100.0) * (len(sorted_vals) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return sorted_vals[lo]
    frac = rank - lo
    return sorted_vals[lo] + frac * (sorted_vals[hi] - sorted_vals[lo])


def summarize_values(vals: list[float]) -> dict[str, Any]:
    s = sorted(vals)
    mn = s[0]
    mx = s[-1]
    med = statistics.median(s)
    mean = statistics.mean(s)
    p25 = percentile(s, 25)
    p75 = percentile(s, 75)
    return {
        "n": len(s),
        "min_usd_per_1k": round(mn, 2),
        "p25_usd_per_1k": round(p25, 2),
        "median_usd_per_1k": round(med, 2),
        "mean_usd_per_1k": round(mean, 2),
        "p75_usd_per_1k": round(p75, 2),
        "max_usd_per_1k": round(mx, 2),
        "spread_ratio_x": round(mx / mn, 2) if mn > 0 else None,
        "eff_median_95pct_usd_per_1k": round(med / 0.95, 2),
        "eff_median_85pct_usd_per_1k": round(med / 0.85, 2),
    }


def load_json_observations(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    obs = data.get("observations", [])
    if data.get("observation_count") != len(obs):
        raise ValueError(
            f"observation_count mismatch: header={data.get('observation_count')} actual={len(obs)}"
        )
    return data, obs


def verify_parity(json_path: Path, csv_path: Path) -> list[dict[str, Any]]:
    _, json_obs = load_json_observations(json_path)
    with csv_path.open(encoding="utf-8", newline="") as f:
        csv_obs = list(csv.DictReader(f))

    if len(json_obs) != len(csv_obs):
        raise AssertionError(f"Row count mismatch: json={len(json_obs)} csv={len(csv_obs)}")

    seen_ids: set[str] = set()
    for idx, (jrow, crow) in enumerate(zip(json_obs, csv_obs), start=1):
        for field in REQUIRED_FIELDS:
            if field not in jrow or field not in crow:
                raise AssertionError(f"Row {idx} missing field '{field}'")
        if jrow["id"] in seen_ids:
            raise AssertionError(f"Duplicate id '{jrow['id']}'")
        seen_ids.add(jrow["id"])

        for field in REQUIRED_FIELDS:
            if field in ("list_usd_per_1k", "monthly_floor_usd"):
                jv = round(float(jrow[field]), 4)
                cv = round(float(crow[field]), 4)
                if jv != cv:
                    raise AssertionError(f"Row {idx} {field} mismatch: json={jv} csv={cv}")
                if jv < 0 or (field == "list_usd_per_1k" and jv <= 0):
                    raise AssertionError(f"Row {idx} invalid numeric value {field}={jv}")
            else:
                if str(jrow[field]) != str(crow[field]):
                    raise AssertionError(
                        f"Row {idx} {field} mismatch: json={jrow[field]!r} csv={crow[field]!r}"
                    )
        if not jrow["source_url"].startswith("https://"):
            raise AssertionError(f"Row {idx} source_url must be https://")

    return json_obs


def compute_report(obs: list[dict[str, Any]]) -> dict[str, Any]:
    by_vertical: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in obs:
        by_vertical[row["vertical"]].append(row)

    vertical_stats: list[dict[str, Any]] = []
    for vkey in VERTICAL_ORDER:
        rows = by_vertical.get(vkey, [])
        if not rows:
            continue
        stats = summarize_values([float(r["list_usd_per_1k"]) for r in rows])
        sub_n = sum(1 for r in rows if r["billing_model"] == "subscription")
        vertical_stats.append(
            {
                "vertical": vkey,
                "vertical_label": rows[0]["vertical_label"],
                "subscription_rows": sub_n,
                "usage_based_rows": len(rows) - sub_n,
                **stats,
            }
        )

    all_vals = [float(r["list_usd_per_1k"]) for r in obs]
    sub_vals = [float(r["list_usd_per_1k"]) for r in obs if r["billing_model"] == "subscription"]
    usage_vals = [float(r["list_usd_per_1k"]) for r in obs if r["billing_model"] != "subscription"]

    return {
        "overall": summarize_values(all_vals),
        "by_billing_model": {
            "subscription": summarize_values(sub_vals),
            "usage_based": summarize_values(usage_vals),
        },
        "by_vertical": vertical_stats,
    }


def render_markdown_tables(report: dict[str, Any]) -> str:
    lines = [
        "| Vertical | N | Min ($/1K) | P25 ($/1K) | Median ($/1K) | Mean ($/1K) | P75 ($/1K) | Max ($/1K) | Spread (Max/Min) | Eff. Median @ 85% Valid |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for v in report["by_vertical"]:
        lines.append(
            f"| {v['vertical_label']} | {v['n']} | ${v['min_usd_per_1k']:.2f} | "
            f"${v['p25_usd_per_1k']:.2f} | **${v['median_usd_per_1k']:.2f}** | "
            f"${v['mean_usd_per_1k']:.2f} | ${v['p75_usd_per_1k']:.2f} | "
            f"${v['max_usd_per_1k']:.2f} | {v['spread_ratio_x']:.1f}x | "
            f"${v['eff_median_85pct_usd_per_1k']:.2f} |"
        )
    ov = report["overall"]
    lines.append(
        f"| **All Five Verticals** | **{ov['n']}** | **${ov['min_usd_per_1k']:.2f}** | "
        f"**${ov['p25_usd_per_1k']:.2f}** | **${ov['median_usd_per_1k']:.2f}** | "
        f"**${ov['mean_usd_per_1k']:.2f}** | **${ov['p75_usd_per_1k']:.2f}** | "
        f"**${ov['max_usd_per_1k']:.2f}** | **{ov['spread_ratio_x']:.1f}x** | "
        f"**${ov['eff_median_85pct_usd_per_1k']:.2f}** |"
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze 2027 Data API unit economics dataset.")
    parser.add_argument("--json-path", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--csv-path", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--check-parity", action="store_true", help="Verify JSON/CSV 1:1 parity and schema")
    parser.add_argument("--emit-markdown", action="store_true", help="Emit Markdown summary table")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = parser.parse_args()

    obs = verify_parity(args.json_path, args.csv_path)
    report = compute_report(obs)

    if args.check_parity and not (args.emit_markdown or args.json):
        print(f"PARITY_OK: {len(obs)} observations across {len(report['by_vertical'])} verticals verified.")
        return 0
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    if args.emit_markdown:
        print(render_markdown_tables(report))
        return 0

    print(render_markdown_tables(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
