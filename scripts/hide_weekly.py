"""產生舊網站之前，把週報收起來：python scripts/hide_weekly.py

只給 .github/workflows/pages.yml 用，改的是當次執行的副本，不會寫回 repo。
週報的檔案要留在 repo，其他流程還會用。所以不要刪 docs/weekly，也不要改 mkdocs.yml。
要恢復公開：把 pages.yml 裡呼叫這支程式的那一行拿掉。
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

NAV = "  - 📰 資安週報: weekly/index.md\n"
PAGE = """---
title: 資安週報
description: 資安週報已停止公開
hide:
  - navigation
  - toc
search:
  exclude: true
---

# 資安週報

資安週報已停止公開。術語庫照常開放，請到[術語總覽](../glossary/index.md)。

<!-- weekly-reports -->
"""
# PAGE 最後那行是 docs_hooks.py 放週報清單的位置，少了會停止建站。檔案都拿掉了，放進去的是空清單。

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>資安週報 | Security Weekly TW</title>
    <link>https://glossary.astroicers.link/weekly/</link>
    <description>資安週報已停止公開</description>
    <language>zh-TW</language>
    <item>
      <title>資安週報已停止公開</title>
      <link>https://glossary.astroicers.link/weekly/</link>
      <guid isPermaLink="false">SEC-WEEKLY-CLOSED</guid>
      <description>這個 RSS 之後不會再有新的一期。</description>
    </item>
  </channel>
</rss>
"""


def hide(root: Path) -> int:
    """回傳拿掉幾期。找不到選單那一行就停下來，不發布。"""
    config = root / "mkdocs.yml"
    text = config.read_text(encoding="utf-8")
    if text.count(NAV) != 1:
        sys.exit("mkdocs.yml 的選單變了，找不到資安週報那一行，先不發布")
    config.write_text(text.replace(NAV, ""), encoding="utf-8")
    weekly = root / "docs" / "weekly"
    reports = [p for p in (weekly / "reports").rglob("*") if p.is_file()]
    for path in reports:
        path.unlink()
    (weekly / "index.md").write_text(PAGE, encoding="utf-8")
    (weekly / "feed.xml").write_text(FEED, encoding="utf-8")
    # 以前分享出去的連結會讀這張預覽圖，換成術語庫的
    shutil.copyfile(root / "docs/assets/og-image.png", root / "docs/assets/og-weekly.png")
    return len(reports)


if __name__ == "__main__":
    print("收起來的週報：", hide(Path(__file__).resolve().parent.parent))
