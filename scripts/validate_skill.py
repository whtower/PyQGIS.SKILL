#!/usr/bin/env python3
"""验证 PyQGIS skill 的结构、本地化、API 覆盖和检索能力。"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
API_ROOT = ROOT / "vendor/pyqgis-api/3.44"
DOC_ROOT = ROOT / "vendor/qgis-documentation"

REQUIRED_FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "references/developer-playbooks.md",
    "references/core-patterns.md",
    "references/plugin-development.md",
    "references/testing-debugging.md",
    "references/server-processing.md",
    "references/desktop-cli-architecture.md",
    "references/desktop-operation-capability-matrix.md",
    "references/cli-command-catalog.md",
    "references/cli-runtime-safety.md",
    "references/mcp-service-architecture.md",
    "references/advanced-capabilities.md",
    "references/generated/local-source-index.md",
    "references/generated/api-inventory-index.md",
    "references/generated/api-page-list.txt",
    "references/generated/api-symbol-index.md",
    "references/official-sources.md",
    "references/cookbook-3.44-local.md",
    "references/api-index.md",
    "scripts/search_skill.py",
    "scripts/fetch_public_sources.py",
    "scripts/build_api_inventory_index.py",
    "scripts/report_coverage.py",
    "scripts/report_documentation_coverage.py",
]

REQUIRED_TERMS = [
    "QgsApplication",
    "QgsProject",
    "QgsVectorLayer",
    "QgsRasterLayer",
    "QgsMapTool",
    "QgsMapCanvas",
    "QgsRubberBand",
    "QgsVertexMarker",
    "QgsProcessingAlgorithm",
    "QgsProcessingProvider",
    "QgsProcessingParameterFeatureSource",
    "QgsProcessingParameterFeatureSink",
    "QgsTask",
    "QgsSettings",
    "QgsMessageLog",
    "QgsLayoutExporter",
    "QgsMapSettings",
    "QgsMapRendererParallelJob",
    "QgsLayoutAtlas",
    "QgsLayoutItemLegend",
    "QgsExpression",
    "QgsExpressionContext",
    "QgsCoordinateReferenceSystem",
    "QgsCoordinateTransform",
    "QgsLayerTreeGroup",
    "QgsAuthManager",
    "QgsRasterDataProvider",
    "QgsVectorFileWriter",
    "QgsRasterFileWriter",
    "QgsProviderRegistry",
    "QgsPalLayerSettings",
    "QgsSingleSymbolRenderer",
    "QgsRuleBasedRenderer",
    "QgsVectorLayerSimpleLabeling",
    "QgsTextFormat",
    "QgsMeshLayer",
    "QgsPointCloudLayer",
    "QgsVectorTileLayer",
    "QgsProjectTimeSettings",
    "QgsFeatureRequest",
    "QgsSpatialIndex",
    "QgsGeometry",
    "classFactory",
    "metadata.txt",
    "initGui",
    "unload",
    "startup.py",
    "qgis.PyQt",
    "Plugin Reloader",
    "qgis-plugin-ci",
    "python3 ",
    "QGIS Server",
    "CLI",
    "命令行",
    "qgis-cli",
    "JSON",
    "退出码",
    "allowed-root",
    "output-root",
    "MCP",
    "MCP tool",
    "worker",
    "task_id",
    "vendor/",
    "Atlas",
    "Mesh",
    "Point Cloud",
    "Temporal",
    "https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/index.html",
    "https://github.com/qgis/QGIS-Documentation/tree/master",
]

REQUIRED_CHINESE_TERMS = [
    "本地检索",
    "二次开发",
    "插件",
    "矢量",
    "栅格",
    "几何",
    "坐标",
    "表达式",
    "后台任务",
    "认证",
    "测试",
    "发布",
    "官方资料",
    "桌面端",
    "能力矩阵",
    "命令目录",
    "路径边界",
    "高级能力",
    "符号索引",
    "官方 API inventory",
    "服务架构",
    "工具",
    "会话",
]

ALLOWED_ENGLISH_LINES = (
    "---",
    "name:",
    "description:",
    "http",
    "```",
    "|",
    "- `",
    "from ",
    "class ",
    "def ",
    "return ",
    "self.",
    "Qgs",
    "PyQGIS",
    "QGIS",
    "Processing",
    "Plugin",
    "metadata",
    "initGui",
    "unload",
    "classFactory",
    "python3 ",
    "qgs ",
    "qgs.",
    "project ",
    "project.",
    "layer ",
    "layer.",
    "feature",
    "settings ",
    "settings.",
    "iface.",
    "action",
    "app ",
    "request ",
    "features ",
    "index ",
    "result ",
    "buffered ",
    "context",
    "feedback",
    "pass",
    "finally:",
    "if ",
    "raise ",
    "with ",
    "for ",
    "\"",
    "my_",
    "__",
    "mainPlugin",
    "resources",
    "form.",
    "test/",
    "i18n/",
    "LICENSE",
    "[",
    "name=",
    "description=",
    "version=",
    "qgis",
    "author=",
    "email=",
    "category=",
    "INPUT",
    "OUTPUT",
    "is_",
    "PYTHON_",
    "My",
    "AccessControl",
)


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def has_chinese(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def validate_structure() -> None:
    for relative in REQUIRED_FILES:
        path = ROOT / relative
        if not path.is_file():
            fail(f"缺少必要文件: {relative}")

    skill = read("SKILL.md")
    match = re.match(r"---\n(.*?)\n---\n", skill, re.S)
    if not match:
        fail("SKILL.md frontmatter 格式错误")
    frontmatter = match.group(1)
    if "name: pyqgis-development" not in frontmatter:
        fail("SKILL.md 必须使用 name: pyqgis-development")
    if "description:" not in frontmatter or "QGIS" not in frontmatter:
        fail("SKILL.md description 必须覆盖 QGIS 触发场景")
    if "scripts/search_skill.py" not in skill:
        fail("SKILL.md 必须说明本地检索脚本")


def validate_coverage() -> None:
    combined = "\n".join(
        path.read_text(encoding="utf-8")
        for path in [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))]
    )
    for term in REQUIRED_TERMS:
        if term not in combined:
            fail(f"缺少 API/来源覆盖: {term}")
    for term in REQUIRED_CHINESE_TERMS:
        if term not in combined:
            fail(f"缺少中文主题覆盖: {term}")


def validate_localization() -> None:
    checked_files = [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))]
    for path in checked_files:
        text = path.read_text(encoding="utf-8")
        if not has_chinese(text):
            fail(f"文件没有中文内容: {path.relative_to(ROOT)}")
        for number, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            normalized = stripped.lstrip("#").strip()
            if re.search(r"[A-Za-z]{4,}", normalized) and not has_chinese(normalized):
                if "http://" in stripped or "https://" in stripped:
                    continue
                if "`" in normalized:
                    continue
                if not normalized.startswith(ALLOWED_ENGLISH_LINES):
                    fail(f"疑似未本地化行: {path.relative_to(ROOT)}:{number}: {stripped}")


def validate_openai_yaml() -> None:
    openai_yaml = read("agents/openai.yaml")
    if "$pyqgis-development" not in openai_yaml:
        fail("agents/openai.yaml default_prompt 必须提到 $pyqgis-development")


def validate_search() -> None:
    probes = [
        ["插件", "metadata"],
        ["QgsVectorLayer", "编辑"],
        ["后台任务"],
        ["Processing", "provider"],
        ["QGIS", "Server"],
        ["CLI", "命令行"],
        ["layout", "QgsLayoutExporter"],
        ["allowed-root", "路径边界"],
        ["MCP", "tool", "schema"],
        ["高级", "Point Cloud"],
        ["标注", "QgsPalLayerSettings"],
        ["栅格", "QgsRasterFileWriter"],
        ["时态", "QgsProjectTimeSettings"],
        ["QgsProcessingAlgorithm", "createInstance"],
    ]
    for probe in probes:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/search_skill.py"), *probe, "--limit", "3"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if result.returncode != 0:
            fail(f"检索失败 {probe}: {result.stderr or result.stdout}")
        if "## " not in result.stdout:
            fail(f"检索没有返回结果 {probe}")


def validate_vendor_sources() -> None:
    vendor = ROOT / "vendor"
    if not vendor.is_dir():
        fail("缺少 vendor 本地资料目录")
    if not (vendor / "qgis-documentation/pyqgis_developer_cookbook/index.rst").is_file():
        fail("缺少 PyQGIS Cookbook index.rst 本地副本")
    rst_list = ROOT / "references/generated/qgis-documentation-rst-list.txt"
    if not rst_list.is_file():
        fail("缺少 QGIS Documentation 官方 RST 清单")
    official_rst_pages = [line.strip() for line in rst_list.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(official_rst_pages) < 300:
        fail(f"QGIS Documentation 官方 RST 清单太少: {len(official_rst_pages)}")
    missing_rst_pages = [page for page in official_rst_pages if not (DOC_ROOT / page).is_file()]
    if missing_rst_pages:
        fail(f"QGIS Documentation RST 未全量下载，缺少: {missing_rst_pages[0]}")
    if not (vendor / "pyqgis-api/3.44/objects.inv").is_file():
        fail("缺少 PyQGIS API objects.inv 本地副本")
    api_html_files = list((vendor / "pyqgis-api").rglob("*.html"))
    required_api_files = [
        "core/QgsVectorFileWriter.html",
        "core/QgsRasterFileWriter.html",
        "core/QgsDataSourceUri.html",
        "core/QgsVectorDataProvider.html",
        "core/QgsRasterDataProvider.html",
        "core/QgsSingleSymbolRenderer.html",
        "core/QgsRuleBasedRenderer.html",
        "core/QgsPalLayerSettings.html",
        "core/QgsVectorLayerSimpleLabeling.html",
        "core/QgsTextFormat.html",
        "core/QgsLayoutAtlas.html",
        "core/QgsLayoutItemLegend.html",
        "core/QgsMeshLayer.html",
        "core/QgsPointCloudLayer.html",
        "core/QgsVectorTileLayer.html",
        "core/QgsProjectTimeSettings.html",
    ]
    for relative in required_api_files:
        if not (vendor / "pyqgis-api/3.44" / relative).is_file():
            fail(f"缺少关键 PyQGIS API 本地副本: {relative}")
    if not (ROOT / "references/generated/api-symbol-index.md").is_file():
        fail("缺少 API 符号索引")
    symbol_index = (ROOT / "references/generated/api-symbol-index.md").read_text(encoding="utf-8")
    symbol_rows = sum(1 for line in symbol_index.splitlines() if line.startswith("| `"))
    if symbol_rows < 25000:
        fail(f"API 符号索引条目太少: {symbol_rows}")
    inventory_index = (ROOT / "references/generated/api-inventory-index.md").read_text(encoding="utf-8")
    if "inventory 条目数：40542" not in inventory_index:
        fail("API inventory 索引未反映官方 objects.inv 的完整条目数")
    page_list_rows = (ROOT / "references/generated/api-page-list.txt").read_text(encoding="utf-8").splitlines()
    if len(page_list_rows) < 2000:
        fail(f"API inventory 页面清单太少: {len(page_list_rows)}")
    missing_pages = [page for page in page_list_rows if not (API_ROOT / page).is_file()]
    if missing_pages:
        fail(f"本地 PyQGIS API HTML 未全量下载: 缺少 {missing_pages[0]}")
    pages_by_module: dict[str, list[str]] = {}
    for page in page_list_rows:
        module = page.split("/", 1)[0] if "/" in page else "."
        pages_by_module.setdefault(module, []).append(page)
    expected_full_modules = ["_3d", "analysis", "core", "gui", "processing", "server"]
    for module in expected_full_modules:
        pages = pages_by_module.get(module, [])
        missing = [page for page in pages if not (API_ROOT / page).is_file()]
        if missing:
            fail(f"{module} 模块未完整下载，缺少: {missing[0]}")
    manifest = vendor / "SOURCE_MANIFEST.md"
    if not manifest.is_file():
        fail("缺少 vendor/SOURCE_MANIFEST.md")


def main() -> int:
    validate_structure()
    validate_coverage()
    validate_localization()
    validate_openai_yaml()
    validate_search()
    validate_vendor_sources()
    print("OK: PyQGIS skill 已通过结构、本地化、API 覆盖和检索验证")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
