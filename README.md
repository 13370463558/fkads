# fkads

基于 [GOODBYEADS](https://github.com/8680/GOODBYEADS) 的广告域名列表生成的 V2Ray / Xray `geosite` 规则文件，分类名为 `fkads`，每 12 小时自动更新。

## 下载

[fkads.dat](https://raw.githubusercontent.com/13370463558/fkads/master/fkads.dat)

## 使用

1. 将 `fkads.dat` 放到 V2Ray / Xray 的资源目录（与 `geosite.dat` 同目录，例如 Linux 的 `/usr/local/share/v2ray/`、v2rayN 的 `bin` 目录）。
2. 在路由规则的 `domain` 中使用 `ext:fkads.dat:fkads`：

```json
{
  "type": "field",
  "domain": ["ext:fkads.dat:fkads"],
  "outboundTag": "block"
}
```

`fkads.dat` 是独立文件，不会影响官方 `geosite.dat`；文件内只有 `fkads` 一个分类（dat 内代码为 `FKADS`，Xray 会转大写查找，V2Ray 大小写不敏感），条目均为 `domain:` 类型（匹配域名本身及其子域名）。

## 说明

- 域名来源：[8680/GOODBYEADS](https://github.com/8680/GOODBYEADS) 的 `data/rules/ad-domain.txt`
- 构建时会清洗无效条目、去重，并移除被父域覆盖的冗余子域
- 构建脚本：`build.py`；自动更新工作流：`.github/workflows/update.yml`
