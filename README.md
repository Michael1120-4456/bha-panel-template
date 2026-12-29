# BHA Panel Template

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg) ![Release](https://img.shields.io/badge/release-v1.0.0-blue.svg) ![Home Assistant](https://img.shields.io/badge/Home%20Assistant-read--only-41BDF5.svg)

深色、只读的 Home Assistant 总览面板模板。**零前端框架、零 CDN、零构建**，一个 HTML + 一个配置文件 + 一个示例数据文件即可运行，通过 HA 原生 `iframe` 卡片挂载。

![示例数据渲染预览](preview-example.png)

> 上图由 `bha_data.example.json`（全虚构值，RFC 5737 文档网段）渲染，不含任何真实家庭信息。

## 特性

- **工具栏式交互**：搜索栏、全选、只看注意/异常、状态标签、CSV 导出、分区清晰（总览页）
- **第二页暂隐藏**：「设备（按类型）」页尚未开发完成，入口与页面已隐藏，仅保留数据契约待后续启用
- **配置驱动**：标题、卡片、地图、网络拓扑节点与连线全部写在 `bha_config.js`，改配置不改 HTML
- **动态拓扑**：SVG 正交连线风格，Mesh 节点状态点与 IP 行随 `bha_data.json` 实时更新
- **地图示意**：内置 Web Mercator 瓦片拼图，无 Leaflet/Mapbox 依赖
- **只读观测**：无控制按钮，不调用任何 HA 写接口
- **60 秒轮询**：`fetch(dataUrl)` 带 cache-busting

## 文件

| 文件 | 作用 |
|---|---|
| `bha_panel.html` | 面板主体（HTML/CSS/原生 JS） |
| `ha_map.html` | 位置示意地图页，读 `bha_config.js` 的 `map` 段 |
| `bha_config.js` | 唯一需要改的配置文件 |
| `bha_data.example.json` | 完整数据契约示例（全虚构值，RFC 5737 文档网段） |
| `deploy.sh` | 备份优先的部署脚本，默认只预览 |
| `check_template.py` | 脱敏 / 数据契约 / 语法自检 |

## 快速开始

1. 复制 `bha_panel.html`、`ha_map.html`、`bha_config.js` 到 HA 的 `/config/www/`
2. 按自家情况编辑 `bha_config.js`（标题、地图经纬度、拓扑节点与 `dataKey`、状态卡）
3. 让采集器把数据写到 `/config/www/bha_data.json`（格式见 `bha_data.example.json`）
4. HA 总览添加原生 `iframe` 卡片：`/local/bha_panel.html?v=<时间戳>`；改版后更新时间戳并重启 HA 以清缓存

或使用部署脚本（在 HA 宿主机执行）：

```bash
bash deploy.sh                            # 预览计划，不写文件
bash deploy.sh --apply                    # 备份同名文件后部署前端
bash deploy.sh --apply --dashboard --restart   # 同时写入总览 iframe 并重启 HA
bash deploy.sh --apply --with-example-data     # 暂无真实采集器时先看示例效果
```

## 数据契约（顶层字段）

`updated`, `weather`, `indoor`, `ha`, `devices`, `nas`, `network`, `coffee`, `presence`, `bridge`, `stale`。

`devices` 为「类型 → `[{n, v, s, e}]`」映射（名称/值/状态/实体 ID）；`network.mesh` 的 `name` 与 `bha_config.js` 中拓扑节点的 `dataKey` 对应即可自动联动状态点。

## 验收与回退

```bash
python3 check_template.py   # 期望: PASS 0 finding
bash deploy.sh              # 查看将备份哪些文件
```

每次 `--apply` 都会给被覆盖文件生成 `.bak-<YYYYMMDD-HHMMSS>`；`--dashboard` 也会备份 `.storage/lovelace`。回退只需将备份改回原名并重启 HA。

## 隐私与许可

- 模板不含任何真实家庭地址、坐标、内网 IP、MAC、SSID、设备名或账号凭据。
- `check_template.py` 只检查模板静态文件；运行产生的 `bha_data.json` 含真实家庭数据，已加入 `.gitignore`，**请勿提交到公开仓**。
- 面板主体零外部依赖；地图页为可选功能，启用时会加载高德公开瓦片，可将 `features.map` 设为 `false` 或替换 `ha_map.html` 的瓦片 URL 关闭外部请求。
- 示例坐标取公开地标「小米深圳大厦」（`22.515952, 113.947561`），与任何真实家庭地址无关。
- 面板本身只读，不采集、不上传任何数据；采集器由用户自行提供。
- MIT License，见 `LICENSE`。

## 支持 / Support

若这个模板对你有帮助，可自愿支持后续维护（纯支持，不绑定任何功能，模板完全免费）：

- 爱发电 / Afdian：https://afdian.com/a/tzl8693
- Ko-fi：https://ko-fi.com/tzl8693

If this template is useful, you may voluntarily support maintenance — no features are gated behind donations.
