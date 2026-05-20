# 官方资料来源

本文件记录本 skill 的官方依据和本地化边界。

## 权威入口

- QGIS Documentation 仓库：<https://github.com/qgis/QGIS-Documentation/tree/master>
- PyQGIS Cookbook 3.44：<https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/index.html>
- 开发 Python 插件：<https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/plugins/plugins.html>
- PyQGIS Python API：<https://qgis.org/pyqgis/>
- QGIS 测试指南：<https://docs.qgis.org/3.44/en/docs/developers_guide/unittesting.html>

## 3.44 Cookbook 章节映射

| 主题 | 3.44 URL |
| --- | --- |
| 介绍、控制台、启动脚本、独立程序 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/intro.html> |
| 加载工程 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/loadproject.html> |
| 加载图层 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/loadlayer.html> |
| 图层树/目录 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/legend.html> |
| 栅格图层 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/raster.html> |
| 矢量图层和编辑 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/vector.html> |
| 几何 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/geometry.html> |
| CRS 和坐标转换 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/crs.html> |
| 地图画布 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/canvas.html> |
| 地图渲染和布局 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/composer.html> |
| 表达式、过滤、值计算 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/expressions.html> |
| 设置 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/settings.html> |
| 用户通信、消息、日志 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/communicating.html> |
| 认证基础设施 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/authentication.html> |
| 后台任务 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/tasks.html> |
| 桌面插件和 IDE 调试 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/plugins/plugins.html> |
| Processing 插件 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/processing.html> |
| 插件图层 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/pluginlayer.html> |
| 网络分析 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/network_analysis.html> |
| QGIS Server Python | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/server.html> |
| 速查表 | <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/cheat_sheet.html> |

## 使用原则

- 本 skill 提供中文本地化实践指南，不替代官方版本化 API。
- 本地下载副本保存在 `vendor/`，用于离线检索和逐步解析；如果下载不完整，优先重新运行 `python3 scripts/fetch_public_sources.py`。
- QGIS Documentation RST 覆盖用 `python3 scripts/report_documentation_coverage.py` 检查；PyQGIS API HTML 覆盖用 `python3 scripts/report_coverage.py` 检查。
- 全量边界分别是 `references/generated/qgis-documentation-rst-list.txt` 和 `references/generated/api-page-list.txt`。
- 用户指定 QGIS 版本时，优先查对应版本文档。
- `qgis.org/pyqgis/master` 是开发分支 API，不能直接代表稳定版。
- Processing 算法 ID、参数名、provider 行为要按用户安装版本确认。
- 插件发布要求可能随官方仓库 validator 更新，发布前再次核对。
