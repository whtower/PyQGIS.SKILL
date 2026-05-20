# QGIS CLI 运行时与安全边界

本文件定义把 QGIS 桌面端能力封装为 CLI/MCP/daemon 时的安全边界。

## 路径边界

- 所有输入路径必须落在 `--allowed-root` 内。
- 所有输出路径必须落在 `--output-root` 内。
- 解析 symlink 后再判断路径，防止跳出根目录。
- 临时目录由 CLI 创建，任务结束清理，调试模式可保留。

## 禁止项

- 禁止暴露“执行任意 Python 代码”的命令。
- 禁止把用户输入直接拼入 SQL、表达式或 provider URI。
- 禁止在日志和 JSON 输出里打印密码、token、完整数据库 URI。
- 禁止默认启用网络访问；网络图层需要显式开关、超时和认证策略。
- 禁止跨请求保存 live QGIS/Qt 对象。

## 数据源和认证

- 数据库连接使用 `QgsDataSourceUri` 或安全配置。
- 凭据使用 `QgsAuthManager` 和 auth config id。
- CLI 输出只显示脱敏 URI。
- 支持从环境变量或独立配置文件读取非敏感参数。

## 进程隔离

默认每个 CLI 命令独立进程。常驻 worker 必须具备：

- 超时和取消。
- 崩溃重启。
- 每个请求清理 `QgsProject`、临时图层、Processing context。
- 内存使用监控。
- 明确的 session 生命周期。

## GUI 与 headless

- `QgsApplication([], False)` 适合核心 API、Processing、工程、图层、渲染和 layout 导出。
- 需要 Qt GUI 对象或插件启停 smoke 时使用 GUI enabled，并准备显示环境。
- 不能在 headless CLI 中依赖 `iface`。

## 错误结构

错误必须结构化：

```json
{
  "ok": false,
  "error": {
    "code": "path_not_allowed",
    "message": "输入路径不在 allowed root 内",
    "details": {
      "path": "/data/outside/file.gpkg"
    }
  }
}
```

推荐错误码：

- `bad_request`
- `path_not_allowed`
- `output_not_allowed`
- `qgis_environment_error`
- `project_read_error`
- `layer_invalid`
- `processing_algorithm_not_found`
- `processing_run_error`
- `render_error`
- `layout_export_error`
- `timeout`

## 验证要求

最小 smoke：

- `env info` 能输出 QGIS 版本。
- `project info` 能读取 fixture 工程。
- `layer list` 能列图层。
- `processing describe native:buffer` 能输出参数。
- `processing run native:buffer` 能生成输出。
- `render map` 能生成非空 PNG。
- `layout export-pdf` 能生成非空 PDF。
