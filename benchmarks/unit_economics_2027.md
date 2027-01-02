# 2027 Cross-Vertical Data API Unit Economics Benchmark

- **Snapshot Date**: `2027-01-01`
- **Sample Size**: `28` publicly posted commercial API pricing tiers across `5` verticals (`Video Transcripts`, `E-Commerce`, `Maps & Places`, `Search & SERP`, `Social Media`)
- **Raw Machine-Readable Files**: [`data/unit_economics_2027.json`](../data/unit_economics_2027.json) · [`data/unit_economics_2027.csv`](../data/unit_economics_2027.csv)
- **Reproducible Verification Script**: [`scripts/analyze_unit_economics_2027.py`](../scripts/analyze_unit_economics_2027.py) (Python 3 standard library only, zero external dependencies)

## Methodology & Normalization Rules

1. **USD-Only Normalization**: All rates are normalized to **USD per 1,000 requests or records (`$/1K`)** using publicly listed commercial pricing pages and store endpoints captured on `2027-01-01`.
2. **Subscription Normalization**: Entry paid monthly subscription tiers are normalized as `monthly_price_usd / (included_units / 1000)` assuming 100% quota utilization. Under-utilized monthly quotas yield higher realized unit costs.
3. **Surcharge Exclusion**: Optional actor start fees, proxy add-ons, and enrichment filters are excluded from headline `list_usd_per_1k` and documented in the per-row `notes` column.
4. **Effective-Cost Sensitivity**: Following the repository's core reliability formula, effective cost adjusts for schema-valid response rate $r \in (0, 1]$ when unsuccessful calls consume billable quota:
   $$\text{Effective USD per 1K Valid} = \frac{\text{List USD per 1K}}{r}$$

## 1. Cross-Vertical Summary (`$/1K` USD)

| Vertical | N | Min ($/1K) | P25 ($/1K) | Median ($/1K) | Mean ($/1K) | P75 ($/1K) | Max ($/1K) | Spread (Max/Min) | Eff. Median @ 85% Valid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Video Transcripts | 5 | $5.67 | $10.00 | **$15.00** | $12.80 | $16.67 | $16.67 | 2.9x | $17.65 |
| E-Commerce | 7 | $4.50 | $10.00 | **$15.00** | $13.50 | $15.00 | $25.00 | 5.6x | $17.65 |
| Maps & Places | 3 | $3.00 | $3.50 | **$4.00** | $7.33 | $9.50 | $15.00 | 5.0x | $4.71 |
| Search & SERP | 5 | $4.00 | $4.50 | **$5.00** | $6.70 | $5.00 | $15.00 | 3.8x | $5.88 |
| Social Media | 8 | $1.99 | $3.67 | **$9.16** | $15.88 | $30.00 | $40.00 | 20.1x | $10.78 |
| **All Five Verticals** | **28** | **$1.99** | **$4.50** | **$11.66** | **$12.18** | **$15.00** | **$40.00** | **20.1x** | **$13.72** |

## 2. Distribution by Billing Model

| Billing Model | N | Min ($/1K) | P25 ($/1K) | Median ($/1K) | Mean ($/1K) | P75 ($/1K) | Max ($/1K) | Eff. Median @ 95% Valid | Eff. Median @ 85% Valid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Entry Monthly Subscription (`subscription`) | 10 | $5.67 | $15.00 | **$15.00** | $14.23 | $15.00 | $16.67 | $15.79 | $17.65 |
| Usage-Based (`pay_as_you_go` / `pay_per_result` / `pay_per_event`) | 18 | $1.99 | $4.00 | **$5.00** | $11.04 | $13.75 | $40.00 | $5.26 | $5.88 |

### Empirical Observations

- **3.0x Billing-Model Gap at the Median**: Entry monthly subscriptions cluster tightly around **$15.00/1K** (IQR `$15.00–$15.00`), whereas usage-based endpoints have a **$5.00/1K** median (IQR `$4.00–$13.75`) with `$0` monthly commitment floor.
- **Widest Dispersion in Social Media (`20.1x`)**: Commodity read endpoints (Reddit, Instagram, LinkedIn, Facebook) cluster between `$1.99–$5.00/1K`, whereas specialized regional social search endpoints (Xiaohongshu, Douyin) and official platform tiers sit between `$13.33–$40.00/1K`.
- **Search & Maps Compression**: Public web search and places APIs converge around a `$4.00–$5.00/1K` usage-based median, with legacy bundled SERP subscription plans remaining at `$15.00/1K`.
- **Transcript & E-Commerce Premium**: Public video transcript and multi-marketplace e-commerce endpoints both carry a **$15.00/1K** median due to anti-bot extraction overhead and bundled monthly credit tiers.

## 3. Complete Public Observation Table (`28` Rows, Captured `2027-01-01`)

| ID | Vertical | Capability | Provider / Listing | Tier | Billing Model | List $/1K | Monthly Floor | Source |
|---|---|---|---|---|---|---:|---:|---|
| `vt-01` | Video Transcripts | Instagram Reels Transcript | Apify Store (`steadyfetch/instagram-reel-transcript-scraper`) | Free tier | `pay_per_event` | $15.00 | $0 | [API](https://api.apify.com/v2/acts/steadyfetch~instagram-reel-transcript-scraper) |
| `vt-02` | Video Transcripts | Instagram Reels Transcript | Apify Store (`tubetext`) | Public listing | `pay_per_event` | $10.00 | $0 | [Store](https://apify.com/store) |
| `vt-03` | Video Transcripts | YouTube Video Transcript | Supadata | Starter ($5/mo, 300 credits) | `subscription` | $16.67 | $5 | [Pricing](https://supadata.ai/pricing) |
| `vt-04` | Video Transcripts | YouTube Video Transcript | Supadata | Pro ($17/mo, 3,000 credits) | `subscription` | $5.67 | $17 | [Pricing](https://supadata.ai/pricing) |
| `vt-05` | Video Transcripts | TikTok Video Transcript | Supadata | Starter ($5/mo, 300 credits) | `subscription` | $16.67 | $5 | [Pricing](https://supadata.ai/pricing) |
| `ec-01` | E-Commerce | TikTok Shop Products & Creators | Apify Store (`pratikdani/tiktok-shop-scraper`) | Free tier | `pay_per_event` | $25.00 | $0 | [API](https://api.apify.com/v2/acts/pratikdani~tiktok-shop-scraper) |
| `ec-02` | E-Commerce | TikTok Shop Products & Creators | Apify Store (`unseenuser`) | Public listing | `pay_per_event` | $4.50 | $0 | [Store](https://apify.com/store) |
| `ec-03` | E-Commerce | Walmart Search & Product Listings | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `ec-04` | E-Commerce | eBay Search & Product Listings | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `ec-05` | E-Commerce | Amazon Search & Product Reviews | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `ec-06` | E-Commerce | Amazon Search & Product Reviews | Apify Store (`junglee/amazon-crawler`) | Free tier | `pay_per_result` | $5.00 | $0 | [API](https://api.apify.com/v2/acts/junglee~amazon-crawler) |
| `ec-07` | E-Commerce | Apple App Store Search & Reviews | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `mp-01` | Maps & Places | Google Maps Places & Reviews | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `mp-02` | Maps & Places | Google Maps Places & Reviews | Apify Store (`compass/crawler-google-places`) | Free tier | `pay_per_result` | $4.00 | $0 | [Listing](https://apify.com/compass/crawler-google-places) |
| `mp-03` | Maps & Places | Google Maps Places & Reviews | Outscraper | Pay-as-you-go standard | `pay_as_you_go` | $3.00 | $0 | [Pricing](https://outscraper.com/pricing/) |
| `sr-01` | Search & SERP | Google Web Search / SERP | SerpApi | Developer ($75/mo, 5K) | `subscription` | $15.00 | $75 | [Pricing](https://serpapi.com/pricing) |
| `sr-02` | Search & SERP | Web Search API | Perplexity Search API | Standard | `pay_as_you_go` | $5.00 | $0 | [Pricing](https://docs.perplexity.ai/docs/getting-started/pricing.md) |
| `sr-03` | Search & SERP | Web Search API | Brave Search API | Standard | `pay_as_you_go` | $5.00 | $0 | [Pricing](https://brave.com/search/api/) |
| `sr-04` | Search & SERP | Google Web Search / SERP | Apify Store (`apify/google-search-scraper`) | Free tier | `pay_per_result` | $4.50 | $0 | [Listing](https://apify.com/apify/google-search-scraper) |
| `sr-05` | Search & SERP | Web / Neural Search API | Exa Search API | Standard | `pay_as_you_go` | $4.00 | $0 | [Pricing](https://exa.ai/pricing) |
| `sm-01` | Social Media | X / Twitter Read API | X Official API | Basic ($200/mo, 15K reads) | `subscription` | $13.33 | $200 | [Pricing](https://developer.x.com/en/portal/products) |
| `sm-02` | Social Media | Facebook Pages & Posts | Apify Store (`apify/facebook-posts-scraper`) | Free tier | `pay_per_result` | $5.00 | $0 | [API](https://api.apify.com/v2/acts/apify~facebook-posts-scraper) |
| `sm-03` | Social Media | LinkedIn Profiles | Apify Store (`harvestapi/linkedin-profile-scraper`) | Free / Bronze tier | `pay_per_result` | $4.00 | $0 | [API](https://api.apify.com/v2/acts/harvestapi~linkedin-profile-scraper) |
| `sm-04` | Social Media | Instagram Profiles & Posts | Apify Store (`apify/instagram-scraper`) | Free tier | `pay_per_result` | $2.70 | $0 | [Listing](https://apify.com/apify/instagram-scraper) |
| `sm-05` | Social Media | Reddit Subreddit Posts & Search | FetchLayer | Standard PAYG | `pay_as_you_go` | $1.99 | $0 | [Site](https://fetchlayer.dev) |
| `sm-06` | Social Media | Xiaohongshu Notes & Search | FeedMCP | Public listing | `pay_as_you_go` | $40.00 | $0 | [Site](https://feedmcp.com) |
| `sm-07` | Social Media | Social & Vertical Search | Qovia | Public listing | `pay_as_you_go` | $30.00 | $0 | [Pricing](https://qovia.ai/pricing) |
| `sm-08` | Social Media | Douyin Video & Search | FeedMCP | Public listing | `pay_as_you_go` | $30.00 | $0 | [Site](https://feedmcp.com) |

## Reproducing Locally

```bash
# 1. Verify JSON and CSV 1:1 row/field parity and schema constraints
python3 scripts/analyze_unit_economics_2027.py --check-parity

# 2. Recompute and print the cross-vertical summary Markdown table
python3 scripts/analyze_unit_economics_2027.py --emit-markdown

# 3. Export full distribution stats (min / P25 / median / mean / P75 / max / billing-model split) as JSON
python3 scripts/analyze_unit_economics_2027.py --json
```
