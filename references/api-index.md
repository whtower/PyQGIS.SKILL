# PyQGIS API 本地索引

本文件用于本地检索常用 API。不是完整官方 API 的逐项复制，而是面向二次开发的类名、用途、入口文件和注意事项索引。精确签名以用户安装版本的 PyQGIS API 为准。

## 应用和工程

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsApplication` | 初始化/关闭 QGIS、访问 registry、provider、processing registry | 独立脚本和测试需要 `initQgis()`/`exitQgis()`。 |
| `QgsProject` | 当前工程 singleton、图层注册、路径、transform context | 通常用 `QgsProject.instance()`。 |
| `QgsSettings` | 持久设置 | key 使用插件命名空间。 |
| `QgsMessageLog` | 写 QGIS 日志 | 不记录凭据。 |
| `Qgis` | 枚举、日志级别、版本相关常量 | 新旧版本枚举可能变化。 |

## 图层和数据源

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsVectorLayer` | 矢量图层 | 加载后检查 `isValid()`。 |
| `QgsRasterLayer` | 栅格图层 | provider 能力差异大。 |
| `QgsDataSourceUri` | 数据库/复杂数据源 URI | 避免手写带凭据字符串。 |
| `QgsVectorDataProvider` | provider 层字段/要素操作 | 检查 capabilities。 |
| `QgsRasterDataProvider` | 栅格 provider 层访问 | 统计、identify、band 信息按 provider 能力判断。 |
| `QgsVectorFileWriter` | 写出矢量文件 | 注意编码、CRS、driver。 |
| `QgsRasterFileWriter` | 写出栅格文件 | 注意 driver、extent、分辨率、坐标参考和 nodata。 |
| `QgsFeature` | 单个要素 | 属性和几何都可变。 |
| `QgsField`、`QgsFields` | 字段定义和字段集合 | schema 修改后刷新字段。 |
| `QgsFeatureRequest` | 要素过滤、字段子集、空间范围、limit | 优先下推过滤。 |
| `QgsSpatialIndex` | 空间索引 | 用于重复空间查询。 |
| `QgsVectorLayerUtils` | 创建 feature、默认值等工具 | 适合表单/默认值场景。 |
| `QgsProviderRegistry` | 数据 provider 注册表 | 环境诊断和 provider 能力列表。 |
| `QgsProviderMetadata` | provider 元数据 | 用于列 capabilities、URI 规则和连接能力。 |

## 几何和 CRS

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsGeometry` | 几何对象和空间运算 | 处理 invalid、empty、多部件、Z/M。 |
| `QgsPointXY` | 二维点 | 不保存 Z/M。 |
| `QgsPoint` | 点几何 | 可保存 Z/M。 |
| `QgsRectangle` | extent、范围过滤 | CRS 必须一致。 |
| `QgsWkbTypes` | 几何类型判断 | 区分 multi、Z、M。 |
| `QgsCoordinateReferenceSystem` | CRS 定义 | EPSG/authid/proj 字符串。 |
| `QgsCoordinateTransform` | 坐标转换 | 使用 project transform context。 |
| `QgsDistanceArea` | 距离/面积计算 | 适合椭球和单位处理。 |

## 图层树、符号和渲染

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsLayerTreeGroup` | 图层树分组 | 不等于 project 图层注册。 |
| `QgsLayerTreeLayer` | 图层树节点 | 管理可见性、顺序。 |
| `QgsMapLayerStyle` | 图层样式 | 可用于样式保存/切换。 |
| `QgsSymbol` | 符号基类 | 点线面符号不同。 |
| `QgsMarkerSymbol` | 点符号 | 与 renderer 搭配。 |
| `QgsCategorizedSymbolRenderer` | 分类渲染 | 按字段/表达式分类。 |
| `QgsGraduatedSymbolRenderer` | 分级渲染 | 数值分级。 |
| `QgsSingleSymbolRenderer` | 单一符号渲染 | CLI 样式初始化常用。 |
| `QgsRuleBasedRenderer` | 规则渲染 | 规则树、表达式和优先级要可序列化。 |
| `QgsRendererCategory`、`QgsRendererRange` | 分类/分级条目 | 和 renderer 搭配。 |
| `QgsPalLayerSettings` | 矢量标注设置 | 版本差异明显，修改后需要渲染验证。 |
| `QgsVectorLayerSimpleLabeling` | 简单矢量标注 | 与 `QgsPalLayerSettings` 搭配。 |
| `QgsTextFormat` | 标注/文本格式 | 字体、大小、buffer、颜色等。 |
| `QgsMapSettings` | 地图渲染设置 | CLI 渲染需要 layers、extent、output size、DPI。 |
| `QgsMapRendererParallelJob` | 并行地图渲染 job | 可用于无 GUI 导出图片。 |
| `QgsMapRendererSequentialJob` | 顺序地图渲染 job | 调试时更可控。 |
| `QgsLayoutManager` | 工程中的 layout 管理 | 通过 `QgsProject.layoutManager()` 访问。 |
| `QgsPrintLayout` | 打印布局对象 | 用于读取/创建 layout。 |
| `QgsLayoutExporter` | 导出 PDF/PNG/SVG | CLI `layout export-*` 的核心 API。 |
| `QgsLayoutItemMap` | layout 中的地图项 | 控制 extent、scale、layers。 |
| `QgsLayoutAtlas` | Atlas 批量导出 | 需要 coverage layer、过滤和输出命名规则。 |
| `QgsLayoutItemLabel` | layout 文本项 | 模板变量和表达式要固定上下文。 |
| `QgsLayoutItemLegend` | layout 图例项 | 图层树、样式和自动更新状态影响输出。 |
| `QgsLayoutItemScaleBar` | layout 比例尺项 | 与地图项绑定。 |
| `QgsLayoutItemPicture` | layout 图片项 | 外部资源路径要过 allowed-root。 |

## 地图画布和 GUI

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsMapCanvas` | 地图画布 | GUI 环境使用。 |
| `QgsMapTool` | 自定义交互工具 | 状态机和清理很关键。 |
| `QgsRubberBand` | 临时线/面视觉反馈 | unload/deactivate 清理。 |
| `QgsVertexMarker` | 临时点标记 | unload/deactivate 清理。 |
| `QgsMapLayerConfigWidget` | 图层配置面板扩展 | 适合插件，不适合普通 CLI。 |
| `QgsDockWidget` | 停靠窗口 | 只在桌面插件中使用。 |
| `iface` | QGIS 桌面接口 | 仅控制台/插件可用，独立脚本不可用。 |
| `QAction` | 插件 action | 从 `qgis.PyQt.QtWidgets` 导入。 |

## CLI 封装相关概念

| 名称 | 用途 | 注意 |
| --- | --- | --- |
| `QgsApplication([], False)` | headless CLI 初始化 | 适合核心 API、Processing、渲染、layout。 |
| `QgsApplication([], True)` | GUI enabled 初始化 | 插件 smoke 或 GUI 对象需要显示环境。 |
| `QgsProject.clear()` | 清理当前工程状态 | 常驻 worker 每个请求后需要清理。 |
| `processing.run` | CLI 复用 Processing 算法 | 参数和输出必须 JSON 化。 |
| `allowed-root` | 输入路径边界 | 不是 QGIS API，是 CLI 安全约束。 |
| `output-root` | 输出路径边界 | 所有写入必须在该目录内。 |

## 表达式和过滤

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsExpression` | 解析/执行 QGIS 表达式 | 检查 parser/eval error。 |
| `QgsExpressionContext` | 表达式上下文 | 包含 feature、fields、scope。 |
| `QgsExpressionContextUtils` | 创建工程/图层/global scope | 符号化和字段计算常用。 |

## Processing

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsProcessingAlgorithm` | 算法基类 | 实现 `createInstance()`。 |
| `QgsProcessingProvider` | provider 基类 | 注册算法集合。 |
| `QgsProcessingContext` | Processing 上下文 | 传给子算法。 |
| `QgsProcessingFeedback` | 进度、日志、取消 | 长任务必须检查取消。 |
| `QgsProcessingParameterFeatureSource` | 矢量输入 | 算法输入。 |
| `QgsProcessingParameterFeatureSink` | 矢量输出 | 返回 sink。 |
| `QgsProcessingParameterVectorLayer` | 矢量图层输入 | 和 feature source 区分。 |
| `QgsProcessingParameterRasterLayer` | 栅格图层输入 | 栅格算法常用。 |
| `QgsProcessingParameterNumber` | 数字参数 | int/double。 |
| `QgsProcessingParameterDistance` | 距离参数 | 注意单位。 |
| `QgsProcessingParameterEnum` | 枚举参数 | CLI schema 要列出选项。 |
| `QgsProcessingParameterField` | 字段参数 | 依赖父图层。 |
| `QgsProcessingParameterFileDestination` | 文件输出 | 必须校验 output-root。 |
| `QgsProcessingParameterFeatureSource` | 要素源输入 | 可接受图层或文件源。 |
| `QgsProcessingOutputLayerDefinition` | 输出图层定义 | 控制输出路径、sink 和后处理。 |
| `QgsProcessingRegistry` | 算法注册表 | 用于 `processing list/describe`。 |
| `processing.run` | 调用算法 | 常用 `from qgis import processing`。 |

## 栅格、点云、网格、矢量瓦片、三维和时态

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsRasterRenderer` | 栅格渲染基类 | 不同 renderer 参数差异大。 |
| `QgsSingleBandPseudoColorRenderer` | 单波段伪彩色 | 适合 DEM 和连续值。 |
| `QgsPalettedRasterRenderer` | 调色板栅格 | 适合分类栅格。 |
| `QgsRasterBandStats` | 栅格 band 统计 | 大数据要控制采样和缓存。 |
| `QgsRasterCalculator` | 栅格计算 | 属于 analysis 模块，CLI 要固定输出 extent 和分辨率。 |
| `QgsMeshLayer` | 网格图层 | 时间步、dataset group 和渲染配置复杂。 |
| `QgsPointCloudLayer` | 点云图层 | 数据量大，索引和过滤关键。 |
| `QgsVectorTileLayer` | 矢量瓦片图层 | 样式、网络缓存和离线能力需单独验证。 |
| `QgsProjectTimeSettings` | 工程时态设置 | 与 project 时间范围相关。 |
| `QgsDateTimeRange` | 时间范围 | Processing context 和时态导出常用。 |
| `QgsTemporalController` | 时态控制器 | 偏 GUI/动画场景，CLI 应显式传时间范围。 |
| `Qgs3DMapSettings` | 三维地图设置 | 属于三维模块，headless 渲染要逐版本验证。 |

## 数据库、网络和认证

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsDataSourceUri` | PostGIS、WFS 等复杂 URI | 凭据不要进入日志。 |
| `QgsProviderConnection` | provider 连接抽象 | 数据库连接管理按 provider 支持情况判断。 |
| `QgsAbstractDatabaseProviderConnection` | 数据库连接能力 | schema/table/SQL 能力需 provider 支持。 |
| `QgsNetworkAccessManager` | QGIS 网络访问 | 代理、证书、认证和超时要显式处理。 |
| `QgsAuthManager` | 认证配置管理 | CLI/MCP 不返回明文 secret。 |
| `QgsAuthMethodConfig` | 认证配置对象 | 只保存 auth config id。 |

## 表单、关系和编辑器配置

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsEditFormConfig` | 图层表单配置 | 适合 inspect/config，不适合模拟表单交互。 |
| `QgsEditorWidgetSetup` | 字段编辑器 widget 设置 | CLI 用 JSON 配置表达。 |
| `QgsFieldConstraints` | 字段约束 | 约束表达式需要上下文。 |
| `QgsDefaultValue` | 默认值表达式 | 新增要素时影响属性。 |
| `QgsRelation` | 工程关系 | 需要 relation manager。 |
| `QgsRelationManager` | 关系管理 | 通过 project 访问。 |

## MCP/CLI 服务化概念

| 名称 | 用途 | 注意 |
| --- | --- | --- |
| MCP tool schema | 把 CLI 命令暴露给模型调用 | 每个 tool 独立 schema，不做万能执行器。 |
| worker 池 | 常驻 QGIS 进程复用 | 每次请求后清理工程和临时层。 |
| `task_id` | 长任务异步标识 | 配套 status/cancel/result。 |
| JSON stdout | CLI 到 MCP 的唯一机器接口 | stderr 只做日志，注意脱敏。 |

## 任务、认证、测试

| API | 用途 | 注意 |
| --- | --- | --- |
| `QgsTask` | 后台任务 | 不在 `run()` 访问主线程 QObject。 |
| `QgsTaskManager` | 任务管理 | 通常通过 application task manager。 |
| `QgsAuthManager` | 认证配置管理 | 不保存明文密码。 |
| `qgis.testing.start_app` | 测试启动 QGIS | 适合单元/集成测试 bootstrap。 |
| `qgis.testing.unittest` | QGIS 测试用 unittest | 可结合项目 fixture。 |

## 插件生命周期关键词

| 名称 | 用途 | 注意 |
| --- | --- | --- |
| `metadata.txt` | 插件元数据 | UTF-8，发布前验证。 |
| `classFactory(iface)` | 插件入口工厂 | 位于 `__init__.py`。 |
| `initGui()` | 注册 UI 和 provider | 可重复执行时不能重复注册。 |
| `unload()` | 清理 UI 和 provider | 必须和 `initGui()` 对称。 |
| `resources.qrc`、`resources.py` | Qt 资源 | 编译后导入名要匹配。 |
| `Plugin Builder` | 插件脚手架 | 生成后仍需清理和测试。 |
| `Plugin Reloader` | 开发时重载插件 | 不能替代干净 profile smoke。 |
| `qgis-plugin-ci` | 打包/发布辅助 | 可用于 CI 和插件仓库发布。 |
