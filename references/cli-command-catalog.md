# QGIS CLI 命令目录

本目录定义把 PyQGIS 能力封装成 `qgis-cli` 时的建议命令。实现时应保证每个命令有参数 schema、JSON 输出、退出码和测试 fixture。

## 通用参数

- `--qgis-prefix`：QGIS 安装前缀。
- `--project`：输入 `.qgz/.qgs` 工程。
- `--profile`：QGIS profile 或临时 profile。
- `--json`：输出 JSON。
- `--allowed-root`：允许访问的数据根目录，可重复。
- `--output-root`：允许写入的输出根目录。
- `--timeout`：命令超时。

## 环境命令

| 命令 | 功能 | 关键 API |
| --- | --- | --- |
| `env info` | 输出 QGIS/Python/Qt/GDAL/PROJ 版本 | `QgsApplication` |
| `env providers` | 列出 data provider | provider registry |
| `env processing-providers` | 列出 Processing provider | processing registry |
| `env algorithms` | 列算法摘要 | `QgsApplication.processingRegistry()` |

## 工程命令

| 命令 | 功能 |
| --- | --- |
| `project info --project a.qgz` | 工程路径、标题、CRS、图层数、layout 数 |
| `project save --project a.qgz --out b.qgz` | 另存工程 |
| `project variables --project a.qgz` | 输出工程变量 |
| `project layer-tree --project a.qgz` | 输出图层树 JSON |
| `project layouts --project a.qgz` | 列 layout |
| `project relations --project a.qgz` | 列工程关系 |
| `project temporal --project a.qgz` | 输出工程时态设置 |

## 图层命令

| 命令 | 功能 |
| --- | --- |
| `layer list --project a.qgz` | 列图层 id、name、type、source、CRS、extent |
| `layer load-vector --source data.gpkg --name roads --out project.qgz` | 加载矢量图层 |
| `layer load-raster --source dem.tif --name dem --out project.qgz` | 加载栅格图层 |
| `layer export --layer roads --format GPKG --out roads.gpkg` | 导出图层 |
| `layer style-apply --layer roads --qml roads.qml` | 应用 QML 样式 |
| `layer style-save --layer roads --out roads.qml` | 保存 QML 样式 |
| `layer datasource-inspect --source data.gpkg` | 检查数据源、provider 和 layer 列表 |
| `layer load-postgis --uri uri.json --name roads --out project.qgz` | 加载数据库图层 |
| `layer load-wms --url ... --layers ... --out project.qgz` | 加载网络服务图层 |

## 要素和字段命令

| 命令 | 功能 |
| --- | --- |
| `feature query --layer roads --where "type='A'" --limit 100` | 属性查询 |
| `feature query --bbox xmin,ymin,xmax,ymax --crs EPSG:4326` | 空间查询 |
| `feature get --fid 1` | 按 FID 读取 |
| `feature update --fid 1 --set status=ok` | 更新属性 |
| `feature delete --fid 1` | 删除要素 |
| `field add --name status --type string` | 添加字段 |
| `field drop --name old_status` | 删除字段 |
| `field calculate --target len --expression "$length"` | 字段计算 |
| `field constraints --layer roads` | 输出字段约束和默认值 |
| `form inspect --layer roads` | 输出表单、编辑器 widget 和关系配置 |

## 几何命令

| 命令 | 功能 |
| --- | --- |
| `geometry buffer --distance 10` | buffer |
| `geometry fix` | 修复几何 |
| `geometry transform --target-crs EPSG:3857` | 坐标转换 |
| `geometry clip --overlay boundary.gpkg` | 裁剪 |
| `geometry intersect --overlay other.gpkg` | 相交 |
| `geometry dissolve --field region` | 融合 |
| `geometry validate` | 检查几何有效性 |
| `geometry measure --area --length` | 面积/长度计算 |

优先复用 Processing 算法；自写几何逻辑时必须处理 CRS、多部件、无效几何。

## Processing 命令

| 命令 | 功能 |
| --- | --- |
| `processing list` | 列算法 |
| `processing describe native:buffer` | 输出参数和输出 schema |
| `processing run native:buffer --params params.json` | 运行算法 |
| `processing run --set INPUT=roads.gpkg --set DISTANCE=10` | 命令行传参 |
| `processing providers` | 列 provider |
| `processing history-export --out history.json` | 导出可复现处理记录 |

## 渲染和 Layout 命令

| 命令 | 功能 |
| --- | --- |
| `render map --project a.qgz --layers roads,dem --extent ... --out map.png` | 导出地图图片 |
| `render layer --source roads.gpkg --style roads.qml --out roads.png` | 单图层渲染 |
| `layout export-pdf --project a.qgz --layout Main --out map.pdf` | 导出 PDF |
| `layout export-image --layout Main --out map.png --dpi 300` | 导出图片 |
| `layout export-svg --layout Main --out map.svg` | 导出 SVG |
| `layout atlas-export --layout Main --out-dir atlas` | Atlas 批量导出 |
| `layout inspect --layout Main` | 输出 layout item、atlas、页面设置 |

布局导出重点 API 是 `QgsLayoutExporter`。地图渲染需要 `QgsMapSettings` 和 render job。

## 样式和标注命令

| 命令 | 功能 |
| --- | --- |
| `style inspect --layer roads` | 输出 renderer、symbol layer、标注摘要 |
| `style apply --layer roads --qml roads.qml` | 应用 QML |
| `style save --layer roads --out roads.qml` | 保存 QML |
| `style set-single-symbol --layer roads --symbol symbol.json` | 设置单一符号 |
| `style set-rule-based --layer roads --rules rules.json` | 设置规则渲染 |
| `label inspect --layer roads` | 输出标注配置 |
| `label enable --layer roads --field name` | 启用简单标注 |
| `label disable --layer roads` | 禁用标注 |

## 栅格和高级数据命令

| 命令 | 功能 |
| --- | --- |
| `raster info --source dem.tif` | 输出 band、extent、CRS、nodata |
| `raster stats --source dem.tif --band 1` | 输出统计 |
| `raster identify --point x,y --crs EPSG:4326` | 像元识别 |
| `raster render --source dem.tif --style dem.qml --out dem.png` | 栅格渲染 |
| `raster calc --params calc.json --out result.tif` | 栅格计算 |
| `mesh info --source model.2dm` | 输出网格元数据和时间步 |
| `pointcloud info --source cloud.laz` | 输出点云范围、点数、索引状态 |
| `vectortile inspect --source url-or-mbtiles` | 输出矢量瓦片源和样式摘要 |
| `temporal frames --project a.qgz` | 输出时态帧列表 |

## 插件命令

| 命令 | 功能 |
| --- | --- |
| `plugin inspect --path plugin_dir` | 检查 metadata 和目录结构 |
| `plugin compile-resources --path plugin_dir` | 编译 Qt 资源 |
| `plugin package --path plugin_dir --out plugin.zip` | 打包 |
| `plugin smoke --path plugin_dir` | 干净 profile 启停 smoke |

## MCP 服务命令

| 命令 | 功能 |
| --- | --- |
| `mcp schema-export --out tools.json` | 导出 MCP tool schema |
| `mcp smoke --allowed-root data --output-root out` | 对 MCP 映射命令做烟测 |
| `mcp worker-start --profile temp` | 启动受控 worker |
| `mcp worker-stop --id worker-1` | 停止 worker |
| `mcp task-status --task-id t1` | 查询长任务 |

## 安全命令策略

- 默认禁止任意 Python 代码执行。
- 默认禁止访问 allowed root 外路径。
- 写输出必须在 output root 内。
- 数据库连接、auth config、token 不进入 stdout/stderr。
- 支持 `--dry-run` 输出将执行的 QGIS 操作。
