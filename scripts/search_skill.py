#!/usr/bin/env python3
"""检索 PyQGIS skill 的本地中文资料。"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys
from dataclasses import dataclass


ROOT = pathlib.Path(__file__).resolve().parents[1]
SEARCH_FILES = [
    ROOT / "SKILL.md",
    *sorted((ROOT / "references").glob("*.md")),
    *sorted((ROOT / "references/generated").glob("*.md")),
    *sorted((ROOT / "vendor/qgis-documentation").rglob("*.rst")),
    *sorted((ROOT / "vendor/pyqgis-api").rglob("*.html")),
]

ALIASES = {
    "插件": ["plugin", "plugins", "metadata.txt", "classFactory", "initGui", "unload"],
    "CLI": ["命令行", "desktop-cli", "qgis-cli", "JSON", "退出码"],
    "命令行": ["CLI", "qgis-cli", "QgsApplication", "JSON", "退出码"],
    "桌面端": ["CLI", "iface", "QgsMapCanvas", "QgsProject", "QgsApplication"],
    "封装": ["CLI", "命令族", "工具目录", "schema", "JSON"],
    "元数据": ["metadata.txt", "metadata"],
    "地图工具": ["QgsMapTool", "canvas", "QgsRubberBand", "QgsVertexMarker"],
    "画布": ["canvas", "QgsMapCanvas", "QgsMapTool"],
    "图层": ["layer", "QgsVectorLayer", "QgsRasterLayer"],
    "矢量": ["vector", "QgsVectorLayer", "QgsFeature"],
    "栅格": ["raster", "QgsRasterLayer"],
    "工程": ["project", "QgsProject"],
    "坐标": ["CRS", "QgsCoordinateReferenceSystem", "QgsCoordinateTransform"],
    "几何": ["geometry", "QgsGeometry", "QgsWkbTypes"],
    "表达式": ["expression", "QgsExpression", "QgsExpressionContext"],
    "处理": ["Processing", "processing.run", "QgsProcessingAlgorithm"],
    "后台": ["QgsTask", "task", "线程"],
    "任务": ["QgsTask", "feedback", "isCanceled"],
    "认证": ["QgsAuthManager", "Authentication"],
    "日志": ["QgsMessageLog", "messageBar"],
    "测试": ["qgis.testing", "start_app", "smoke"],
    "服务": ["QGIS Server", "server"],
    "发布": ["qgis-plugin-ci", "validator", "metadata.txt"],
    "布局": ["layout", "QgsLayoutExporter", "PDF", "SVG"],
    "渲染": ["QgsMapSettings", "render", "QgsLayoutExporter"],
    "沙箱": ["allowed-root", "output-root", "路径边界"],
    "官方资料": ["vendor", "QGIS-Documentation", "Cookbook"],
    "高级": ["advanced", "Layout", "Atlas", "Mesh", "Point Cloud", "Temporal"],
    "标注": ["labeling", "label", "QgsPalLayerSettings"],
    "样式": ["QML", "SLD", "renderer", "QgsSymbol"],
}


@dataclass(frozen=True)
class Match:
    file: str
    line: int
    score: int
    text: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="检索 PyQGIS skill 本地资料")
    parser.add_argument("query", nargs="*", help="检索词，支持中文主题和 API 名")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--list", action="store_true", help="列出可检索文件")
    parser.add_argument("--limit", type=int, default=20, help="最多返回条数，默认 20")
    parser.add_argument("--context", type=int, default=1, help="上下文行数，默认 1")
    return parser.parse_args()


def expand_terms(raw_terms: list[str]) -> list[str]:
    terms: list[str] = []
    for term in raw_terms:
        cleaned = term.strip()
        if not cleaned:
            continue
        terms.append(cleaned)
        terms.extend(ALIASES.get(cleaned, []))
    deduped: list[str] = []
    seen: set[str] = set()
    for term in terms:
        key = term.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(term)
    return deduped


def read_lines(path: pathlib.Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="ignore").splitlines()


def display_line(line: str) -> str:
    text = re.sub(r"<[^>]+>", " ", line)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 360:
        text = text[:357].rstrip() + "..."
    return text


def score_line(line: str, terms: list[str]) -> int:
    lower = line.lower()
    score = 0
    for term in terms:
        escaped = re.escape(term.lower())
        count = len(re.findall(escaped, lower))
        if count:
            score += count * (5 if term.startswith("Qgs") or "." in term else 2)
    return score


def source_boost(path: pathlib.Path) -> int:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "SKILL.md":
        return 40
    if rel.startswith("references/") and not rel.startswith("references/generated/"):
        return 50
    if rel.startswith("references/generated/"):
        return 20
    return 0


def path_boost(path: pathlib.Path, terms: list[str]) -> int:
    rel = path.relative_to(ROOT).as_posix().lower()
    stem = path.stem.lower()
    score = 0
    for term in terms:
        key = term.lower()
        if not key:
            continue
        if stem == key:
            score += 160 if term.startswith("Qgs") else 60
        elif key in rel:
            score += 90 if term.startswith("Qgs") else 20
    return score


def file_summary(lines: list[str]) -> str:
    for index, line in enumerate(lines):
        cleaned = display_line(line)
        if cleaned:
            return f"{index + 1}: {cleaned}"
    return "1: -"


def collect_context(lines: list[str], index: int, radius: int) -> str:
    start = max(0, index - radius)
    end = min(len(lines), index + radius + 1)
    return "\n".join(f"{i + 1}: {display_line(lines[i])}" for i in range(start, end) if display_line(lines[i]))


def search(terms: list[str], limit: int, context: int) -> list[Match]:
    matches: list[Match] = []
    for path in SEARCH_FILES:
        if not path.is_file():
            continue
        lines = read_lines(path)
        rel = path.relative_to(ROOT).as_posix()
        file_boost = path_boost(path, terms)
        if file_boost:
            matches.append(Match(rel, 1, file_boost + source_boost(path), file_summary(lines)))
        for index, line in enumerate(lines):
            score = score_line(line, terms)
            if score:
                matches.append(Match(rel, index + 1, score + file_boost + source_boost(path), collect_context(lines, index, context)))
    matches.sort(key=lambda item: (-item.score, item.file, item.line))
    return matches[:limit]


def main() -> int:
    args = parse_args()
    if args.list:
        for path in SEARCH_FILES:
            if path.is_file():
                print(path.relative_to(ROOT).as_posix())
        return 0

    terms = expand_terms(args.query)
    if not terms:
        print("请提供检索词，例如：python3 scripts/search_skill.py 插件 metadata", file=sys.stderr)
        return 2

    matches = search(terms, args.limit, args.context)
    if args.json:
        print(json.dumps([match.__dict__ for match in matches], ensure_ascii=False, indent=2))
    else:
        print("检索词：" + ", ".join(terms))
        if not matches:
            print("未找到匹配。")
            return 1
        for match in matches:
            print(f"\n## {match.file}:{match.line}  score={match.score}")
            print(match.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
