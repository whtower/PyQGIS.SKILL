#!/usr/bin/env python3
"""报告 PyQGIS 官方 API 页面本地覆盖进度。"""

from __future__ import annotations

import collections
import pathlib
import argparse


ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGE_LIST = ROOT / "references/generated/api-page-list.txt"
API_ROOT = ROOT / "vendor/pyqgis-api/3.44"


def module_name(page: str) -> str:
    return page.split("/", 1)[0] if "/" in page else "."


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="报告 PyQGIS API 本地覆盖进度")
    parser.add_argument("--module", action="append", default=[], help="只报告指定模块，可重复")
    parser.add_argument("--missing-limit", type=int, default=40, help="最多显示多少个缺失页面，默认 40")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pages = [line.strip() for line in PAGE_LIST.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.module:
        modules = set(args.module)
        pages = [page for page in pages if module_name(page) in modules]
    downloaded = [page for page in pages if (API_ROOT / page).is_file()]
    missing = [page for page in pages if not (API_ROOT / page).is_file()]

    by_module: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for page in pages:
        by_module[module_name(page)][0] += 1
        if (API_ROOT / page).is_file():
            by_module[module_name(page)][1] += 1

    print(f"官方 API 页面总数: {len(pages)}")
    print(f"本地已下载页面: {len(downloaded)}")
    print(f"本地缺失页面: {len(missing)}")
    print("")
    print("| 模块 | 已下载 | 总数 | 覆盖率 |")
    print("| --- | ---: | ---: | ---: |")
    for module, (total, have) in sorted(by_module.items()):
        percent = have / total * 100 if total else 0
        print(f"| `{module}` | {have} | {total} | {percent:.1f}% |")

    print("")
    print(f"前 {args.missing_limit} 个缺失页面:")
    for page in missing[: args.missing_limit]:
        print(f"- {page}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
