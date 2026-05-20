#!/usr/bin/env python3
"""报告 QGIS Documentation 官方 RST 本地覆盖率。"""

from __future__ import annotations

import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[1]
RST_LIST = ROOT / "references/generated/qgis-documentation-rst-list.txt"
DOC_ROOT = ROOT / "vendor/qgis-documentation"


def main() -> int:
    if not RST_LIST.is_file():
        print("缺少 references/generated/qgis-documentation-rst-list.txt")
        return 1
    pages = [line.strip() for line in RST_LIST.read_text(encoding="utf-8").splitlines() if line.strip()]
    local = [page for page in pages if (DOC_ROOT / page).is_file()]
    missing = [page for page in pages if not (DOC_ROOT / page).is_file()]
    print(f"官方 RST 页面总数: {len(pages)}")
    print(f"本地已下载 RST: {len(local)}")
    print(f"本地缺失 RST: {len(missing)}")
    print()
    by_top: dict[str, list[str]] = {}
    for page in pages:
        top = page.split("/", 1)[0]
        by_top.setdefault(top, []).append(page)
    print("| 文档目录 | 已下载 | 总数 | 覆盖率 |")
    print("| --- | ---: | ---: | ---: |")
    for top, top_pages in sorted(by_top.items()):
        downloaded = sum(1 for page in top_pages if (DOC_ROOT / page).is_file())
        total = len(top_pages)
        pct = downloaded / total * 100 if total else 0
        print(f"| `{top}` | {downloaded} | {total} | {pct:.1f}% |")
    print()
    print("前 40 个缺失 RST:")
    for page in missing[:40]:
        print(f"- {page}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
