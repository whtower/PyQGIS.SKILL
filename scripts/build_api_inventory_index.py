#!/usr/bin/env python3
"""从 PyQGIS Sphinx objects.inv 生成官方 API inventory 索引和页面清单。"""

from __future__ import annotations

import pathlib
import re
import zlib


ROOT = pathlib.Path(__file__).resolve().parents[1]
INV = ROOT / "vendor/pyqgis-api/3.44/objects.inv"
OUT = ROOT / "references/generated/api-inventory-index.md"
PAGE_LIST = ROOT / "references/generated/api-page-list.txt"


def parse_inventory() -> list[tuple[str, str, str, str]]:
    data = INV.read_bytes()
    lines = data.splitlines(keepends=True)
    header_end = 0
    for index, line in enumerate(lines):
        if line.startswith(b"# The remainder of this file is compressed"):
            header_end = index + 1
            break
    if not header_end:
        raise RuntimeError("objects.inv header 格式不符合 Sphinx inventory v2")
    payload = b"".join(lines[header_end:])
    text = zlib.decompress(payload).decode("utf-8", errors="replace")
    rows: list[tuple[str, str, str, str]] = []
    pattern = re.compile(r"^(.+?)\s+(\S+)\s+(-?\d+)\s+(\S+)\s+(.*)$")
    for line in text.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        name, domain_role, _priority, uri, display_name = match.groups()
        if "$" in uri:
            uri = uri.replace("$", name)
        rows.append((name, domain_role, uri, display_name))
    return rows


def main() -> int:
    rows = parse_inventory()
    pages = sorted(
        {
            uri.split("#", 1)[0]
            for _name, domain_role, uri, _display in rows
            if domain_role.startswith("py:") and (uri.endswith(".html") or ".html#" in uri)
        }
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# PyQGIS 官方 Inventory 索引",
        "",
        "此文件由 `scripts/build_api_inventory_index.py` 从 `vendor/pyqgis-api/3.44/objects.inv` 生成，用于发现官方 PyQGIS API 的类、方法和页面。",
        "",
        f"- inventory 条目数：{len(rows)}",
        f"- API 页面数：{len(pages)}",
        "",
        "| 名称 | 类型 | 页面 | 显示名 |",
        "| --- | --- | --- | --- |",
    ]
    for name, domain_role, uri, display_name in rows:
        if not domain_role.startswith("py:"):
            continue
        page = uri.split("#", 1)[0]
        safe_display = display_name.replace("|", "\\|")
        lines.append(f"| `{name}` | `{domain_role}` | `{page}` | {safe_display} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    PAGE_LIST.write_text("\n".join(pages) + "\n", encoding="utf-8")
    print(f"已生成 {OUT.relative_to(ROOT)}，inventory 条目 {len(rows)}，页面 {len(pages)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
