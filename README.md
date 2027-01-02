# Data API Benchmark Harness

Open, reproducible Python benchmark harness and public pricing dataset for measuring **wall-clock latency (P50 / P95 / P99)**, **schema-valid success rate**, and **effective USD cost per 1,000 valid responses** across web scraping and social data API providers.

## 2027 Cross-Vertical Unit Economics Public Pricing Dataset

- **Report**: [`benchmarks/unit_economics_2027.md`](benchmarks/unit_economics_2027.md) — `28` publicly posted commercial API pricing tiers captured on `2027-01-01` across `5` verticals (`Video Transcripts`, `E-Commerce`, `Maps & Places`, `Search & SERP`, `Social Media`)
- **Machine-Readable Data**: [`data/unit_economics_2027.json`](data/unit_economics_2027.json) · [`data/unit_economics_2027.csv`](data/unit_economics_2027.csv)
- **Zero-Dependency Aggregator**: [`scripts/analyze_unit_economics_2027.py`](scripts/analyze_unit_economics_2027.py) (`--check-parity` / `--emit-markdown` / `--json`)
- **Headline Findings (`2027-01-01`)**: Cross-market median **`$11.66/1K`** (IQR `$4.50–$15.00/1K`, range `$1.99–$40.00/1K`, `20.1x` spread); entry monthly subscriptions cluster at **`$15.00/1K`** median (`n=10`) vs. **`$5.00/1K`** median for usage-based endpoints (`n=18`).

## Companion Empirical Assets

- **Empirical Whitepaper (Permanent CERN Zenodo DOI)**: [`10.5281/zenodo.25296259`](https://doi.org/10.5281/zenodo.25296259) — *2026 Web & Social Data API Price & Reliability Index*
- **Benchmark Parquet Dataset**: [`open-data-benchmarks/web-social-data-api-benchmark-2026`](https://github.com/open-data-benchmarks/web-social-data-api-benchmark-2026)

## Why Effective USD / 1,000 Valid Records?

Headline API list prices understate production spend when endpoints return HTTP 403/429/503 blocks, CAPTCHA shells, or empty JSON payloads. This harness computes:

$$
\text{Effective USD per 1k Valid} = \frac{\text{List USD per 1k Requests}}{\text{Schema-Valid Success Rate}}
$$

Every run emits raw JSONL request traces (`results/raw_runs_*.jsonl`), an aggregated CSV summary (`results/summary_*.csv`), and ZSTD Parquet exports via DuckDB (`analyze.py`).

## Quickstart

```bash
# 1. Verify and reproduce the 2027 cross-vertical unit economics dataset (zero dependencies)
python3 scripts/analyze_unit_economics_2027.py --check-parity
python3 scripts/analyze_unit_economics_2027.py --emit-markdown

# 2. Install harness dependencies and dry-run locally without live API keys
pip install -r requirements.txt
python benchmark.py --config configs/targets.example.yaml --dry-run

# 3. Run against live providers using your own provider API keys
export PROVIDER_API_KEY="your_key_here"
python benchmark.py --config configs/targets.example.yaml --out results/

# 4. Export raw JSONL traces to ZSTD Parquet & print DuckDB summary
python analyze.py "results/raw_runs_*.jsonl" --parquet results/benchmark_runs.parquet
```

## Methodology Notes

1. **No Synthetic Mocking in Live Runs**: Providers without an environment variable API key are skipped cleanly rather than fabricated.
2. **Schema-Valid Check**: HTTP 200 responses with empty arrays or embedded error objects are marked `valid=false` and excluded from latency percentiles while penalized in effective USD cost.
3. **USD-Only Normalization**: All costs are normalized to USD per 1,000 valid responses (no opaque credit units).
4. **Reproducible Provenance**: Bring your own provider config YAML to audit any commercial data API under identical request traces.

## Citation

```bibtex
@misc{opendatabenchmarks_2026_25296259,
  author       = {Open Data Benchmarks Research Group},
  title        = {2026 Web \& Social Data API Price \& Reliability Index},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25296259},
  url          = {https://doi.org/10.5281/zenodo.25296259}
}
```

## License

MIT License.
