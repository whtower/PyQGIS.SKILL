# PyQGIS 测试、调试与验证

本文件用于测试策略、QGIS 环境诊断、插件加载排错、渲染验证和完成证据。

## 测试分层

优先按层组织：

1. 纯 Python 单元测试：几何算法、解析、数据转换、参数校验。
2. PyQGIS 集成测试：图层、工程、provider、Processing、CRS、表达式。
3. QGIS GUI 或 smoke 检查：插件启停、菜单、map tool、canvas、渲染、打包。

这样可以把大多数逻辑放在快速测试里，只在边界处启动 QGIS。

## QGIS 测试初始化

项目已有 bootstrap 优先。常见模式：

```python
from qgis.testing import start_app, unittest

app = start_app()

class MyTest(unittest.TestCase):
    def test_layer_loads(self):
        ...
```

pytest 项目中建议集中到 fixture 初始化 `QgsApplication`，避免每个测试重复启动。GUI 测试需要显示环境或 Qt headless 配置。

## 环境问题检查

常见根因：

- 当前 Python 不是 QGIS Python。
- `PYTHONPATH`、`PATH`、`LD_LIBRARY_PATH`、macOS framework path 未包含 QGIS。
- `QGIS_PREFIX_PATH` 或 `QgsApplication.setPrefixPath()` 指向错误安装。
- CI/QGIS 版本和 `metadata.txt` 声称版本不一致。
- 插件直接导入 `PyQt5`/`PyQt6`。
- 本地 profile 中旧插件缓存或旧资源文件影响重载。

## 插件加载排错

按顺序看：

1. QGIS Python 错误日志和插件管理器 traceback。
2. `metadata.txt` 语法、编码、字段、版本范围。
3. `__init__.py` 是否暴露 `classFactory(iface)`。
4. 包内导入是否是相对导入。
5. 资源文件是否已编译，导入名是否匹配。
6. `initGui()` 是否可重复运行而不重复创建动作。
7. `unload()` 是否删除了所有注册对象。

## 日志和用户消息

诊断日志：

```python
from qgis.core import QgsMessageLog, Qgis
QgsMessageLog.logMessage("debug message", "MyPlugin", Qgis.Info)
```

GUI 短消息：

```python
iface.messageBar().pushWarning("MyPlugin", "输入图层无效")
```

日志中不要出现密码、token、认证配置详情、完整带凭据的数据库 URI。

## 后台任务排错

如果崩溃、随机失败、退出时异常和 `QgsTask` 有关，优先怀疑线程亲和性。`run()` 中只处理与主线程无关的数据。图层、工程、界面、信号连接在主线程处理。

## 手工 smoke 检查

桌面插件最小 smoke：

- 用干净 profile 启动 QGIS。
- 启用插件。
- 确认菜单、工具栏、dock、action 只出现一次。
- 在小 fixture 工程上运行主功能。
- 停用并再次启用插件。
- 确认没有重复 UI、残留 rubber band、残留 map tool、重复 signal。

## 渲染和地图验证

地图视觉、符号化、canvas 行为不能只断言“图层存在”。优先使用：

- rendered image 对比。
- canvas 截图或像素检查。
- 导出的 print layout。
- 小 fixture 工程中可重复的图层/属性/几何检查。

修改测试数据前复制到临时目录，避免污染 fixture。

## 完成证据

声称修复或完成前至少提供一种强证据：

- 项目测试命令通过。
- 插件加载/启停 smoke 通过。
- Processing 算法运行并生成预期输出。
- 渲染图、截图或 canvas 检查符合预期。
- metadata/打包 validator 通过。
- 本 skill 自身要通过 `python3 scripts/validate_skill.py` 和 `quick_validate.py`。
