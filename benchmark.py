#!/usr/bin/env python3
"""Reproducible Web & Social Data API Benchmark Harness.

Measures wall-clock latency (P50 / P95 / P99), HTTP 2xx + non-empty JSON schema
success rate, and effective USD cost per 1,000 valid responses (adjusted for retries).

Companion code to:
  - Open Data Benchmarks Harness: https://github.com/open-data-benchmarks/data-api-benchmark-harness
  - Empirical Whitepaper (CERN Zenodo DOI): https://doi.org/10.5281/zenodo.25296259
  - Benchmark Parquet Dataset: https://github.com/open-data-benchmarks/web-social-data-api-benchmark-2026
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
from pathlib import Path
from typing import Any

import httpx
import yaml


def render_obj(obj: Any, ctx: dict[str, str]) -> Any:
    if isinstance(obj, str):
        return obj.format(**ctx)
    if isinstance(obj, dict):
        return {k: render_obj(v, ctx) for k, v in obj.items()}
    if isinstance(obj, list):
        return [render_obj(v, ctx) for v in obj]
    return obj


def is_valid_payload(body: Any) -> tuple[bool, int]:
    if isinstance(body, list):
        return (len(body) > 0, len(body))
    if isinstance(body, dict):
        for k in ("results", "data", "items", "notes", "products", "posts"):
            v = body.get(k)
            if isinstance(v, list) and len(v) > 0:
                return (True, len(v))
            if isinstance(v, dict) and len(v) > 0:
                return (True, len(v))
        return (len(body) > 0 and not body.get("error"), 1 if len(body) > 0 else 0)
    return (False, 0)


def percentile(vals: list[float], p: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[idx], 2)


def run_benchmark(config_path: Path, out_dir: Path, dry_run: bool = False) -> None:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    run_cfg = cfg.get("run", {})
    repeats = int(run_cfg.get("repeats_per_query", 3))
    timeout = float(run_cfg.get("timeout_seconds", 30))
    pacing = float(run_cfg.get("pacing_seconds", 1.5))

    out_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw_log = out_dir / f"raw_runs_{ts}.jsonl"
    summary_csv = out_dir / f"summary_{ts}.csv"

    records: list[dict[str, Any]] = []
    with httpx.Client(timeout=timeout, follow_redirects=True) as client, raw_log.open("w", encoding="utf-8") as lf:
        for prov in cfg.get("providers", []):
            key_env = prov.get("api_key_env", "")
            api_key = os.environ.get(key_env, "")
            if not api_key and not dry_run:
                print(f"[skip] {prov['id']}: env {key_env} not set")
                continue

            headers = {"Accept": "application/json"}
            if api_key:
                headers[prov["auth_header"]] = f"{prov.get('auth_prefix', '')}{api_key}"

            for q in cfg.get("queries", []):
                for rep in range(1, repeats + 1):
                    rec: dict[str, Any] = {
                        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                        "provider_id": prov["id"],
                        "provider_name": prov["name"],
                        "platform": q["platform"],
                        "action": q["action"],
                        "keyword": q["keyword"],
                        "repeat": rep,
                        "usd_per_1k_requests": float(prov.get("usd_per_1k_requests", 0.0)),
                    }
                    if dry_run:
                        rec.update({"http_status": 200, "valid": True, "item_count": 10, "latency_ms": 0.0, "dry_run": True})
                    else:
                        t0 = time.perf_counter()
                        try:
                            if prov.get("method", "POST").upper() == "POST":
                                payload = render_obj(prov.get("payload_template", {}), q)
                                resp = client.post(prov["base_url"], json=payload, headers=headers)
                            else:
                                params = render_obj(prov.get("query_params", {}), q)
                                resp = client.get(prov["base_url"], params=params, headers=headers)
                            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                            valid, count = (False, 0)
                            if 200 <= resp.status_code < 300:
                                try:
                                    valid, count = is_valid_payload(resp.json())
                                except Exception:
                                    valid, count = (False, 0)
                            rec.update({
                                "http_status": resp.status_code,
                                "valid": valid,
                                "item_count": count,
                                "latency_ms": elapsed_ms,
                                "error": "" if valid else resp.text[:200],
                            })
                        except Exception as exc:
                            rec.update({
                                "http_status": 0,
                                "valid": False,
                                "item_count": 0,
                                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                                "error": str(exc)[:200],
                            })
                        time.sleep(pacing)

                    records.append(rec)
                    lf.write(json.dumps(rec, ensure_ascii=False) + "\n")

    by_prov: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        by_prov.setdefault(r["provider_id"], []).append(r)

    lines = ["provider_id,provider_name,total_calls,valid_calls,success_rate_pct,p50_ms,p95_ms,p99_ms,list_usd_per_1k,effective_usd_per_1k_valid"]
    for pid, rows in sorted(by_prov.items()):
        total = len(rows)
        valid_rows = [r for r in rows if r["valid"]]
        sr = (len(valid_rows) / total) if total else 0.0
        lats = [float(r["latency_ms"]) for r in valid_rows]
        list_usd = rows[0]["usd_per_1k_requests"]
        eff_usd = round(list_usd / sr, 4) if sr > 0 else 0.0
        pname = rows[0]["provider_name"]
        lines.append(
            f"{pid},{pname},{total},{len(valid_rows)},{sr*100:.2f},"
            f"{percentile(lats, 50)},{percentile(lats, 95)},{percentile(lats, 99)},{list_usd:.4f},{eff_usd:.4f}"
        )
    summary_csv.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(records)} raw records -> {raw_log}")
    print(f"Wrote summary CSV -> {summary_csv}")


def main() -> None:
    p = argparse.ArgumentParser(description="Reproducible Web & Social Data API Benchmark Harness")
    p.add_argument("--config", type=Path, default=Path("configs/targets.example.yaml"))
    p.add_argument("--out", type=Path, default=Path("results"))
    p.add_argument("--dry-run", action="store_true", help="Validate config & pipeline without live network calls")
    args = p.parse_args()
    run_benchmark(args.config, args.out, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
