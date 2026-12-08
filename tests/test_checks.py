from webqa.checks import analyse_head, css_has_reduced_motion


def base(**over):
    data = {
        "title": "T",
        "description": "D",
        "canonical": "http://x/",
        "og": {"title": "a", "description": "b", "image": "c"},
        "h1_count": 1,
        "img_no_alt": [],
        "img_no_alt_count": 0,
        "reduced_motion": True,
    }
    data.update(over)
    return data


def by_check(findings):
    return {f.check: f for f in findings}


def test_clean_page_has_no_findings():
    assert analyse_head(base()) == []


def test_missing_title():
    f = by_check(analyse_head(base(title="")))["title"]
    assert f.severity == "serious"


def test_missing_description():
    f = by_check(analyse_head(base(description="")))["description"]
    assert f.severity == "moderate"


def test_missing_canonical():
    f = by_check(analyse_head(base(canonical="")))["canonical"]
    assert f.severity == "minor"


def test_missing_og_lists_all_in_one_finding():
    findings = analyse_head(base(og={"title": "", "description": "", "image": ""}))
    og = [f for f in findings if f.check == "og"]
    assert len(og) == 1
    assert og[0].severity == "minor"
    for tag in ("og:title", "og:description", "og:image"):
        assert tag in og[0].message


def test_missing_single_og_tag():
    findings = analyse_head(base(og={"title": "a", "description": "b", "image": ""}))
    og = by_check(findings)["og"]
    assert "og:image" in og.message
    assert "og:title" not in og.message


def test_h1_zero_one_two():
    assert by_check(analyse_head(base(h1_count=0)))["h1"].severity == "serious"
    assert "h1" not in by_check(analyse_head(base(h1_count=1)))
    assert by_check(analyse_head(base(h1_count=2)))["h1"].severity == "moderate"


def test_alt_counts_and_sources():
    f = by_check(analyse_head(base(img_no_alt=["a.png", "b.png"], img_no_alt_count=2)))["alt"]
    assert f.severity == "serious"
    assert "2" in f.message
    assert "a.png" in f.detail


def test_no_alt_findings_when_zero():
    assert "alt" not in by_check(analyse_head(base()))


def test_reduced_motion_true():
    assert "reduced-motion" not in by_check(analyse_head(base(reduced_motion=True)))


def test_reduced_motion_false():
    f = by_check(analyse_head(base(reduced_motion=False)))["reduced-motion"]
    assert f.severity == "moderate"


def test_reduced_motion_unknown():
    findings = analyse_head(base(reduced_motion=False), unreadable_unfetched=True)
    f = by_check(findings)["reduced-motion"]
    assert f.severity == "minor"
    assert "unknown" in f.message


def test_css_reduced_motion_true():
    assert css_has_reduced_motion("@media (prefers-reduced-motion: reduce) { a { b: c } }")


def test_css_reduced_motion_false():
    assert not css_has_reduced_motion("@media (min-width: 10px) { a { b: c } }")


def test_css_reduced_motion_in_comment_is_false():
    assert not css_has_reduced_motion("/* @media (prefers-reduced-motion: reduce) */ a{b:c}")


def test_css_reduced_motion_uppercase():
    assert css_has_reduced_motion("@MEDIA (PREFERS-REDUCED-MOTION: reduce) { a { b: c } }")


def test_h1_message_shows_visible_count():
    data = {"title": "t", "description": "d", "canonical": "c",
            "og": {"title": "a", "description": "b", "image": "i"},
            "h1_count": 2, "h1_visible": 1, "reduced_motion": True}
    msgs = [f.message for f in analyse_head(data, False) if f.check == "h1"]
    assert msgs == ["Page has 2 h1 elements (1 visible) (expected 1)."]
