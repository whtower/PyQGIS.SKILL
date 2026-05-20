# PyQGIS Cookbook 3.44 本地化摘要

本文件把 PyQGIS Cookbook 3.44 章节压缩成本地中文导航。需要具体 API 时检索 [api-index.md](api-index.md)。

## 介绍和启动

PyQGIS 可在三类上下文中运行：QGIS Python 控制台、QGIS 桌面插件、独立 Python 程序。控制台和插件环境已经由 QGIS 初始化；独立程序需要 `QgsApplication` 初始化和清理。启动脚本 `startup.py`、`PYQGIS_STARTUP` 适合本机自动化，不能作为插件功能交付方式。

## 工程

`QgsProject.instance()` 是当前工程入口。常见操作包括读取/写入工程、访问 home path、dirty 状态、图层注册、transform context。多数代码应使用 singleton，不随意创建新 `QgsProject`。

## 加载图层

矢量图层使用 `QgsVectorLayer(uri, name, provider)`，栅格图层使用 `QgsRasterLayer(path, name)`。加载后必须检查 `isValid()`。常见 provider 包括 `ogr`、`postgres`、`wms`、`gdal`。数据库数据源优先用 `QgsDataSourceUri`。

## 图层树

图层注册到 project 不等于在图层树中的位置和可见性。目录树入口是 `QgsProject.instance().layerTreeRoot()`，可管理 group、layer node、可见性、顺序、clone、移除等。

## 矢量图层

重点 API 包括字段、feature 迭代、过滤、空间索引、选择集、编辑事务、provider 操作、写出文件、符号化。编辑时使用 `edit(layer)` 或显式编辑会话；字段/几何更新要检查 commit 结果。

## 栅格图层

栅格部分关注 provider、band、renderer、nodata、统计、identify、渲染。不同 provider 能力不同，代码不要默认所有栅格可写或可随机读写。

## 几何

`QgsGeometry` 支持点、线、面、多部件、buffer、intersects、contains、combine、difference、asWkt/asWkb 等。开发中要处理空几何、无效几何、多部件、Z/M、几何类型转换和 CRS 单位。

## CRS

CRS 用 `QgsCoordinateReferenceSystem`，坐标转换用 `QgsCoordinateTransform`。转换必须使用当前工程的 transform context。面积和距离要确认单位；地理坐标下不要直接把度当米。

## 地图画布

`QgsMapCanvas` 是桌面地图显示入口。自定义交互使用 `QgsMapTool`，临时图形使用 `QgsRubberBand`、`QgsVertexMarker`。坐标转换和状态清理是地图工具最常见错误来源。

## 渲染和布局

地图导出、布局、打印应使用 QGIS 渲染和 layout API。视觉类开发要保存可复现 fixture、渲染结果或截图证据。

CLI 封装时，地图渲染应显式传入图层、extent、CRS、输出尺寸、DPI、样式；layout 导出应显式传入 layout 名、输出格式和输出路径。不要依赖当前 canvas 视图。

## 表达式

表达式系统用于过滤、字段计算、符号化、label、Processing 参数。使用 `QgsExpression` 和 `QgsExpressionContext`。表达式错误要区分 parse error 和 eval error。

## 设置、消息、认证

`QgsSettings` 保存插件配置；`QgsMessageLog` 写日志；`iface.messageBar()` 显示 GUI 消息；认证使用 QGIS Authentication Infrastructure 和 `QgsAuthManager`，不要保存明文密码。

## 后台任务

`QgsTask` 用于后台执行。官方重点警告是：后台任务不能使用主线程拥有的 QObject，例如 `QgsVectorLayer`、`QgsProject`、widgets。任务应复制输入数据，在 `finished()` 合并结果。

## 插件

插件由 `metadata.txt`、`__init__.py`、主插件类和资源/UI 文件组成。入口是 `classFactory(iface)`。生命周期核心是 `initGui()` 注册，`unload()` 注销。官方还介绍 Plugin Builder、Plugin Reloader、IDE 调试、发布准备。

## Processing

Processing 算法继承 `QgsProcessingAlgorithm`，provider 继承 `QgsProcessingProvider`。算法声明参数、读取输入、运行处理、返回输出字典。子算法调用要传 `context`、`feedback`。

## QGIS Server

Server 插件没有 `iface` 和桌面 canvas，运行在服务端请求/响应环境。关注访问控制、过滤器、部署环境变量、安全和性能。

QGIS Server 与 CLI 封装不同：Server 面向请求/响应服务，CLI 面向本地批处理。不要把 Server 插件机制误当成封装桌面端操作的唯一方式。
