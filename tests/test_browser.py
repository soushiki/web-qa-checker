import asyncio

import pytest

from webqa.runner import check_urls

pytestmark = pytest.mark.browser


def run(urls):
    return asyncio.run(check_urls(urls, concurrency=2, timeout_ms=15000))


def test_good_page_is_clean(site_url):
    (r,) = run([f"{site_url}/good.html"])
    assert r.error == ""
    assert r.status == 200
    assert r.findings == []
    assert r.axe_violations == []
    assert r.h1_count == 1
    assert r.weight_bytes > 0
    assert r.requests >= 2


def test_bad_page_findings(site_url):
    (r,) = run([f"{site_url}/bad.html"])
    assert r.error == ""
    checks = {f.check: f for f in r.findings}
    for name in ("title", "description", "canonical", "og", "h1", "alt", "reduced-motion"):
        assert name in checks
    assert r.h1_count == 2
    assert "2 image" in checks["alt"].message
    ids = {v["id"] for v in r.axe_violations}
    assert {"color-contrast", "html-has-lang", "label"} <= ids


def test_nested_reduced_motion_detected(site_url):
    (r,) = run([f"{site_url}/nested.html"])
    assert r.error == ""
    assert "reduced-motion" not in {f.check for f in r.findings}


def test_unreachable_url_sets_error_and_others_continue(site_url):
    urls = ["http://127.0.0.1:9/", f"{site_url}/good.html"]
    bad, good = run(urls)
    assert bad.url == urls[0]
    assert bad.error
    assert good.error == ""
    assert good.status == 200


def test_http_404_gives_finding_not_error(site_url):
    (r,) = run([f"{site_url}/missing.html"])
    assert r.error == ""
    assert r.status == 404
    assert "http-status" in {f.check for f in r.findings}
