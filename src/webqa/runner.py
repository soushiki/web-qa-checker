"""Open pages in Chromium and collect results."""

from __future__ import annotations

import asyncio
from pathlib import Path

from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright

from webqa.axe import run_axe
from webqa.checks import analyse_head, css_has_reduced_motion
from webqa.models import Finding, PageResult

EXTRACT_JS = (Path(__file__).parent / "extract.js").read_text(encoding="utf-8")
DEFAULT_VIEWPORT = {"width": 1280, "height": 800}


async def _check_one(
    browser, url: str, timeout_ms: int, viewport: dict, color_scheme: str | None
) -> PageResult:
    context = await browser.new_context(
        viewport=viewport,
        bypass_csp=True,
        accept_downloads=False,
        color_scheme=color_scheme,
    )
    try:
        page = await context.new_page()
        cdp = await context.new_cdp_session(page)
        await cdp.send("Network.enable")
        totals = {"bytes": 0, "requests": 0}

        def on_finished(params: dict) -> None:
            totals["bytes"] += int(params.get("encodedDataLength", 0))
            totals["requests"] += 1

        cdp.on("Network.loadingFinished", on_finished)

        response = await page.goto(url, wait_until="load", timeout=timeout_ms)
        try:
            await page.wait_for_load_state("networkidle", timeout=5000)
        except PlaywrightTimeout:
            pass  # best effort: some pages never go idle, the page still counts
        await page.wait_for_timeout(300)

        if response is None:
            return PageResult(url=url, error="No response (no HTTP status).")

        data = await page.evaluate(EXTRACT_JS)
        fetch_failed = False
        if not data.get("reduced_motion"):
            for sheet_url in data.get("unreadable_sheets") or []:
                try:
                    res = await context.request.get(sheet_url, timeout=10000)
                    if css_has_reduced_motion(await res.text()):
                        data["reduced_motion"] = True
                        break
                except Exception:
                    fetch_failed = True  # the rule stays "unknown", not proven missing
        findings = analyse_head(data, unreadable_unfetched=fetch_failed)
        if response.status >= 400:
            findings.append(
                Finding("http-status", "serious", f"Page answered HTTP {response.status}.")
            )
        violations = await run_axe(page)

        return PageResult(
            url=url,
            final_url=page.url,
            status=response.status,
            title=data.get("title", ""),
            weight_bytes=totals["bytes"],
            requests=totals["requests"],
            h1_count=data.get("h1_count", 0),
            findings=findings,
            axe_violations=violations,
        )
    except Exception as exc:
        return PageResult(url=url, error=str(exc)[:300])
    finally:
        await context.close()


async def check_urls(
    urls: list[str],
    *,
    concurrency: int = 3,
    timeout_ms: int = 30000,
    viewport: dict | None = None,
    color_scheme: str | None = None,
) -> list[PageResult]:
    viewport = viewport or DEFAULT_VIEWPORT
    sem = asyncio.Semaphore(max(1, concurrency))
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        try:

            async def worker(url: str) -> PageResult:
                async with sem:
                    return await _check_one(browser, url, timeout_ms, viewport, color_scheme)

            return list(await asyncio.gather(*(worker(u) for u in urls)))
        finally:
            await browser.close()
