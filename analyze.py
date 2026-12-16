#!/usr/bin/env python3
"""Convert raw JSONL benchmark logs to ZSTD Parquet & DuckDB verification tables."""
import argparse
from pathlib import Path
import duckdb


def main() -> None:
    p = argparse.ArgumentParser(description="Export benchmark JSONL logs to ZSTD Parquet")
    p.add_argument("input_glob", help="Glob path to raw_runs_*.jsonl")
    p.add_argument("--parquet", type=Path, default=Path("results/benchmark_runs.parquet"))
    args = p.parse_args()

    con = duckdb.connect()
    args.parquet.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"""
        COPY (
            SELECT * FROM read_json_auto('{args.input_glob}', union_by_name=true)
        ) TO '{args.parquet}' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 100000)
    """)
    rows = con.execute(f"""
        SELECT
            provider_id,
            COUNT(*) AS calls,
            ROUND(100.0 * AVG(CASE WHEN valid THEN 1 ELSE 0 END), 2) AS success_pct,
            ROUND(QUANTILE_CONT(latency_ms, 0.50), 1) AS p50_ms,
            ROUND(QUANTILE_CONT(latency_ms, 0.95), 1) AS p95_ms
        FROM read_parquet('{args.parquet}')
        GROUP BY provider_id
        ORDER BY success_pct DESC, p50_ms ASC
    """).fetchall()
    print("Exported:", args.parquet)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
