# QGIS 桌面操作 CLI 封装架构

本文件用于把 PyQGIS 能控制的 QGIS 桌面端能力封装成命令行工具。目标是稳定、可批处理、可测试，而不是复刻 GUI 点击流程。

## 基本原则

- CLI 优先调用 `qgis.core`、Processing、layout、renderer 等核心 API。
- 不依赖 `iface`。`iface` 只在 QGIS 控制台/桌面插件中存在，独立 CLI 不可用。
- GUI 交互类能力要拆成可脚本化的数据输入输出。例如“用户点选范围”在 CLI 中应变成 `--extent xmin,ymin,xmax,ymax --crs EPSG:xxxx`。
- 能用 Processing 算法完成的功能，优先封装 `processing.run()`。
- 每个命令都输出结构化 JSON，并使用稳定退出码。
- 文件读写必须经过 allowed root 和输出目录校验。

## 运行时模型

| 模型 | 适用 | 优点 | 风险 |
| --- | --- | --- | --- |
| 每次命令启动 `QgsApplication([], False)` | 大多数 CLI 命令 | 隔离强、状态干净、易测试 | 启动慢 |
| 常驻 worker 进程 | 批量任务、MCP/daemon 后端 | 性能好，可复用 registry | 状态污染、崩溃恢复复杂 |
| GUI enabled `QgsApplication([], True)` | 需要 Qt GUI 对象或插件 smoke | 可覆盖部分桌面对象 | 需要显示环境，CI 复杂 |
| QGIS Server/QGIS Desktop 插件桥接 | 已有服务端/桌面插件 | 复用现有环境 | 不适合纯 CLI，部署复杂 |

默认建议：**命令行工具用独立进程模型，MCP/daemon 再考虑常驻 worker 池**。

## CLI 启动骨架

```python
from qgis.core import QgsApplication

def run_cli(args):
    QgsApplication.setPrefixPath(args.qgis_prefix, True)
    qgs = QgsApplication([], False)
    qgs.initQgis()
    try:
        return dispatch(args)
    finally:
        qgs.exitQgis()
```

命令必须区分三类错误：

- 参数错误：退出码 `2`，输出 `{"ok": false, "error": {"code": "bad_request"}}`。
- QGIS 环境错误：退出码 `3`，输出 `{"ok": false, "error": {"code": "qgis_environment_error"}}`。
- 运行时/数据错误：退出码 `1`，输出结构化错误和可诊断 message。

## 命令输入输出规范

推荐统一输出：

```json
{
  "ok": true,
  "result": {},
  "warnings": [],
  "metadata": {
    "qgis_version": "3.44",
    "elapsed_ms": 123
  }
}
```

错误输出：

```json
{
  "ok": false,
  "error": {
    "code": "layer_invalid",
    "message": "图层加载失败",
    "details": {}
  },
  "warnings": []
}
```

## 命令族设计

建议顶层命令族：

- `env`：QGIS 版本、prefix、provider、Processing registry 诊断。
- `project`：工程读写、图层树、变量、layout 列表。
- `layer`：加载、列出、样式、过滤、选择、导出。
- `feature`：查询、增删改、字段、空间查询。
- `geometry`：buffer、clip、intersect、union、difference、fix、transform。
- `raster`：加载、统计、裁剪、重采样、渲染。
- `processing`：列算法、查参数、运行算法。
- `expression`：验证表达式、按图层/feature 计算表达式。
- `render`：按图层/工程/extent/scale 导出 PNG。
- `layout`：列 layout、导出 PDF/PNG/SVG、atlas。
- `style`：加载/保存 QML/SLD、应用 renderer。
- `plugin`：检查插件 metadata、资源、打包、加载 smoke。
- `label`：检查、启用、禁用标注配置。
- `datasource`：检查 provider、数据库/网络连接和数据源子图层。
- `form`：检查字段约束、默认值、编辑器 widget、关系配置。
- `mesh`、`pointcloud`、`vectortile`、`temporal`：先提供 inspect/info 类命令，再逐步开放导出。
- `mcp`：导出 tool schema、worker smoke 和长任务状态。

## 状态管理

- 默认无状态：每个命令显式输入工程、图层、输出路径。
- 对批量命令可支持 `--session-file`，但 session 必须可序列化、可恢复。
- 不把 live `QgsProject`、`QgsVectorLayer`、Qt 对象跨进程或跨请求保存。

## 不适合直接封装为 CLI 的 GUI 操作

- 依赖用户鼠标/键盘的 `QgsMapTool` 交互。
- 依赖 `iface` 的菜单、工具栏、message bar、dock widget 操作。
- 依赖当前可视 canvas 状态且没有显式参数的操作。

这些能力应改造成显式参数、脚本化数据模型或插件 smoke 测试。

## MCP 服务化

当 CLI 需要提供给模型或其他自动化系统调用时，MCP 服务只做受控编排：

- 每个 MCP tool 映射到一个明确 CLI 命令，不提供万能 Python 执行工具。
- tool 输入使用 JSON schema，路径字段统一套 allowed root 和 output root 校验。
- 长任务返回 `task_id`，再通过状态、取消、结果工具查询。
- 常驻 worker 只能保存轻量会话信息；每次请求后清理工程、临时层和日志上下文。
- MCP 返回只使用 CLI 的 JSON stdout，stderr 作为脱敏诊断日志。

更详细的 tool 命名、会话状态和安全策略见 [mcp-service-architecture.md](mcp-service-architecture.md)。
