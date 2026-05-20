# QGIS 高级能力与 PyQGIS 封装边界

本文件用于补齐常规插件/Processing 之外的高级 QGIS 桌面能力。并非所有能力都适合首期 CLI 化；先判断是否可 headless、是否有稳定 API、是否需要 GUI 状态。

## 渲染、布局、Atlas

关键 API：

- `QgsMapSettings`
- `QgsMapRendererParallelJob`
- `QgsMapRendererSequentialJob`
- `QgsProject.layoutManager()`
- `QgsPrintLayout`
- `QgsLayoutItemMap`
- `QgsLayoutExporter`

CLI 封装建议：

- `render map`：显式输入工程、图层、extent、CRS、尺寸、DPI、输出路径。
- `layout export-pdf/png/svg`：显式输入工程、layout 名、DPI、输出路径。
- `layout atlas-export`：显式输入 layout、atlas 启用状态、输出命名模板。

风险：

- 字体、DPI、平台渲染差异会影响截图对比。
- 不要依赖当前 canvas 视图。

## 样式、符号、标注

关键 API：

- renderer：`QgsCategorizedSymbolRenderer`、`QgsGraduatedSymbolRenderer`、`QgsSingleSymbolRenderer`
- symbol：`QgsSymbol`、`QgsMarkerSymbol`、线/面符号 layer
- 样式文件：QML、SLD
- 标注：QGIS labeling API，按版本确认类名和配置项

CLI 封装建议：

- `style apply --qml`
- `style save --out`
- `style inspect`
- `label enable/disable/configure`

风险：

- 高级符号层和标注属性跨版本变化较多。
- 复杂标注布局需要渲染验证。

## 表单、关系、编辑器 widget

适用场景：

- 字段默认值、约束、编辑器 widget、表单布局、关系引用。

CLI 封装建议：

- 可以封装“检查表单/字段配置”“写入字段默认值/约束”。
- 不适合封装实际 Qt 表单交互；应改成 JSON 配置。

风险：

- 编辑器 widget 依赖 GUI 和项目配置。
- 关系和默认值需要表达式上下文。

## 数据库和网络图层

数据源类型：

- 数据库/文件型空间数据源：PostGIS、GeoPackage、SpatiaLite
- WMS/WMTS/WFS/XYZ/ArcGIS 服务

关键点：

- 使用 `QgsDataSourceUri` 或 provider URI 构造。
- 使用 `QgsAuthManager` 管理凭据。
- 网络图层需要超时、缓存、认证、错误重试。

CLI 封装建议：

- `datasource inspect`
- `layer load-postgis`
- `layer load-wms`
- `layer load-wfs`
- `auth list/use`

风险：

- 不要在 JSON 输出和日志中暴露 URI 凭据。
- 网络 provider 行为受环境、证书、代理影响。

## 三维、网格、点云、矢量瓦片和时态数据能力

这些能力属于高级域，PyQGIS 可访问部分 API，但 CLI 封装成熟度要逐项验证。

| 能力 | CLI 化建议 | 风险 |
| --- | --- | --- |
| 三维场景 | 先封装工程/图层配置检查，不优先做渲染 | 依赖 GUI/渲染环境较多 |
| 网格数据 | 可封装加载、元数据、时间步、Processing | API 和数据格式复杂 |
| 点云数据 | 可封装加载、范围、统计、导出/转换 | 数据量大、性能和索引关键 |
| 矢量瓦片 | 可封装加载和样式检查 | 样式和网络缓存复杂 |
| 时态数据 | 可封装时间范围、当前帧、导出序列 | 需要固定时间上下文 |

## 插件自动化和发布

可封装：

- 插件元数据检查
- 资源文件编译
- 插件压缩包打包
- qgis-plugin-ci 流程
- 干净用户配置下的烟测

不建议：

- 直接模拟用户点击插件 UI。
- 依赖已有用户 profile 状态。

## 性能和大数据

CLI 工具要有：

- `--timeout`
- `--limit`
- `--feedback-log`
- 临时目录
- 输出大小检查
- 取消机制

大图层查询优先使用 provider 过滤、字段子集、`QgsFeatureRequest`、`QgsSpatialIndex`，避免 Python 全量扫描。
