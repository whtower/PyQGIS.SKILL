# PyQGIS 开发作业手册

本文件用于开工、排错和收尾。需要 API 细节时检索 [api-index.md](api-index.md)。

## 新建桌面插件

1. 确认插件名称、目标 QGIS 版本、菜单分类、是否需要 UI、地图工具、Processing 算法、Server 支持。
2. 准备或检查 `metadata.txt`、`__init__.py`、主插件文件、资源文件、UI 文件、测试目录。
3. 插件壳层保持小：`classFactory()`、`__init__(iface)`、`initGui()`、`unload()`、命令分发。
4. 将几何、数据转换、算法、业务规则放入可单独测试的纯 Python 模块。
5. 添加启用、运行、停用、再次启用的 smoke 检查，避免重复菜单、重复工具栏按钮和残留 map tool。

## 添加地图工具

1. 继承 `QgsMapTool` 或复用专用地图工具类。
2. 明确交互状态：空闲、绘制、拖拽、提交、取消。
3. 用 canvas/map helper 转换屏幕坐标和地图坐标；尊重工程 CRS。
4. 临时视觉对象使用 `QgsRubberBand`、`QgsVertexMarker` 或自定义 canvas item。
5. 在 `deactivate()`、取消、提交、插件 `unload()` 中清理临时对象和信号连接。
6. 几何结果单独测试，不把所有判断都塞进鼠标事件处理函数。

## 添加 Processing 算法

1. 创建 `QgsProcessingAlgorithm` 子类，实现 `name()`、`displayName()`、`createInstance()`、`initAlgorithm()`、`processAlgorithm()`。
2. 输入输出使用 typed parameter：feature source、sink、raster、field、distance、CRS、enum、file destination 等。
3. 在 `processAlgorithm()` 内用 `parameterAs...` helper 或已验证的 `parameters` 值读取输入。
4. 调用子算法时传入 `context`、`feedback`、`is_child_algorithm=True`。
5. 长循环检查 `feedback.isCanceled()`，必要时 `feedback.setProgress()`。
6. 算法随插件发布时，通过 `QgsProcessingProvider` 注册和注销。

## 写独立 PyQGIS 脚本

1. 使用 QGIS 自带 Python 或正确配置 `QGIS_PREFIX_PATH`、动态库路径、Python path。
2. 用 `QgsApplication.setPrefixPath()`、`QgsApplication([], False)`、`initQgis()` 初始化。
3. 不使用 `iface`；改用 `QgsProject.instance()`、图层、provider、Processing 等核心 API。
4. 用 `try/finally` 调用 `exitQgis()`。
5. `import qgis` 失败时先诊断环境，不要先改业务代码。

## 调试插件加载错误

1. 先读 QGIS Python 错误日志里第一个 traceback。
2. 检查 `metadata.txt` 是否 UTF-8、字段完整、版本范围允许当前 QGIS。
3. 检查 `__init__.py` 是否有 `classFactory(iface)`。
4. 检查包内相对导入，例如 `from .module import Thing`。
5. 检查 `resources.qrc` 是否已编译为项目实际导入的 `resources.py`。
6. 检查是否直接导入 `PyQt5`/`PyQt6`，应改为 `qgis.PyQt`。
7. 用干净 profile 或 Plugin Reloader 重载验证。

## 调试图层、几何和渲染结果

1. 先确认输入图层 CRS、几何类型、多部件状态、Z/M、空几何、无效几何、过滤条件、选中状态。
2. 构造最小 fixture 图层或 memory layer 复现问题。
3. 先测试纯几何函数，再判断是否是 QGIS 渲染、符号或投影问题。
4. 性能问题优先检查是否可用 `QgsFeatureRequest`、`QgsSpatialIndex`、provider 过滤。
5. 输出验证同时看图层树、属性表、几何、canvas 或渲染图片。

## 发布前检查

1. `metadata.txt` 必填字段、版本范围、分类、tags、repository、tracker、icon 等符合官方要求。
2. 插件文件夹名稳定且可 import。
3. `unload()` 注销所有 action、toolbar icon、menu、dock、map tool、provider、expression function、信号连接。
4. 删除本地绝对路径、凭据、缓存、临时数据、测试输出。
5. 资源文件可编译，插件可在干净 QGIS profile 中启用、停用、再次启用。
6. 运行项目测试和至少一个真实 QGIS smoke 检查。
