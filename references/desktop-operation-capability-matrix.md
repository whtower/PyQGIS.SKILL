# QGIS 桌面端操作封装能力矩阵

本矩阵用于判断 QGIS 桌面端操作能否用 PyQGIS 封装成 CLI。

## 能稳定封装为 CLI 的能力

| 能力 | 代表 API | CLI 形态 |
| --- | --- | --- |
| QGIS 环境诊断 | `QgsApplication`、provider registry | `env info`、`env providers` |
| 工程读写 | `QgsProject.read/write` | `project info/open/save` |
| 图层注册和图层树 | `QgsProject`、`QgsLayerTreeGroup` | `project layers/tree` |
| 矢量加载 | `QgsVectorLayer`、`QgsDataSourceUri` | `layer load-vector` |
| 栅格加载 | `QgsRasterLayer` | `layer load-raster` |
| 要素查询 | `QgsFeatureRequest` | `feature query --where --bbox` |
| 属性和字段编辑 | `QgsField`、`edit(layer)` | `feature update`、`field add/drop` |
| 几何运算 | `QgsGeometry` | `geometry buffer/intersection/fix` |
| CRS 转换 | `QgsCoordinateTransform` | `geometry transform`、`layer reproject` |
| 空间索引 | `QgsSpatialIndex` | 内部优化，不一定暴露命令 |
| 表达式计算 | `QgsExpression` | `expression eval`、`field calculate` |
| Processing | `processing.run` | `processing run/list/describe` |
| 样式读写 | QML/SLD、renderer API | `style apply/save` |
| 标注配置 | `QgsPalLayerSettings`、`QgsVectorLayerSimpleLabeling` | `label inspect/enable/disable` |
| 地图渲染 | `QgsMapSettings`、render job | `render map --extent --layers` |
| Layout 导出 | `QgsLayoutExporter` | `layout export-pdf/png/svg` |
| 栅格统计和 identify | `QgsRasterLayer`、`QgsRasterDataProvider` | `raster info/stats/identify` |
| 数据源检查 | provider registry、metadata | `datasource inspect` |
| 表单和字段约束检查 | edit form config、字段约束 | `form inspect`、`field constraints` |
| 插件 metadata 检查 | `metadata.txt` | `plugin inspect` |
| MCP tool schema 导出 | CLI schema | `mcp schema-export` |

## 可封装但需要额外约束的能力

| 能力 | 约束 |
| --- | --- |
| 数据库图层 | 必须使用 auth config 或安全 URI，禁止日志泄露凭据。 |
| WMS/WMTS/WFS | 需要网络、超时、缓存和认证配置。 |
| 大数据 Processing | 需要进度、取消、临时目录、内存限制。 |
| Atlas/Layout 批量导出 | 需要固定 layout 名、atlas 配置、输出命名规则。 |
| 渲染对比测试 | 需要固定字体、DPI、平台、样式和 extent。 |
| 插件加载 smoke | 可能需要 GUI enabled 和干净 QGIS profile。 |
| 点云/网格/矢量瓦片 | 先做 inspect/info，再逐步开放转换和导出。 |
| 时态导出 | 需要显式时间范围、帧步长和输出命名模板。 |
| 常驻 MCP worker | 需要状态清理、崩溃重启、超时和取消机制。 |

## 不应直接封装为普通 CLI 的能力

| 能力 | 原因 | 替代方案 |
| --- | --- | --- |
| 鼠标绘制地图工具 | 依赖用户事件和 canvas 状态 | 改成输入坐标序列或几何文件。 |
| 菜单/工具栏点击 | 依赖 `iface` 和 GUI | 调用背后的业务函数。 |
| Dock widget 表单交互 | 依赖 Qt widgets | 改成 JSON 参数和配置文件。 |
| 当前选中 canvas 对象 | 状态不可复现 | 显式传 layer id、feature id、extent。 |
| 任意 Python 控制台执行 | 安全风险高 | 提供白名单命令和受限表达式。 |
| MCP 万能执行器 | 难以审计和限制权限 | 拆成多个 schema 明确的 MCP tools。 |

## CLI 覆盖优先级

第一阶段：

- `env info`
- `project info`
- `layer list`
- `layer load`
- `feature query`
- `processing list/describe/run`
- `render map`
- `layout export`

第二阶段：

- `feature edit`
- `field calculate`
- `geometry transform/fix`
- `style apply/save`
- `raster stats/clip`
- `plugin inspect`

第三阶段：

- 数据库/网络图层
- atlas 批量导出
- 插件 smoke
- 常驻 worker/MCP 后端
