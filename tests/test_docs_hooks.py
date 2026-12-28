"""週報要出現在列表頁和網站地圖。"""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("docs_hooks", ROOT / "scripts" / "docs_hooks.py")
hooks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hooks)

CONFIG = {"docs_dir": str(ROOT / "docs"), "site_url": "https://example.test/"}
REPORT_FILES = list((ROOT / "docs" / "weekly" / "reports").glob("*.html"))


def test_every_report_is_loaded_newest_first():
    reports = hooks.load_reports(CONFIG["docs_dir"])
    assert len(reports) == len(REPORT_FILES) > 0
    assert all(r["date"] for r in reports)
    assert [r["date"] for r in reports] == sorted((r["date"] for r in reports), reverse=True)


def test_labels():
    assert hooks.report_label("SEC-WEEKLY-2026-09") == "2026 年第 9 週"
    assert hooks.report_label("SEC-WEEKLY-2026-42-51") == "2026 年第 42 至 51 週總整理"


def test_sitemap_lists_every_report():
    out = hooks.on_post_template("<urlset>\n</urlset>", "sitemap.xml", CONFIG)
    assert out.count("<loc>https://example.test/weekly/reports/") == len(REPORT_FILES)
    assert out.endswith("</urlset>")
    assert hooks.on_post_template("x", "404.html", CONFIG) == "x"


def test_list_page_has_a_plain_link_to_every_report():
    page = SimpleNamespace(file=SimpleNamespace(src_uri=hooks.LIST_PAGE))
    source = (ROOT / "docs" / hooks.LIST_PAGE).read_text(encoding="utf-8")
    out = hooks.on_page_markdown(source, page, CONFIG, None)
    for path in REPORT_FILES:
        # 要有 target，否則 navigation.instant 會把週報頁當成術語庫的頁面來換
        assert f'<a href="reports/{path.name}" class="report-card" target="_self">' in out


def test_missing_marker_stops_the_build():
    page = SimpleNamespace(file=SimpleNamespace(src_uri=hooks.LIST_PAGE))
    with pytest.raises(ValueError):
        hooks.on_page_markdown("# 資安週報", page, CONFIG, None)
