# PyQGIS CLI 到 MCP 服务架构

本文件用于把 `qgis-cli` 的稳定命令封装成 MCP tools。核心原则是：MCP 只暴露受控工具和结构化 schema，不暴露任意 Python 执行入口。

## 服务边界

MCP 服务应是 `qgis-cli` 的薄编排层：

- MCP tool 负责参数 schema、路径校验、超时、进度事件和结果 JSON。
- PyQGIS 运行放在独立命令进程或受控 worker 池中。
- 每个工具都映射到明确命令族，例如 `project_info`、`layer_list`、`processing_run`、`layout_export`。
- 不把 `QgsProject`、图层对象、Qt 对象或 feature iterator 直接放进 MCP 会话状态。

## 推荐运行模型

| 模型 | 适用 | 注意 |
| --- | --- | --- |
| 每个 MCP tool 调一次 `qgis-cli` | 默认方案，隔离强 | 启动慢，但最稳 |
| 常驻 worker 池 | 批处理、交互式会话 | 每次请求后清理 `QgsProject`，崩溃后重启 |
| GUI enabled worker | 插件 smoke、少量 GUI 对象验证 | 需要显示环境，不作为默认路径 |

优先从“每次命令独立启动”做起；只有在性能成为实际瓶颈时，才引入 worker 池。

## MCP 工具命名

建议工具按领域拆分，避免一个万能工具：

| MCP tool | 对应 CLI | 输出 |
| --- | --- | --- |
| `qgis_env_info` | `env info` | QGIS、Python、Qt、GDAL、PROJ 版本 |
| `qgis_project_info` | `project info` | 工程元数据、图层数、layout 数 |
| `qgis_layer_list` | `layer list` | 图层 id、名称、类型、CRS、extent |
| `qgis_feature_query` | `feature query` | 要素 JSON，支持 limit |
| `qgis_processing_describe` | `processing describe` | 参数和输出 schema |
| `qgis_processing_run` | `processing run` | 输出路径、日志、warning |
| `qgis_render_map` | `render map` | 图片输出路径和渲染元数据 |
| `qgis_layout_export` | `layout export-*` | PDF/PNG/SVG 输出路径 |
| `qgis_style_apply` | `style apply` | 样式应用结果 |
| `qgis_plugin_inspect` | `plugin inspect` | metadata、结构、发布风险 |

不要设计 `qgis_python_eval`、`qgis_run_code` 这类工具，除非处在完全隔离的开发沙箱中，并且默认关闭。

## 会话和状态

MCP 会话可以保存轻量状态：

- 最近使用的 allowed root。
- 最近打开的工程路径。
- 用户选择的输出目录。
- 任务 id 和日志路径。

MCP 会话不应保存：

- live `QgsApplication` 指针。
- live `QgsProject`、`QgsMapLayer`、`QgsFeatureIterator`。
- 数据库明文凭据、token、认证密码。
- 用户 profile 内部状态。

如果需要长任务，返回 `task_id`，再提供 `qgis_task_status`、`qgis_task_cancel`、`qgis_task_result`。

## 参数和输出 schema

每个 MCP tool 必须有显式 schema：

- 输入路径必须经过 `allowed-root` 检查。
- 输出路径必须经过 `output-root` 检查。
- 图层必须用 layer id、name 或 datasource 显式定位，不能依赖“当前选中图层”。
- extent 必须包含 CRS。
- 表达式必须先 parse，再执行。
- Processing 参数建议从 JSON object 输入，不拼接 shell 字符串。

统一返回：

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

错误返回必须包含稳定 code，例如 `bad_request`、`path_denied`、`layer_invalid`、`processing_failed`、`qgis_environment_error`。

## 安全策略

- 默认禁止任意 Python 代码执行。
- 默认禁止访问 allowed root 外路径。
- 默认禁止写 output root 外路径。
- 默认不把 provider URI、auth config、token 写入 stdout、stderr、日志或 MCP 返回值。
- 数据库和网络图层必须有超时。
- 对大结果设置 `limit`，必要时返回结果文件路径。
- 对长任务设置 `timeout` 和取消机制。

## 从 CLI 生成 MCP tools 的步骤

1. 先实现并测试对应 `qgis-cli` 命令。
2. 为命令写输入 JSON schema 和输出 JSON schema。
3. 在 MCP tool 中做路径、大小、超时和权限校验。
4. 调用 `qgis-cli`，只解析 JSON stdout。
5. 把 stderr 作为诊断日志保存，不直接暴露敏感内容。
6. 加 MCP 级 smoke：坏路径、坏图层、取消、超时、正常输出。

## 能力边界

适合 MCP 化：

- 工程读取、图层列表、要素查询、Processing、渲染、layout 导出、样式读写、插件检查。

谨慎 MCP 化：

- 数据库、网络图层、点云、网格、时态动画、Atlas 批量输出。

不应默认 MCP 化：

- 鼠标地图工具交互、dock widget 操作、菜单点击、当前 canvas 状态、任意 Python 控制台执行。
