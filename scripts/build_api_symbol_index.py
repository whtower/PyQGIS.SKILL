#!/usr/bin/env python3
"""从本地 PyQGIS API HTML 和 Cookbook RST 生成符号级索引。"""

from __future__ import annotations

import html
import pathlib
import re


ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "references/generated/api-symbol-index.md"


def strip_tags(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_html_symbols(path: pathlib.Path) -> list[tuple[str, str, str]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    rel = path.relative_to(ROOT).as_posix()
    rows: list[tuple[str, str, str]] = []
    class_match = re.search(r"<h1>Class:\s*([^<]+)<", text)
    class_name = class_match.group(1).strip() if class_match else path.stem
    rows.append((class_name, rel, "类入口"))
    for match in re.finditer(r'<dt class="sig sig-object py" id="([^"]+)">(.*?)</dt>\s*<dd>(.*?)</dd>', text, re.S):
        symbol_id, signature_html, desc_html = match.groups()
        name = symbol_id.split(".")[-1]
        if name == class_name:
            continue
        signature = strip_tags(signature_html)
        desc = strip_tags(desc_html)
        summary = desc.split(". ")[0][:180] if desc else signature[:180]
        rows.append((f"{class_name}.{name}", rel, summary))
    return rows


def extract_rst_symbols(path: pathlib.Path) -> list[tuple[str, str, str]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    rel = path.relative_to(ROOT).as_posix()
    rows: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for symbol in re.findall(r"\bQgs[A-Za-z0-9_]+\b|\bprocessing\.[A-Za-z_]+\b|\b[a-z]+:[a-z0-9_]+\b", text):
        if symbol in seen:
            continue
        seen.add(symbol)
        rows.append((symbol, rel, "Cookbook 示例或说明中出现"))
    return rows


def main() -> int:
    rows: list[tuple[str, str, str]] = []
    for path in sorted((ROOT / "vendor/pyqgis-api").rglob("*.html")):
        rows.extend(extract_html_symbols(path))
    for path in sorted((ROOT / "vendor/qgis-documentation").rglob("*.rst")):
        rows.extend(extract_rst_symbols(path))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# PyQGIS API 符号索引",
        "",
        "此文件由 `scripts/build_api_symbol_index.py` 生成，聚合本地 PyQGIS API HTML 和 Cookbook RST 中的类、方法、算法 ID 与示例符号。",
        "",
        "| 符号 | 来源 | 摘要 |",
        "| --- | --- | --- |",
    ]
    for symbol, source, summary in sorted(rows, key=lambda item: (item[0].lower(), item[1])):
        safe_summary = summary.replace("|", "\\|")
        lines.append(f"| `{symbol}` | `{source}` | {safe_summary} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成 {OUT.relative_to(ROOT)}，符号 {len(rows)} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
