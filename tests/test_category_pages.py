"""分類頁和術語頁不能搶同一個網址。"""

import importlib.util
import re
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_docs", _ROOT / "scripts" / "build_docs.py")
build_docs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_docs)


def test_category_page_avoids_term_with_same_id():
    assert build_docs.category_page_name("malware", {"malware", "apt"}) == "malware_category"
    assert build_docs.category_page_name("compliance", {"malware"}) == "compliance"


def test_glossary_index_links_to_category_page():
    terms = [{"id": "malware", "category": "malware"}, {"id": "gdpr", "category": "compliance"}]
    index = build_docs.generate_glossary_index(terms, {})
    assert "(malware_category.md)" in index
    assert "(compliance.md)" in index


def test_nav_category_pages_match_generated_names():
    terms = build_docs.load_all_terms()
    ids = {term["id"] for term in terms}
    names = {build_docs.category_page_name(t.get("category", "other"), ids) for t in terms}
    nav = set(re.findall(r"glossary/(\w+)\.md", (_ROOT / "mkdocs.yml").read_text("utf-8")))
    assert nav - {"index"} == names
