"""術語頁的網頁標題要同時有英文和中文。"""

import importlib.util
from pathlib import Path

import yaml

_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_docs.py"
_spec = importlib.util.spec_from_file_location("build_docs", _PATH)
build_docs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_docs)


def _front_matter(term: dict) -> dict:
    page = build_docs.generate_term_markdown(term, {}, set())
    return yaml.safe_load(page.split("---")[1])


def test_title_has_both_names():
    term = {"id": "access_log", "term_en": "Access Log", "term_zh": "存取日誌"}
    assert _front_matter(term)["title"] == "Access Log 存取日誌"
    assert "\n# Access Log\n" in build_docs.generate_term_markdown(term, {}, set())


def test_title_does_not_repeat_same_name():
    assert build_docs.term_page_title({"term_en": "Mimikatz", "term_zh": "Mimikatz"}) == "Mimikatz"
    lockbit = {"term_en": "LockBit", "term_zh": "LockBit 勒索軟體"}
    assert build_docs.term_page_title(lockbit) == "LockBit 勒索軟體"


def test_every_term_has_a_readable_title():
    for term in build_docs.load_all_terms():
        title = _front_matter(term)["title"]
        assert title == build_docs.term_page_title(term)
        assert term["term_en"].strip() in title and term["term_zh"].strip() in title
