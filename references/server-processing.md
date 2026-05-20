# Processing、Provider 与 QGIS Server

本文件覆盖 Processing 算法、provider 注册和 QGIS Server Python 插件。

## Processing 算法骨架

```python
from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFeatureSink,
)
from qgis import processing

class BufferAlgorithm(QgsProcessingAlgorithm):
    INPUT = "INPUT"
    OUTPUT = "OUTPUT"

    def name(self):
        return "buffer_algorithm"

    def displayName(self):
        return "Buffer Algorithm"

    def createInstance(self):
        return type(self)()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(self.INPUT, "输入"))
        self.addParameter(QgsProcessingParameterFeatureSink(self.OUTPUT, "输出"))

    def processAlgorithm(self, parameters, context, feedback):
        if feedback.isCanceled():
            return {}
        result = processing.run(
            "native:buffer",
            {
                "INPUT": parameters[self.INPUT],
                "DISTANCE": 10,
                "SEGMENTS": 8,
                "DISSOLVE": False,
                "OUTPUT": parameters[self.OUTPUT],
            },
            context=context,
            feedback=feedback,
            is_child_algorithm=True,
        )
        return {self.OUTPUT: result["OUTPUT"]}
```

规则：

- `name()` 稳定、小写、脚本友好，不随翻译变化。
- `displayName()` 面向用户，可翻译。
- `createInstance()` 返回新实例。
- `initAlgorithm()` 声明参数和输出。
- `processAlgorithm()` 读取参数、执行业务、返回输出字典。
- 子算法调用传递 `context`、`feedback`、`is_child_algorithm=True`。
- 长任务支持取消和进度。

## 常用 Processing 参数类

- `QgsProcessingParameterFeatureSource`：矢量要素源。
- `QgsProcessingParameterVectorLayer`：矢量图层。
- `QgsProcessingParameterRasterLayer`：栅格图层。
- `QgsProcessingParameterFeatureSink`：输出矢量 sink。
- `QgsProcessingParameterRasterDestination`：输出栅格目标。
- `QgsProcessingParameterNumber`：数值。
- `QgsProcessingParameterDistance`：距离。
- `QgsProcessingParameterField`：字段。
- `QgsProcessingParameterEnum`：枚举。
- `QgsProcessingParameterCrs`：坐标参考系。
- `QgsProcessingParameterFile`：文件输入。
- `QgsProcessingParameterFolderDestination`：文件夹输出。

## Processing provider

```python
from qgis.core import QgsProcessingProvider

class MyProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(BufferAlgorithm())

    def id(self):
        return "my_provider"

    def name(self):
        return "My Provider"
```

插件中通常在 `initGui()` 注册 provider，在 `unload()` 移除 provider。provider id 要稳定，避免破坏模型和脚本引用。

## QGIS Server Python 插件

QGIS Server 插件和桌面插件运行时不同。典型目录：

```text
PYTHON_PLUGINS_PATH/
  MyServerPlugin/
    __init__.py
    AccessControl.py
    metadata.txt
```

Server 插件可用于请求/响应过滤、访问控制、服务扩展等。不要假设存在 `iface`、桌面 widgets 或地图 canvas。

## Server 安全和部署

- 请求参数都按不可信输入处理。
- 不在 metadata、日志或配置中保存明文凭据。
- 初始化要轻量，避免每个请求重复昂贵操作。
- 路径、连接、缓存目录由部署配置提供。
- 用实际 QGIS Server 版本、环境变量和 Web Server 配置验证。
