#!/usr/bin/env python3
"""从 vendor 本地资料生成可检索目录索引。"""

from __future__ import annotations

import pathlib
import re


ROOT = pathlib.Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor"
OUT = ROOT / "references/generated/local-source-index.md"


def title_from_rst(text: str, fallback: str) -> str:
    lines = text.splitlines()
    for index in range(len(lines) - 1):
        line = lines[index].strip()
        underline = lines[index + 1].strip()
        if line and underline and set(underline) <= set("=-~^\"'`:#*+") and len(underline) >= len(line):
            return line
    return fallback


def extract_terms(text: str) -> list[str]:
    candidates = re.findall(r"\bQgs[A-Za-z0-9_]+\b|\bprocessing\.[A-Za-z_]+\b|\b[a-z]+:[a-z0-9_]+\b", text)
    seen: set[str] = set()
    terms: list[str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            terms.append(item)
    return terms[:20]


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 本地官方资料索引",
        "",
        "此文件由 `scripts/build_source_index.py` 生成，索引 `vendor/` 下的 QGIS 官方/公开资料本地副本。",
        "",
        "| 文件 | 标题 | 关键词/API |",
        "| --- | --- | --- |",
    ]
    for path in sorted(VENDOR.rglob("*")):
        if not path.is_file() or path.name == "SOURCE_MANIFEST.md":
            continue
        if path.suffix.lower() not in {".rst", ".html", ".md"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(ROOT).as_posix()
        title = title_from_rst(text, path.stem)
        terms = ", ".join(extract_terms(text)) or "-"
        lines.append(f"| `{rel}` | {title} | {terms} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成 {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
