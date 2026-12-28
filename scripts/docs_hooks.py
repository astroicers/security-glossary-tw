"""MkDocs 建站時的兩個小動作：讓每一期週報找得到。

週報內文是 security-weekly-mcp 產生好的 HTML，放在 docs/weekly/reports/，MkDocs 只會原樣複製，
不會放進網站地圖。這裡讀那個資料夾：

1. 把週報清單直接寫進週報列表頁，不用等瀏覽器執行程式。
2. 把每一期加進 sitemap.xml。
"""

from __future__ import annotations

import html
import re
from pathlib import Path

LIST_MARKER = "<!-- weekly-reports -->"
LIST_PAGE = "weekly/index.md"
REPORTS_DIR = "weekly/reports"


def load_reports(docs_dir: str | Path) -> list[dict[str, str]]:
    """讀出每一期的編號和發布日期，最新的在前。"""
    reports = []
    for path in Path(docs_dir, REPORTS_DIR).glob("SEC-WEEKLY-*.html"):
        found = re.search(r"發布日期：(\d{4}-\d{2}-\d{2})", path.read_text(encoding="utf-8"))
        reports.append({"id": path.stem, "date": found.group(1) if found else ""})
    return sorted(reports, key=lambda r: (r["date"], r["id"]), reverse=True)


def report_label(report_id: str) -> str:
    """SEC-WEEKLY-2026-52 是「2026 年第 52 週」，SEC-WEEKLY-2026-42-51 是跨週的總整理。"""
    found = re.fullmatch(r"SEC-WEEKLY-(\d{4})-(\d+)(?:-(\d+))?", report_id)
    if not found:
        return report_id
    year, start, end = found.groups()
    if end:
        return f"{year} 年第 {int(start)} 至 {int(end)} 週總整理"
    return f"{year} 年第 {int(start)} 週"


def report_cards(reports: list[dict[str, str]]) -> str:
    # target="_self"：週報不是 Material 的版型。網址在網站地圖裡時，navigation.instant 只會換掉
    # 部分內容，畫面會壞掉；有 target 的連結它不會攔，照一般方式換頁。
    cards = [
        f'<a href="reports/{html.escape(r["id"])}.html" class="report-card" target="_self">'
        f'<div class="report-id">{html.escape(r["id"])}</div>'
        f'<div class="report-title">{html.escape(report_label(r["id"]))}</div>'
        f'<div class="report-date">{r["date"]}</div></a>'
        for r in reports
    ]
    return '<div class="report-grid">\n' + "\n".join(cards) + "\n</div>"


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri != LIST_PAGE:
        return markdown
    if LIST_MARKER not in markdown:
        raise ValueError(f"{LIST_PAGE} 找不到 {LIST_MARKER}，週報清單放不進去")
    return markdown.replace(LIST_MARKER, report_cards(load_reports(config["docs_dir"])))


def on_post_template(output_content, template_name, config):
    if template_name != "sitemap.xml":
        return output_content
    base = config["site_url"].rstrip("/")
    locs = [f"{base}/{REPORTS_DIR}/{r['id']}.html" for r in load_reports(config["docs_dir"])]
    urls = "\n".join(f"    <url>\n         <loc>{html.escape(loc)}</loc>\n    </url>" for loc in locs)
    return output_content.replace("</urlset>", f"{urls}\n</urlset>")
