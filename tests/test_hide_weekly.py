"""舊網站不公開週報：網頁、RSS、網站地圖和選單都收乾淨，repo 裡的檔案不動"""

import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import docs_hooks  # noqa: E402
import hide_weekly  # noqa: E402


@pytest.fixture
def copy(tmp_path):
    shutil.copytree(ROOT / "docs" / "weekly", tmp_path / "docs" / "weekly")
    shutil.copytree(ROOT / "docs" / "assets", tmp_path / "docs" / "assets")
    shutil.copy(ROOT / "mkdocs.yml", tmp_path / "mkdocs.yml")
    return tmp_path


def test_nothing_of_the_reports_is_left(copy):
    assert hide_weekly.hide(copy) > 40
    left = [p for p in (copy / "docs" / "weekly").rglob("*") if p.is_file()]
    assert sorted(p.name for p in left) == ["feed.xml", "index.md"]
    text = "".join(p.read_text(encoding="utf-8") for p in left)
    assert "SEC-WEEKLY-20" not in text
    assert docs_hooks.load_reports(copy / "docs") == []
    assert "weekly/index.md" not in (copy / "mkdocs.yml").read_text(encoding="utf-8")


def test_the_site_still_builds(copy):
    """docs_hooks.py 找不到放清單的位置會停止建站，收起來的頁面也要有"""
    hide_weekly.hide(copy)
    page = SimpleNamespace(file=SimpleNamespace(src_uri=docs_hooks.LIST_PAGE))
    text = (copy / "docs" / docs_hooks.LIST_PAGE).read_text(encoding="utf-8")
    built = docs_hooks.on_page_markdown(text, page, {"docs_dir": copy / "docs"}, None)
    assert "已停止公開" in built
    assert docs_hooks.LIST_MARKER not in built and "report-card" not in built


def test_old_share_links_do_not_show_the_weekly_picture(copy):
    hide_weekly.hide(copy)
    assets = copy / "docs" / "assets"
    assert (assets / "og-weekly.png").read_bytes() == (assets / "og-image.png").read_bytes()


def test_no_glossary_page_links_to_the_weekly():
    pages = [*(ROOT / "terms").rglob("*.yaml"), ROOT / "scripts" / "build_docs.py"]
    assert not [p.name for p in pages if "weekly" in p.read_text(encoding="utf-8")]


def test_stops_when_the_menu_changed(copy):
    hide_weekly.hide(copy)
    with pytest.raises(SystemExit, match="選單變了"):
        hide_weekly.hide(copy)


def test_pull_requests_build_the_same_site():
    """PR 的檢查要跑和發布一樣的指令，不然合併後才會發現建不起來"""
    flows = ROOT / ".github" / "workflows"
    build = "scripts/build_docs.py|scripts/hide_weekly.py|mkdocs build".split("|")
    for name in ("pages.yml", "ci.yml"):
        text = (flows / name).read_text(encoding="utf-8")
        places = [text.find(step) for step in build]
        assert -1 not in places and places == sorted(places), name


def test_only_the_old_site_build_hides_them():
    pages = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert pages.index("scripts/hide_weekly.py") < pages.index("mkdocs build")
    assert "weekly/index.md" in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
