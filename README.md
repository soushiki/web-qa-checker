# web-qa-checker

A command-line tool that checks a list of web pages for common quality problems.
It opens each page in a real browser (Chromium, through Playwright) and writes a report in
Markdown, HTML and JSON.

Sample report on my own sites: [reports/sample/report.md](reports/sample/report.md)
([HTML version](reports/sample/report.html)).

## What it checks

| Check | Finding when | Severity |
|---|---|---|
| Title | `<title>` is missing or empty | serious |
| Meta description | `<meta name="description">` is missing or empty | moderate |
| Canonical | `<link rel="canonical">` is missing | minor |
| Open Graph | `og:title`, `og:description` or `og:image` is missing (one finding lists all) | minor |
| h1 | no h1 (serious), or more than one h1 in the HTML (moderate; the message gives the visible count) | serious / moderate |
| Image alt | an `<img>` has no `alt` attribute (`alt=""` is valid) | serious |
| Reduced motion | no `@media (prefers-reduced-motion)` rule in any stylesheet, including `@import`, `@supports` and cross-origin sheets | moderate |
| HTTP status | the page returns 400 or higher | serious |
| Accessibility | axe-core 4.14.1 violations for the WCAG 2.0, 2.1 and 2.2 A/AA tags | axe impact |
| Page weight | bytes transferred and request count (from the browser's network events) | report only |

## Install

You need Python 3.12 or newer.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e .
.venv\Scripts\playwright install chromium
```

## Use

```powershell
.venv\Scripts\webqa https://example.com/ https://example.com/about
```

```powershell
.venv\Scripts\webqa -f sites.txt -o reports/latest --fail-on serious
```

| Option | Default | Meaning |
|---|---|---|
| `URL ...` | | One or more `http` or `https` URLs |
| `-f FILE` | | A file with one URL per line; `#` comments and blank lines are skipped |
| `-o DIR` | `reports` | Folder for `report.md`, `report.html` and `report.json` |
| `--concurrency N` | `3` | Pages checked at the same time |
| `--timeout S` | `30` | Seconds to wait for one page |
| `--fail-on LEVEL` | `none` | `minor`, `moderate`, `serious` or `critical`: exit 1 when a finding is at or above this level |

The tool prints one line per page and the paths of the reports.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | The run finished and no finding reached `--fail-on` |
| 1 | At least one finding or axe violation is at or above `--fail-on` |
| 2 | Usage error (for example a URL that is not `http`/`https`), or no page could be loaded |

A page that fails to load (timeout, DNS error) gets an error row in the report. The run goes on
with the other pages.

## Continuous integration

`.github/workflows/qa.yml` has two jobs:

1. `test`: installs the package, runs `ruff check` and `pytest`.
2. `audit`: runs `webqa -f sites.txt` on every push to `main`, on pull requests, on demand and
   every Monday. It adds the Markdown report to the job summary and uploads the three reports as
   the `web-qa-report` artifact (kept 30 days).

The audit job uses `--fail-on none`, so findings do not fail the build. Change it to
`--fail-on serious` to block a merge on serious problems.

## Development

```powershell
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\ruff check .
.venv\Scripts\python -m pytest -q
```

The tests do not use the internet. Browser tests open synthetic pages from `tests/fixtures/`
through a local server on `127.0.0.1`. One test runs the checker on its own HTML report and
expects 0 axe violations in the light and the dark theme.

## Security and design notes

- Page content is treated as untrusted. The HTML report escapes every value, has no JavaScript
  and has a Content-Security-Policy. The Markdown report escapes table characters and HTML.
- The browser context uses `bypass_csp=True` only so that axe-core can be injected into pages
  that have a strict Content-Security-Policy. Downloads are off.
- axe-core is vendored in `src/webqa/vendor/` and pinned. A test checks its SHA-256 hash.
- Each page gets a new browser context, so cookies do not carry from one page to the next.

## Limits

- Only Chromium is used. Firefox and WebKit can show different results.
- Automated tools find only part of the accessibility problems on a page (often quoted as about
  30 to 50 %). A manual check with a keyboard and a screen reader is still necessary.
- The h1 count is for the served HTML. A bilingual page that hides one language with CSS
  has 2 h1 elements for search engines, so the finding stays; the message shows how many are
  visible.
- Page weight is the transferred (compressed) size of the requests until the page is idle.
  Requests made later (lazy loading on scroll) are not counted.

## License

MIT for this project. axe-core is MPL-2.0; its license is in `src/webqa/vendor/`.
