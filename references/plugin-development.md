# QGIS 桌面插件开发

本文件覆盖 QGIS 桌面插件结构、生命周期、metadata、资源、UI、地图工具、Processing provider 和发布检查。

## 标准目录结构

典型插件目录：

```text
my_plugin/
  __init__.py
  metadata.txt
  mainPlugin.py
  resources.qrc
  resources.py
  form.ui
  form.py
  LICENSE
  i18n/
  test/
```

最小契约：

- `metadata.txt`：插件元信息和 QGIS 兼容范围。
- `__init__.py`：暴露 `classFactory(iface)`。
- 主插件类：保存 `iface`，实现 `initGui()` 和 `unload()`。
- `initGui()`：注册菜单、工具栏、action、dock、map tool、processing provider 等。
- `unload()`：删除或注销所有由 `initGui()` 注册的内容。

## `__init__.py`

```python
def classFactory(iface):
    from .mainPlugin import MyPlugin
    return MyPlugin(iface)
```

避免在模块导入阶段做重型工作。QGIS 加载插件时会 import 包；真正的 UI 初始化放到插件实例和 `initGui()` 中。

## 主插件类

```python
from qgis.PyQt.QtWidgets import QAction

class MyPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.actions = []

    def initGui(self):
        action = QAction("运行工具", self.iface.mainWindow())
        action.triggered.connect(self.run)
        self.iface.addPluginToMenu("&MyPlugin", action)
        self.iface.addToolBarIcon(action)
        self.actions.append(action)

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu("&MyPlugin", action)
            self.iface.removeToolBarIcon(action)
        self.actions.clear()

    def run(self):
        ...
```

需要注销的常见对象：action、toolbar icon、menu、dock widget、map tool、rubber band、processing provider、expression function、project signal、layer signal、timer、临时图层。

## `metadata.txt`

常见字段：

```ini
[general]
name=My Plugin
description=Short useful description
version=0.1.0
qgisMinimumVersion=3.28
qgisMaximumVersion=3.99
author=Your Name
email=you@example.com
category=Vector
```

规则：

- 文件使用 UTF-8。
- `name`、`description`、`version`、`qgisMinimumVersion` 等字段按官方要求填写。
- `category` 控制插件菜单归类，如 Vector、Raster、Database、Web、Plugins。
- 发布前检查 repository、tracker、homepage、tags、icon、experimental、deprecated 等字段。
- 版本范围要诚实，不能声称支持未测试版本。

## 资源和 UI

- 图标和 Qt 资源通常写入 `resources.qrc`，再编译成 `resources.py`。
- Qt 导入使用 `qgis.PyQt`。
- `.ui` 文件可用项目已有的 `uic.loadUiType` 或 QGIS/PyQt 兼容加载方式。
- 长任务不要阻塞 UI 线程，改用 `QgsTask`。
- 对话框、dock、工具栏对象的生命周期要清楚，避免 reload 后重复。

## 地图工具与 canvas

地图交互通常继承 `QgsMapTool`，通过 canvas 事件处理鼠标和键盘。注意：

- `canvasPressEvent`、`canvasMoveEvent`、`canvasReleaseEvent`、`keyPressEvent` 的状态机要简单明确。
- 使用 `toMapCoordinates()`、canvas transform 等方法处理坐标。
- 临时图形用 `QgsRubberBand` 或 `QgsVertexMarker`。
- 在 `deactivate()`、取消和 `unload()` 中清理临时对象。

## 插件内注册 Processing provider

```python
from qgis.core import QgsApplication

self.provider = MyProvider()
QgsApplication.processingRegistry().addProvider(self.provider)

# unload 中
QgsApplication.processingRegistry().removeProvider(self.provider)
```

provider 的算法实现见 [server-processing.md](server-processing.md)。

## 国际化

需要多语言时使用 Qt 翻译机制和 `i18n/` 资源。UI 字符串集中处理，避免散落硬编码。插件加载时按 QGIS locale 安装 translator。

## 发布检查

- `metadata.txt` 字段完整并通过官方/仓库 validator。
- 插件目录名可作为 Python 包导入。
- 没有绝对路径、明文凭据、本机 profile、缓存、临时数据。
- `resources.py` 与实际导入一致。
- 干净 QGIS profile 可启用、停用、再次启用。
- `unload()` 不留下重复 action、信号连接、rubber band、map tool、provider。
- 许可证文件存在；第三方依赖许可证清楚。
