#!/usr/bin/env python3
"""下载 PyQGIS skill 使用的官方/公开资料到本地 vendor 目录。"""

from __future__ import annotations

import pathlib
import json
import subprocess
import sys
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed


ROOT = pathlib.Path(__file__).resolve().parents[1]
DOC_BASE = "https://raw.githubusercontent.com/qgis/QGIS-Documentation/master/docs"
DOC_TREE_API = "https://api.github.com/repos/qgis/QGIS-Documentation/git/trees/master?recursive=1"
COOKBOOK_BASE = f"{DOC_BASE}/pyqgis_developer_cookbook"
API_BASE = "https://qgis.org/pyqgis/3.44"
INVENTORY_PAGE_LIST = ROOT / "references/generated/api-page-list.txt"
FAILED_PAGE_LIST = ROOT / "references/generated/api-download-failures.txt"
DOC_TREE_CACHE = ROOT / "references/generated/qgis-documentation-rst-list.txt"

COOKBOOK_FILES = [
    "index.rst",
    "intro.rst",
    "loadproject.rst",
    "loadlayer.rst",
    "legend.rst",
    "raster.rst",
    "vector.rst",
    "geometry.rst",
    "crs.rst",
    "canvas.rst",
    "composer.rst",
    "expressions.rst",
    "settings.rst",
    "communicating.rst",
    "authentication.rst",
    "tasks.rst",
    "processing.rst",
    "pluginlayer.rst",
    "network_analysis.rst",
    "server.rst",
    "cheat_sheet.rst",
    "plugins/plugins.rst",
    "plugins/ide_debugging.rst",
    "plugins/releasing.rst",
]

REQUIRED_API_FILES = [
    "core/QgsApplication.html",
    "core/QgsProject.html",
    "core/QgsVectorLayer.html",
    "core/QgsRasterLayer.html",
    "core/QgsMeshLayer.html",
    "core/QgsPointCloudLayer.html",
    "core/QgsVectorTileLayer.html",
    "core/QgsGeometry.html",
    "core/QgsFeature.html",
    "core/QgsField.html",
    "core/QgsFields.html",
    "core/QgsFeatureRequest.html",
    "core/QgsSpatialIndex.html",
    "core/QgsVectorLayerUtils.html",
    "core/QgsDataSourceUri.html",
    "core/QgsVectorDataProvider.html",
    "core/QgsRasterDataProvider.html",
    "core/QgsVectorFileWriter.html",
    "core/QgsRasterFileWriter.html",
    "core/QgsProviderRegistry.html",
    "core/QgsCoordinateReferenceSystem.html",
    "core/QgsCoordinateTransform.html",
    "core/QgsDistanceArea.html",
    "core/QgsExpression.html",
    "core/QgsExpressionContext.html",
    "core/QgsExpressionContextUtils.html",
    "core/QgsProcessingAlgorithm.html",
    "core/QgsProcessingProvider.html",
    "core/QgsProcessingContext.html",
    "core/QgsProcessingFeedback.html",
    "core/QgsProcessingParameterFeatureSource.html",
    "core/QgsProcessingParameterFeatureSink.html",
    "core/QgsProcessingParameterVectorLayer.html",
    "core/QgsProcessingParameterRasterLayer.html",
    "core/QgsProcessingParameterNumber.html",
    "core/QgsProcessingParameterDistance.html",
    "core/QgsProcessingParameterEnum.html",
    "core/QgsProcessingParameterField.html",
    "core/QgsProcessingParameterFileDestination.html",
    "core/QgsProcessingOutputLayerDefinition.html",
    "core/QgsProcessingRegistry.html",
    "core/QgsTask.html",
    "core/QgsTaskManager.html",
    "core/QgsSettings.html",
    "core/QgsMessageLog.html",
    "core/QgsMapSettings.html",
    "core/QgsMapRendererParallelJob.html",
    "core/QgsMapRendererSequentialJob.html",
    "core/QgsPrintLayout.html",
    "core/QgsLayoutManager.html",
    "core/QgsLayoutExporter.html",
    "core/QgsLayoutItemMap.html",
    "core/QgsLayoutAtlas.html",
    "core/QgsLayoutItemLabel.html",
    "core/QgsLayoutItemLegend.html",
    "core/QgsLayoutItemScaleBar.html",
    "core/QgsLayoutItemPicture.html",
    "core/QgsSymbol.html",
    "core/QgsMarkerSymbol.html",
    "core/QgsCategorizedSymbolRenderer.html",
    "core/QgsGraduatedSymbolRenderer.html",
    "core/QgsSingleSymbolRenderer.html",
    "core/QgsRuleBasedRenderer.html",
    "core/QgsRendererCategory.html",
    "core/QgsRendererRange.html",
    "core/QgsPalLayerSettings.html",
    "core/QgsVectorLayerSimpleLabeling.html",
    "core/QgsTextFormat.html",
    "core/QgsRasterRenderer.html",
    "core/QgsSingleBandPseudoColorRenderer.html",
    "core/QgsPalettedRasterRenderer.html",
    "core/QgsRasterBandStats.html",
    "core/QgsLayerTreeGroup.html",
    "core/QgsLayerTreeLayer.html",
    "core/QgsAuthManager.html",
    "core/QgsProjectTimeSettings.html",
    "core/QgsDateTimeRange.html",
    "core/QgsTemporalController.html",
    "gui/QgsMapCanvas.html",
    "gui/QgsMapTool.html",
    "gui/QgsRubberBand.html",
    "gui/QgsVertexMarker.html",
    "analysis/QgsRasterCalculator.html",
    "_3d/Qgs3DMapSettings.html",
]

OPTIONAL_API_FILES = [
    "core/QgsAuthMethodConfig.html",
    "core/QgsNetworkAccessManager.html",
    "core/QgsEditFormConfig.html",
    "core/QgsEditorWidgetSetup.html",
    "core/QgsFieldConstraints.html",
    "core/QgsDefaultValue.html",
    "core/QgsRelation.html",
    "core/QgsRelationManager.html",
    "gui/QgsMapLayerConfigWidget.html",
    "gui/QgsDockWidget.html",
    "server/QgsAccessControl.html",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="下载 PyQGIS skill 本地资料")
    parser.add_argument("--include-optional", action="store_true", help="同时尝试下载可选 API 页面")
    parser.add_argument("--from-inventory", action="store_true", help="按官方 inventory 页面清单继续补齐 API HTML")
    parser.add_argument("--docs-tree", action="store_true", help="按 GitHub 官方文档树下载 docs/*.rst")
    parser.add_argument("--docs-limit", type=int, default=0, help="本次最多下载多少个 docs/*.rst，0 表示不限制")
    parser.add_argument("--docs-prefix", action="append", default=[], help="只下载指定 docs/ 子目录，可重复，如 pyqgis_developer_cookbook/developers_guide")
    parser.add_argument("--inventory-limit", type=int, default=100, help="本次最多下载多少个 inventory 页面，默认 100")
    parser.add_argument("--module", action="append", default=[], help="只下载指定 API 模块，可重复，如 core/gui/analysis/server/processing/_3d")
    parser.add_argument("--max-time", type=int, default=25, help="单个下载最大秒数，默认 25")
    parser.add_argument("--workers", type=int, default=1, help="inventory 下载并发数，默认 1")
    parser.add_argument("--skip-known-failures", action="store_true", help="跳过之前下载失败的 inventory 页面")
    return parser.parse_args()


def fetch(url: str, dest: pathlib.Path, max_time: int) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 200:
        return True
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    cmd = ["curl", "-L", "--fail", "--retry", "1", "--connect-timeout", "10", "--max-time", str(max_time)]
    if tmp.is_file() and tmp.stat().st_size > 0:
        cmd.extend(["-C", "-"])
    cmd.extend([url, "-o", str(tmp)])
    result = subprocess.run(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        print(f"下载失败: {url}\n{result.stderr}", file=sys.stderr)
        return False
    tmp.replace(dest)
    return True


def fetch_text(url: str, max_time: int) -> str | None:
    cmd = ["curl", "-L", "--fail", "--connect-timeout", "10", "--max-time", str(max_time), url]
    result = subprocess.run(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        print(f"下载失败: {url}\n{result.stderr}", file=sys.stderr)
        return None
    return result.stdout


def write_manifest() -> None:
    manifest = ROOT / "vendor" / "SOURCE_MANIFEST.md"
    lines = [
        "# 本地资料清单",
        "",
        "此目录保存从 QGIS 官方/公开资料下载的本地副本，用于离线检索和 skill 维护。",
        "",
    ]
    paths = sorted(path for path in (ROOT / "vendor").rglob("*") if path.is_file() and path.name != "SOURCE_MANIFEST.md")
    for path in paths:
        lines.append(f"- `{path.relative_to(ROOT).as_posix()}`")
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")


def known_failures() -> set[str]:
    if not FAILED_PAGE_LIST.is_file():
        return set()
    return {line.strip() for line in FAILED_PAGE_LIST.read_text(encoding="utf-8").splitlines() if line.strip()}


def record_failures(filenames: list[str]) -> None:
    if not filenames:
        return
    failures = known_failures()
    failures.update(filenames)
    FAILED_PAGE_LIST.parent.mkdir(parents=True, exist_ok=True)
    FAILED_PAGE_LIST.write_text("\n".join(sorted(failures)) + "\n", encoding="utf-8")


def documentation_rst_pages(limit: int, prefixes: list[str], max_time: int) -> list[str]:
    if DOC_TREE_CACHE.is_file():
        all_pages = [line.strip() for line in DOC_TREE_CACHE.read_text(encoding="utf-8").splitlines() if line.strip()]
    else:
        payload = fetch_text(DOC_TREE_API, max_time)
        if payload is None:
            return []
        data = json.loads(payload)
        all_pages = sorted(
            item["path"].removeprefix("docs/")
            for item in data.get("tree", [])
            if item.get("type") == "blob"
            and item.get("path", "").startswith("docs/")
            and item.get("path", "").endswith(".rst")
        )
        DOC_TREE_CACHE.parent.mkdir(parents=True, exist_ok=True)
        DOC_TREE_CACHE.write_text("\n".join(all_pages) + "\n", encoding="utf-8")

    prefix_filter = tuple(prefix.strip("/") + "/" for prefix in prefixes if prefix.strip("/"))
    selected: list[str] = []
    for page in all_pages:
        if prefix_filter and not page.startswith(prefix_filter):
            continue
        dest = ROOT / "vendor/qgis-documentation" / page
        if dest.is_file() and dest.stat().st_size > 200:
            continue
        selected.append(page)
        if limit and len(selected) >= limit:
            break
    return selected


def inventory_pages(limit: int, modules: list[str], skip_failures: bool) -> list[str]:
    if not INVENTORY_PAGE_LIST.is_file():
        return []
    module_filter = set(modules)
    failures = known_failures() if skip_failures else set()
    selected: list[str] = []
    for line in INVENTORY_PAGE_LIST.read_text(encoding="utf-8").splitlines():
        page = line.strip()
        if not page or not page.endswith(".html"):
            continue
        if module_filter and page.split("/", 1)[0] not in module_filter:
            continue
        if page in failures:
            continue
        dest = ROOT / "vendor/pyqgis-api/3.44" / page
        if dest.is_file() and dest.stat().st_size > 200:
            continue
        selected.append(page)
        if len(selected) >= limit:
            break
    return selected


def fetch_inventory_pages(filenames: list[str], max_time: int, workers: int) -> tuple[list[pathlib.Path], list[str]]:
    if workers <= 1:
        downloaded: list[pathlib.Path] = []
        failures: list[str] = []
        for filename in filenames:
            dest = ROOT / "vendor/pyqgis-api/3.44" / filename
            if fetch(f"{API_BASE}/{filename}", dest, max_time):
                downloaded.append(dest)
            else:
                failures.append(filename)
        return downloaded, failures

    downloaded = []
    failures: list[str] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_page = {}
        for filename in filenames:
            dest = ROOT / "vendor/pyqgis-api/3.44" / filename
            future = executor.submit(fetch, f"{API_BASE}/{filename}", dest, max_time)
            future_to_page[future] = (filename, dest)
        for future in as_completed(future_to_page):
            filename, dest = future_to_page[future]
            if future.result():
                downloaded.append(dest)
            else:
                failures.append(filename)
    return downloaded, failures


def main() -> int:
    args = parse_args()
    downloaded: list[pathlib.Path] = []
    failures = 0
    optional_failures = 0
    for filename in COOKBOOK_FILES:
        dest = ROOT / "vendor/qgis-documentation/pyqgis_developer_cookbook" / filename
        if fetch(f"{COOKBOOK_BASE}/{filename}", dest, args.max_time):
            downloaded.append(dest)
        else:
            failures += 1
    for filename in REQUIRED_API_FILES:
        dest = ROOT / "vendor/pyqgis-api/3.44" / filename
        if fetch(f"{API_BASE}/{filename}", dest, args.max_time):
            downloaded.append(dest)
        else:
            failures += 1
    if args.include_optional:
        for filename in OPTIONAL_API_FILES:
            dest = ROOT / "vendor/pyqgis-api/3.44" / filename
            if fetch(f"{API_BASE}/{filename}", dest, args.max_time):
                downloaded.append(dest)
            else:
                optional_failures += 1
    if args.from_inventory:
        inventory_downloads, inventory_failures = fetch_inventory_pages(
            inventory_pages(args.inventory_limit, args.module, args.skip_known_failures),
            args.max_time,
            args.workers,
        )
        downloaded.extend(inventory_downloads)
        record_failures(inventory_failures)
        optional_failures += len(inventory_failures)
    if args.docs_tree:
        doc_pages = documentation_rst_pages(args.docs_limit, args.docs_prefix, args.max_time)
        for filename in doc_pages:
            dest = ROOT / "vendor/qgis-documentation" / filename
            if fetch(f"{DOC_BASE}/{filename}", dest, args.max_time):
                downloaded.append(dest)
            else:
                optional_failures += 1
    write_manifest()
    print(f"已下载 {len(downloaded)} 个文件，关键失败 {failures} 个，可选失败 {optional_failures} 个")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
