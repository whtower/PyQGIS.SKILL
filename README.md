# PyQGIS.SKILL

版本：`3.44.0`  
对应 QGIS：`3.44`

`PyQGIS.SKILL` 是一个面向 Codex/AI coding agent 的 QGIS Python 二次开发 skill。它把 QGIS 官方文档、PyQGIS API、本地检索脚本和中文开发作业手册组织在一起，用于支撑 QGIS 桌面插件、独立 PyQGIS 脚本、Processing 算法、QGIS Server 插件、桌面端操作 CLI 封装和 MCP 服务化设计。

本仓库是知识与工作流 skill，不是已经实现好的 `qgis-cli` 或 MCP server。

## 能力覆盖

- QGIS 桌面插件：`metadata.txt`、`classFactory(iface)`、`initGui()`、`unload()`、资源、UI、地图工具、发布检查。
- PyQGIS 核心开发：工程、图层、矢量/栅格、几何、CRS、表达式、编辑事务、后台任务、日志、认证。
- Processing 与 Server：Processing algorithm/provider、子算法调用、QGIS Server Python 插件、安全与部署边界。
- 桌面能力 CLI 化：headless `QgsApplication`、命令族设计、JSON 输出、退出码、路径边界、运行时隔离。
- MCP 服务化：tool schema、allowed root/output root、长任务 `task_id`、worker 池、安全禁止项。
- 高级能力入口：渲染、Layout、Atlas、样式、标注、数据库/网络图层、Mesh、Point Cloud、Vector Tile、Temporal、3D。

## 本地资料

本仓库随附 QGIS 3.44 相关本地资料，便于离线检索和稳定引用：

- PyQGIS API HTML：`vendor/pyqgis-api/3.44/`
- QGIS Documentation RST：`vendor/qgis-documentation/`
- 官方 API inventory 与页面清单：`references/generated/`
- 中文主题索引和开发手册：`references/*.md`

当前覆盖验证：

- PyQGIS API 页面：`2150/2150`
- QGIS Documentation RST：`353/353`
- API 符号索引：约 `29319` 条符号记录

## 快速使用

在仓库根目录运行本地检索：

```bash
python3 scripts/search_skill.py QgsVectorLayer 编辑
python3 scripts/search_skill.py Processing provider
python3 scripts/search_skill.py MCP allowed-root schema
python3 scripts/search_skill.py QgisInterface iface GUI
```

验证 skill 结构、中文本地化、API 覆盖和检索能力：

```bash
python3 scripts/validate_skill.py
```

查看官方资料覆盖率：

```bash
python3 scripts/report_coverage.py
python3 scripts/report_documentation_coverage.py
```

## 作为 Codex Skill 使用

把本仓库放入 Codex 可发现的 skills 目录，或在本地工作区中直接引用 `SKILL.md`。触发名为：

```text
$pyqgis-development
```

典型提示：

```text
使用 $pyqgis-development 评审这个 QGIS 插件是否正确处理 initGui/unload 生命周期。
使用 $pyqgis-development 设计把 QGIS layout 导出封装成 CLI 的命令和测试。
使用 $pyqgis-development 为 qgis-cli 生成 MCP tool schema 和安全边界。
```

## 仓库结构

```text
.
├── SKILL.md
├── VERSION
├── agents/
│   └── openai.yaml
├── references/
│   ├── core-patterns.md
│   ├── plugin-development.md
│   ├── desktop-cli-architecture.md
│   ├── desktop-operation-capability-matrix.md
│   ├── cli-command-catalog.md
│   ├── cli-runtime-safety.md
│   ├── mcp-service-architecture.md
│   └── generated/
├── scripts/
│   ├── search_skill.py
│   ├── validate_skill.py
│   ├── report_coverage.py
│   └── report_documentation_coverage.py
└── vendor/
    ├── pyqgis-api/3.44/
    └── qgis-documentation/
```

## CLI/MCP 开发建议

如果目标是把 QGIS 桌面端能力封装成 CLI 或 MCP 服务，建议按以下顺序推进：

1. 先用 `references/desktop-operation-capability-matrix.md` 判断能力是否适合 CLI 化。
2. 用 `references/desktop-cli-architecture.md` 定义运行时模型、命令输入输出、退出码和状态管理。
3. 用 `references/cli-command-catalog.md` 生成第一批命令族，例如 `env`、`project`、`layer`、`feature`、`processing`、`render`、`layout`。
4. 用 `references/cli-runtime-safety.md` 固化路径边界、认证、日志脱敏、超时和 worker 清理。
5. 用 `references/mcp-service-architecture.md` 将稳定 CLI 命令映射为 MCP tools。

不建议把鼠标绘制、菜单点击、dock widget 表单交互、当前 canvas 选择等 GUI 状态直接做成普通 CLI。应改造成显式参数、坐标序列、图层 id、feature id、extent 或 JSON 配置。

## 版本策略

版本号与本仓库内置 QGIS 资料版本保持一致。

- `3.44.0`：对应 QGIS/PyQGIS `3.44` 官方资料。
- 如果切换到 QGIS `3.46`，仓库版本应提升为 `3.46.0`。
- 如果只修改 README、脚本或中文参考资料，但不切换 QGIS 资料版本，可使用 `3.44.1`、`3.44.2` 这类补丁版本。

## 刷新资料

刷新官方 API 和文档副本时运行：

```bash
python3 scripts/build_api_inventory_index.py
python3 scripts/fetch_public_sources.py --from-inventory --inventory-limit 100 --max-time 25
python3 scripts/fetch_public_sources.py --docs-tree --max-time 35
python3 scripts/build_source_index.py
python3 scripts/build_api_symbol_index.py
python3 scripts/validate_skill.py
```

## 许可与来源

本 skill 的手写说明、脚本和结构化索引用于辅助 PyQGIS 二次开发。`vendor/` 目录内资料来自 QGIS 官方公开文档和 PyQGIS API 页面，使用和再分发时应遵守 QGIS 项目及其文档的原始许可。
