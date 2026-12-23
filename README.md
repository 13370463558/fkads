# fkads

基于 [GOODBYEADS](https://github.com/8680/GOODBYEADS) 的去广告规则生成的 V2Ray / Xray `geosite` 规则文件，分类名为 `fkads`，每 72 小时自动更新。

本仓库复用 GOODBYEADS 的域名生产流程：每次运行都从上游规则源重新下载、合并、提取域名，再生成 `fkads.dat`，不依赖 GOODBYEADS 仓库中已提交的旧 txt。

## 下载

[fkads.dat](https://raw.githubusercontent.com/13370463558/fkads/master/fkads.dat)

```text
https://raw.githubusercontent.com/13370463558/fkads/master/fkads.dat
```

## 使用

### v2rayNG（Android）

v2rayNG 不会直接读取手机存储中的文件，需要先导入到应用的资源目录：

1. 打开 v2rayNG → 左上角菜单 → **设置** → **资源文件**
2. 点击右上角 **+** → **添加资源**：
   - **添加文件**：选择下载好的 `fkads.dat`
   - 或 **添加 URL**：备注填 `fkads.dat`（备注即保存到 `app_assets` 的文件名，必须带 `.dat`，否则 `ext:fkads.dat:...` 会报找不到文件），URL 填上面的下载链接
3. 在 **路由设置** 中添加规则，白名单必须放在所有拦截规则（包括 `geosite:category-ads-all`）之前：

| 顺序 | 域名 | 出站 |
| :---- | :---- | :---- |
| 1 | `ext:fkads.dat:fkads-whitelist` | direct |
| 2 | `ext:fkads.dat:fkads` | block |

### V2Ray / Xray 桌面或服务端

1. 将 `fkads.dat` 放到资源目录（与 `geosite.dat` 同目录，例如 Linux 的 `/usr/local/share/v2ray/`、v2rayN 的 `bin` 目录）。
2. 在路由规则的 `domain` 中使用 `ext:fkads.dat:fkads`。

`fkads.dat` 是独立文件，不会影响官方 `geosite.dat`，内含两个分类（dat 内代码均为大写，Xray 会转大写查找，V2Ray 大小写不敏感），条目均为 `domain:` 类型（匹配域名本身及其子域名）：

- `fkads`：广告域名（来自 `ad-domain.txt`）
- `fkads-whitelist`：白名单域名（来自 `allow.txt` 中 `@@||domain^` 条目）

白名单需要放在广告拦截规则之前才会生效：

```json
"rules": [
  {"type": "field", "domain": ["ext:fkads.dat:fkads-whitelist"], "outboundTag": "direct"},
  {"type": "field", "domain": ["ext:fkads.dat:fkads"], "outboundTag": "block"}
]
```

## 说明

- 上游规则源、合并与域名提取脚本来自 [8680/GOODBYEADS](https://github.com/8680/GOODBYEADS)（MIT License），见 `data/python/` 与 `data/mod/`
- 生成流程：`sync_whitelist.py` 检查并同步上游 `data/mod/whitelist.txt` → `dl.py` 下载上游规则 → `merge.py` 合并去重 → `filter-dns.py` 提取 DNS 规则 → `domain_list.py` 提取域名 → `geosite.py` 清洗并编码为 geosite dat
- 自动更新工作流：`.github/workflows/update.yml`
