#!/usr/bin/env python3
"""Build dist/artifact.html for publishing as a Claude Artifact.

The host applies its own Content-Security-Policy, so the page's stricter
offline policy is removed here. Files exported from the page get it back.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH = (
    "單檔刷題器 Open Exam Studio：單選、複選、是非、計算、申論自評、模擬測驗、錯題複習與考點心智圖。"
    "可匯入自己的題庫 JSON，申論可請 Claude 批改。內建 6 題台灣職安衛示範題。Quiz and mock exam practice app."
)


def build(html):
    html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', "", html)
    if n != 1:
        raise SystemExit("expected exactly one CSP meta tag")
    html = html.replace(",viewport-fit=cover", "")  # the host app draws its own top bar
    return html.replace("</title>", f'</title>\n<meta name="claude:search" content="{SEARCH}">', 1)


if __name__ == "__main__":
    out = ROOT / "dist" / "artifact.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build((ROOT / "index.html").read_text("utf-8")), "utf-8")
    print(out)
