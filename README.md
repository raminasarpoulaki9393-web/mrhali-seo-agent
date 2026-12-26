# MrHali SEO Audit Agent (starter)

Read-only technical SEO audit for https://www.mrhali.com.

## What it checks
- Sitemap discovery and URL collection
- HTTP status and redirects
- HTML title and meta description presence/length
- H1 count
- Canonical presence
- Meta robots and X-Robots-Tag noindex signals
- Images missing alt text
- A capped sample of internal link HTTP errors

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Optional environment variables: `BASE_URL`, `MAX_PAGES`, `REQUEST_DELAY`, `REQUEST_TIMEOUT`.

## GitHub Actions
The workflow runs weekly on Monday at 03:00 UTC and can also be started manually from the Actions tab.
It stores reports in `reports/`. Scheduled GitHub Actions can be delayed and depend on repository activity/availability.

## Important limitations
- This is a first-pass technical crawler, not a Google ranking predictor.
- It does not authenticate to WordPress and does not change site content.
- It does not replace Google Search Console or PageSpeed Insights.
- Title/description length thresholds are review flags, not hard Google ranking rules.
- The crawler filters sitemap URLs against robots.txt Disallow rules. It does not currently implement robots.txt Crawl-delay; use a conservative request delay and review hosting limits.
- Start with `MAX_PAGES=50` and `REQUEST_DELAY=2` for the first live run if the site is large or hosting is sensitive.
