# Data API Benchmark Harness

Open, reproducible Python benchmark harness for measuring **wall-clock latency (P50 / P95 / P99)**, **schema-valid success rate**, and **effective USD cost per 1,000 valid responses** across web scraping and social data API providers.

## Companion Empirical Assets

- **Empirical Whitepaper (Permanent CERN Zenodo DOI)**: [`10.5281/zenodo.25296259`](https://doi.org/10.5281/zenodo.25296259) — *2026 Web & Social Data API Price & Reliability Index: An Empirical Study Across 121 Platforms*
- **Benchmark Parquet Dataset**: [`open-data-benchmarks/web-social-data-api-benchmark-2026`](https://github.com/open-data-benchmarks/web-social-data-api-benchmark-2026)
- **Live Provider Comparisons & Reproducible CSVs**: [bestdataapi.com/methodology/](https://bestdataapi.com/methodology/) · [Providers CSV](https://bestdataapi.com/samples/data-api-providers-2026.csv) · [121-Platform Catalog CSV](https://bestdataapi.com/samples/everyinfra-live-catalog-2026.csv) · [Open Datasets Catalog](https://bestdataapi.com/datasets/)

## Why Effective USD / 1,000 Valid Records?

Headline API list prices understate production spend when endpoints return HTTP 403/429/503 blocks, CAPTCHA shells, or empty JSON payloads. This harness computes:

$$
\text{Effective USD per 1k Valid} = \frac{\text{List USD per 1k Requests}}{\text{Schema-Valid Success Rate}}
$$

Every run emits raw JSONL request traces (`results/raw_runs_*.jsonl`), an aggregated CSV summary (`results/summary_*.csv`), and ZSTD Parquet exports via DuckDB (`analyze.py`).

## Quickstart

```bash
pip install -r requirements.txt

# 1. Verify pipeline locally without live API keys
python benchmark.py --config configs/targets.example.yaml --dry-run

# 2. Run against live providers using your own API keys
export EVERYINFRA_API_KEY="your_key_here"
python benchmark.py --config configs/targets.example.yaml --out results/

# 3. Export raw JSONL traces to ZSTD Parquet & print DuckDB summary
python analyze.py "results/raw_runs_*.jsonl" --parquet results/benchmark_runs.parquet
```

## Methodology Notes

1. **No Synthetic Mocking in Live Runs**: Providers without an environment variable API key are skipped cleanly rather than fabricated.
2. **Schema-Valid Check**: HTTP 200 responses with empty arrays or embedded error objects are marked `valid=false` and excluded from latency percentiles while penalized in effective USD cost.
3. **USD-Only Normalization**: All costs are normalized to USD per 1,000 valid responses (no opaque credit units).
4. **Reproducible Provenance**: Bring your own provider config YAML to audit any provider featured on [BestDataAPI](https://bestdataapi.com/compare/).

## Citation

```bibtex
@misc{opendatabenchmarks_2026_25296259,
  author       = {Open Data Benchmarks Research Group},
  title        = {2026 Web \& Social Data API Price \& Reliability Index: An Empirical Study Across 121 Platforms},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25296259},
  url          = {https://doi.org/10.5281/zenodo.25296259}
}
```

## License

MIT License.
