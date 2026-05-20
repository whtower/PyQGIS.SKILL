# PyQGIS 核心模式

本文件覆盖脚本、工程、图层、几何、CRS、表达式、Processing、设置、日志、认证和后台任务的常用模式。更完整类名索引见 [api-index.md](api-index.md)。

## 运行时上下文

| 上下文 | 入口 | 注意事项 |
| --- | --- | --- |
| Python 控制台 | `iface`、`QgsProject.instance()` | QGIS 已初始化，不要重复创建 `QgsApplication`。 |
| 启动脚本 | `startup.py`、`PYQGIS_STARTUP` | 适合本机自动化，不适合把插件功能藏在启动脚本里。 |
| 桌面插件 | `classFactory(iface)`、`initGui()`、`unload()` | UI 注册和清理必须对称。 |
| 独立脚本 | `QgsApplication.setPrefixPath()`、`initQgis()`、`exitQgis()` | 需要正确 QGIS 前缀、库路径和 Python 环境。 |
| Processing 算法 | `QgsProcessingAlgorithm` | 使用 `parameters`、`context`、`feedback`，返回输出字典。 |
| 测试 | `qgis.testing.start_app()` 或项目 fixture | 优先复用项目已有 bootstrap。 |

## 独立脚本初始化

```python
from qgis.core import QgsApplication

QgsApplication.setPrefixPath("/path/to/qgis", True)
qgs = QgsApplication([], False)
qgs.initQgis()

try:
    # 在这里执行 PyQGIS 工作
    pass
finally:
    qgs.exitQgis()
```

macOS、Windows OSGeo4W、Linux 包管理安装的 prefix path 不同。无法导入 `qgis` 或找不到 provider 时，先检查环境。

## 工程和图层

```python
from qgis.core import QgsProject, QgsVectorLayer

project = QgsProject.instance()
layer = QgsVectorLayer("/data/roads.gpkg|layername=roads", "roads", "ogr")
if not layer.isValid():
    raise RuntimeError("图层加载失败")
project.addMapLayer(layer)
```

复杂数据源优先使用 provider URI 或 `QgsDataSourceUri`，不要手写拼接包含 schema、用户名、密码、SQL 的字符串。

## 图层树和目录

使用 `QgsProject.instance().layerTreeRoot()`、`QgsLayerTreeGroup`、`QgsLayerTreeLayer` 管理目录树。注意图层注册、图层顺序、分组、可见性不是同一个概念。

## 矢量编辑

```python
from qgis.core.additions.edit import edit

with edit(layer):
    for feature in layer.getFeatures():
        feature["status"] = "checked"
        layer.updateFeature(feature)
```

规则：

- 修改前确认 `layer.isValid()`、provider 能力、字段存在。
- schema 修改后刷新字段。
- 不用 context manager 时必须处理 `commitChanges()` 失败和回滚。
- 保留几何类型和 CRS，明确处理多部件、Z、M、空几何、无效几何。

## FeatureRequest 和空间索引

```python
from qgis.core import QgsFeatureRequest, QgsSpatialIndex

request = QgsFeatureRequest().setFilterExpression('"type" = \'primary\'')
features = list(layer.getFeatures(request))
index = QgsSpatialIndex(layer.getFeatures())
```

重复空间查询不要全表扫描；优先用 `QgsSpatialIndex`。属性过滤、空间范围、字段子集、limit 能下推时尽量用 `QgsFeatureRequest`。

## 几何和 CRS

- `QgsGeometry` 承载几何；`QgsPointXY` 是二维点；`QgsPoint` 可保留 Z/M。
- 几何运算前检查 empty/null/invalid。
- CRS 转换使用 `QgsCoordinateTransform` 和 `QgsProject.instance().transformContext()`。
- 不要假设地图单位是米；距离、面积、buffer 都要确认 CRS 和单位。

## 栅格图层

`QgsRasterLayer(path, name)` 用于文件型栅格。检查 `isValid()`、provider、extent、CRS、band、nodata、renderer。栅格编辑和像元读取要先确认 provider 能力。

## 地图画布和渲染

- 嵌入或操作 canvas 使用 `QgsMapCanvas`。
- 交互工具使用 `QgsMapTool`、`QgsRubberBand`、`QgsVertexMarker`。
- 导出地图优先使用 map rendering 和 print layout API，而不是截屏。
- 视觉相关改动必须用 canvas、渲染图片或项目 smoke 检查验证。

## 表达式

使用 `QgsExpression`、`QgsExpressionContext`、scope、feature、fields 构造上下文。不要用 Python `eval()` 替代 QGIS 表达式。检查 parse error 和 eval error。

## Processing 调用

```python
from qgis import processing

result = processing.run(
    "native:buffer",
    {
        "INPUT": layer,
        "DISTANCE": 10,
        "SEGMENTS": 8,
        "DISSOLVE": False,
        "OUTPUT": "memory:",
    },
    context=context,
    feedback=feedback,
)
buffered = result["OUTPUT"]
```

在 `QgsProcessingAlgorithm.processAlgorithm()` 内部调用子算法时传 `context`、`feedback`、`is_child_algorithm=True`，并使用官方算法 ID 和参数名。

## 后台任务

`QgsTask` 用于后台长耗时工作。启动前复制 primitive data、路径、数值、WKT/WKB、独立数据结构；不要在 `run()` 里访问 `QgsVectorLayer`、`QgsProject`、`iface`、widgets、feature iterator。结果在 `finished()` 回主线程应用。

## 设置、日志、消息

```python
from qgis.core import QgsMessageLog, QgsSettings, Qgis

settings = QgsSettings()
settings.setValue("my_plugin/last_path", path)

QgsMessageLog.logMessage("图层已加载", "MyPlugin", Qgis.Info)
iface.messageBar().pushSuccess("MyPlugin", "图层已加载")
```

`iface.messageBar()` 只适用于 GUI/插件环境。日志不要写入密码、token、完整数据库 URI。

## 认证

使用 QGIS Authentication Infrastructure，入口是 `QgsAuthManager` 及相关 GUI/API。插件只保存 auth config id，不保存明文凭据。

## 版本兼容

- 目标版本明确时优先看该版本文档，例如 QGIS 3.44。
- `qgis.org/pyqgis/master` 是移动目标，不可直接代表用户安装版本。
- 使用新 API 时加版本判断或收紧 `qgisMinimumVersion`。
- Qt 相关代码通过 `qgis.PyQt` 适配 QGIS 自带 Qt 版本。
