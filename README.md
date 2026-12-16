# Itso 

## A Simple Static Blog System

**Live Example:** [https://yitso.github.io/itso/](https://yitso.github.io/itso/)

It originally came from a piece of code I wrote back in 2017 while learning Flask, and I’ve been using it as the backend for my personal website ever since. I’ve thought many times about abandoning it and rewriting it, since its technical design may no longer fit modern web standards, but due to time constraints I never followed through. Thanks to AI, I can breathe new life into this old project and keep it going.

## Engine Repository Model

This repository is designed to act as a build engine.

- Engine repository (this repo): templates, renderer, build workflow.
- Content repository: config file + markdown files.

The content repository calls this engine via reusable GitHub Actions workflow, builds static files, then deploys to GitHub Pages.

See:

- `docs/CONSUMER_REPO.md`
- `docs/BUILD_CONTRACT.md`

## Run Modes

This template now supports two modes:

1. Static-first mode (default for deployment): build full HTML and publish to GitHub Pages.
2. Optional Flask mode: keep local development or non-static deployment flexibility.

## Local Development

Use Node.js 24 with npm 11 and Python 3.12. Update any workflow overrides that still select Node.js 20 or Python 3.9.

Install dependencies:

```bash
npm ci
pip install -r requirements.txt
```

Start Flask mode:

```bash
python main.py
```

By default, this starts at http://127.0.0.1:8000.

## Build Static Site

Build both frontend assets and static pages:

```bash
npm run build
```

Output folder:

```bash
dist/
```

Preview static output locally:

```bash
npx serve dist
```

## Post pagination

The post list shows ten posts per page. Set `"post_pagination": "numbered"`
at the top level of your site JSON to add page links between Previous and Next.
For example, the first of ten pages shows `1 2 … 9 10`. On narrow screens
the arrows keep their labels for screen readers.

Set `"post_pagination": "simple"` or omit the setting to keep the
`1 / 10` counter. Both modes hide navigation when there is only one page.

## Visitor analytics

All providers are off by default. In your site JSON (see
[`configs/example.json`](configs/example.json)), set `enabled` to `true` for
each provider you want and replace its empty value with the public identifier
from its dashboard. You can enable any combination.

```json
{
  "analytics": {
    "ga4": { "enabled": false, "measurement_id": "" },
    "cloudflare": { "enabled": false, "token": "" },
    "baidu": { "enabled": false, "site_id": "" }
  }
}
```

| Provider | Value to copy |
| --- | --- |
| [Google Analytics 4](https://support.google.com/analytics/answer/12270356) | Use the web stream's measurement ID, e.g. `G-AB12CD34EF` (`G-` followed by 10 uppercase letters or digits). |
| [Cloudflare Web Analytics](https://developers.cloudflare.com/web-analytics/get-started/) | Copy the 32-character hexadecimal `token` from `data-cf-beacon` in the manual installation snippet. Disable automatic injection if you use this option. |
| [Baidu Tongji (百度统计)](https://tongji.baidu.com/web/help/article?id=175) | Copy the 32-character hexadecimal site ID after `hm.js?` in the asynchronous tracking snippet. |

These values appear in the published HTML. Never use private API keys.
Itso skips missing or malformed entries independently. Rebuild and redeploy
the static site (or restart Flask) after changing the config.

Both themes load the selected scripts asynchronously once per document.
Itso uses full-page navigation and relies on each provider's automatic
pageviews. Avoid installing the same tracker through a tag manager or another
snippet. To verify, open the browser's Network panel and navigate from the
home page to a post. Check for one request per enabled script (`gtag/js`,
`beacon.min.js`, or `hm.js`) on each page.

On the Thoughts page, GA4 and Baidu also record [individual thought
views](docs/thoughts-about.md#view-statistics). Cloudflare Web Analytics
continues to report pageviews only.

## SEO and Feed

Set an absolute `base_url` in the site config to enable absolute canonical/social URLs and generated discovery files:

```json
{
  "base_url": "https://example.com"
}
```

When `base_url` is configured, static builds generate:

- `sitemap.xml`
- `robots.txt`
- `feed.xml` (Atom 1.0, latest 20 posts)

Pages also expose canonical links, Open Graph/Twitter metadata, feed autodiscovery, a site-level `WebSite` JSON-LD object, and article-level `BlogPosting` structured data. Article cover images are preferred for social previews; the configured profile avatar is used as the site-level fallback.

## Folio

After installing dependencies, run `npm run build:assets` and
`python -m app.build --static --skip-assets --site-config configs/folio.json`.
The Folio example uses self-hosted fonts, a monochrome reading layout, and
[optional Thoughts and About pages](docs/thoughts-about.md). To use the theme with
existing content, set `theme.id` to `folio` and rebuild the frontend assets.
Folio is the default for new sites and the bundled example. Existing sites with
`theme.id` set to `default` keep the original theme. Remove that setting to switch to Folio.

Run `python -m unittest discover -s tests` and `node --test tests/*.test.js` after building the assets.

## Theme Configuration (Pluggable)

Theme selection is configuration-driven and fixed at build/runtime startup.

1. Choose a theme id in site config:

```json
"theme": {
	"id": "folio"
}
```

2. Define design tokens in `themes/<theme-id>.json`.
3. Optionally add theme extension CSS at `static/itso/themes/<theme-id>.css`.

The system automatically falls back to `themes/folio.json` when a configured theme id is missing or invalid.

Optional token overrides can be added per site config:

```json
"theme": {
	"id": "folio",
	"overrides": {
		"accent": "#7cf6cf"
	}
}
```

## GitHub Pages (Project Site)

For a repository site, set site base to `/<repo>/`.

One-off local test:

```bash
SITE_BASE="/your-repo/" VITE_BASE="/your-repo/static/itso/dist/" npm run build
```

Workflow file is included at `.github/workflows/deploy-pages.yml` and deploys on push to `main`.

## Reusable Workflow

Engine reusable workflow:

- `.github/workflows/build-engine.yml`

Use it from your content repository to build static pages from external markdown/config sources.
