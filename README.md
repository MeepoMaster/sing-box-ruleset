# About

MeepoMaster 的 sing-box / Mihomo 远程规则集。

上游来自 [DustinWin / ruleset_geodata](https://github.com/DustinWin/ruleset_geodata)、[217heidai / adblockfilters](https://github.com/217heidai/adblockfilters) 和 [TG-Twilight / AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)，并合并本地自定义规则。

## 当前构建关系

```text
上游 JSON + source 中的本地输入
  → scripts/build_rules.py
  → 临时 build JSON
  ├─ source/*.json → 根目录 *.srs
  └─ scripts/build_mrs.py → 根目录 *.mrs
```

- `source/*.json`：sing-box 规则源；正常构建时也会回退读取。
- 根目录 `*.srs`：sing-box 远程规则产物。
- 根目录 `*.mrs`：Mihomo 远程规则产物，与 SRS 使用同批上游数据。
- `source/*.txt`：本地自定义输入，不是自动同步产物。
- `source/cn.list`、`source/adg-*.yaml`、`source/emby.list` 等旧格式已退役，不再提供。

## app 规则的特殊处理

`applications.json` 上游将 `package_name` 和 `process_name` 放在不同规则中。`build_rules.py` 会保留全部上游规则，再把 `source/process.txt` 合并到 `process_name`，生成 `source/app.json` 和根目录 `app.srs`。

Mihomo 的 `PRODUCTS_DOMAIN` 不包含 `app`，因此不生成 `app.mrs`。旧版 Mihomo/Clash 配置继续使用根目录 `app.list`：

```text
source/app-legacy.txt + source/app.json
  → scripts/build_app_list.py
  → app.list
```

`source/app-legacy.txt` 是需要保留的旧兼容条目；`app.json` 则持续接收上游及 `process.txt` 的新增进程。不要用较短的自定义进程表直接覆盖 `app.list`。

## Steam 分流顺序

```text
steam-download 直连 → games-cn 国内服务 → games 游戏平台代理
```

`steam-download` 只包含内容目录、CM 测距及明确需要直连的下载域名，不包含商店、社区或宽泛的 `steamcontent.com`。
