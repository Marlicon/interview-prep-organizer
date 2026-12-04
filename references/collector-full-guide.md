---
name: interview-collector
description: 多平台面经采集指南：五源采集、登录、归一去重、质量体检、合并、聚类、刷题计划、小红书正文与图片补采。
---

# 多平台面经采集指南

面向使用者的精简指南。想了解 agent 执行纪律、实测账本与踩坑记录，见 [AGENT-NOTES.md](AGENT-NOTES.md)。

## 概述

采集引擎是**编排层 + 自带依赖**：牛客接口逆向、Chrome/CDP 基建已内联在 `scripts/collector/vendor/`（约 149KB），换设备只需复制目录，无需 MCP 或外部 skill。增量价值在跨平台归一、去重、分级、题目抽取、聚类与排期。

**五个数据源**：

| 源 | 登录 | 特点 |
|---|---|---|
| 牛客 | 免 | 主力，笔试复盘主阵地 |
| B站专栏 | 免 | 可用，营销软文多，需面经信号过滤 |
| 知乎 | 需登录 | 产出最多，含大厂真题汇总 |
| 小红书 | 需扫码 | 独家公司多；题目多在图片里，需补采 |
| 博客园 | 需过人机验证 | 内容偏旧，需放宽 `--days` |

登录源贡献约 76% 的入选数据，建议登录后再采集。

## 快速开始

```bash
# 1. 依赖：Python 3.8+，安装 requests（浏览器源另需 websockets / pillow）
pip install requests websockets pillow

# 2. 体检（换设备后第一步）
cd scripts/collector
python doctor.py
python collect.py --check              # 各源可用性

# 3. 采集（默认五源全开）
python collect.py --topic "Java后端" --outdir ./output

# 4. 整理
python rebuild.py ./output --check     # 缺陷指标必须全 0
python cluster.py ./output/题库_*.json --profile java-agent
python plan.py ./output/题库_*.json --days 14 --hours 2
```

**关键参数**：

| 参数 | 默认 | 说明 |
|---|---|---|
| `--sources` | `all` | 逗号分隔源名；未登录的浏览器源自动跳过 |
| `--max-kw` | 48 | 关键词上限（来自方向配置矩阵） |
| `--max-page` | 8 | 每词翻页数 |
| `--days` | 730 | 时间窗（天） |
| `--extra` / `--only-extra` | — | 追加 / 仅用自定义关键词（定向采集用） |
| `--wait-login` | 10 分钟 | 登录等待；`0` 关闭等待直接跳过未登录源 |
| `--xhs-scroll` | — | 小红书滚动屏数，越大召回越多越慢 |

**方向配置**：采集词表和知识域由 `profiles/*.json` 驱动，用 `INTERVIEW_PROFILE` 环境变量或 `--profile` 切换，详见 [profiles/README.md](../scripts/collector/profiles/README.md)。

**环境变量**：`HOLD_MINUTES`（登录保活分钟，默认 180）、`IC_CDP_PORT`（CDP 端口，默认 9222）、`WATCH_MINUTES` / `REFRESH_SEC`（小红书登录监听）。

## 登录浏览器源（一次登录长期有效）

```bash
HOLD_MINUTES=60 python login_all.py                 # 打开小红书/知乎/博客园三个 tab 并常驻
WATCH_MINUTES=25 python xhs_login_watch.py           # 小红书专用：长时监听 + 二维码续期
HOLD_MINUTES=90 python login_all.py --keepalive      # 长采集期间纯保活（掉线自动重启 Chrome）
```

在同一持久化 profile（`~/.xhs/chrome-profile`）里完成：

1. **小红书** — 扫码；建议用 `xhs_login_watch.py`，二维码每 100 秒自动续期
2. **知乎** — 扫码或密码登录，标题出现「N 封私信」即成功
3. **博客园** — 点一次人机验证，无需账号

**验证登录**：小红书看 `~/.xhs/cookies.json` 的 mtime 与 `web_session`；知乎看 CDP tab 标题是否离开 `/signin`。注意旧 cookie 会残留，不能只看 `logged_in` 字段。

> 长时间采集（>10 分钟）务必开 `--keepalive` 保活，否则浏览器源会在中途断连。

## 采集脚本索引

```
[体检]  doctor.py / rebuild.py --check
[依赖]  deps.py（把 vendor/ 加入 sys.path）+ vendor/（内联第三方依赖）
[登录]  login_all.py / xhs_login_watch.py
[采集]  collect.py + sources/{nowcoder,bilibili,zhihu,xhs,cnblogs}.py
[归一]  normalize.py（schema/去重/过滤链/三档分级/题目抽取）+ keywords.py + output.py
[合并]  merge.py（多批次跨批去重）
[消费]  cluster.py（知识点分布）+ plan.py（刷题计划）
[补采]  xhs_note_images.py（CDP 取图，推荐）/ xhs_images.py（详情接口取图，备选）
```

断点续采用 `collect_resume.py`（每源完成即落盘 `.collect_state.json`，中断后重跑自动跳过已完成源）。

## 归一与分级

`normalize.py` 处理流程：统一 schema → 跨平台两级去重（uid 精确 + 标题 SimHash）→ 过滤链（噪声 → 面经信号 → 标题党 → 非技术岗 → 时间窗）→ 岗位方向三档分级（A/B/C，C 档剔除）→ 题目抽取。方向词表来自当前 `INTERVIEW_PROFILE` 配置。

## 质量体检

```bash
python rebuild.py <outdir> --check     # 只体检，列出缺陷明细
python rebuild.py <outdir>             # 用当前逻辑重算并覆盖三件套
python rebuild.py <outdir> --topic 安全 # 只处理指定方向
```

读取已有 JSON 的 `posts` 用最新过滤器重算，**无需重跑网络采集**。五项缺陷指标：关键词噪声 / 裸数字开头 / 多句段落 / 疑似碎片 / 前导标点——**交付前必须全为 0**。

## 多批次合并

```bash
python merge.py <outdir> --topic 总库
python merge.py <outdir> --topic 总库 --exclude 端到端验证
```

帖子按 uid + 标题 SimHash 去重；题目按全文 + 前 24 字符近似去重。同一题命中多帖时合并 `all_sources` 而非丢弃，多源出现说明该题更高频。

## 聚类与刷题计划

```bash
python cluster.py <题库json> [--out <md路径>] [--profile <方向配置>]
python plan.py <题库json> --days 14 --hours 2
```

- **聚类**：按当前方向配置的 `domains` 规则分类（规则命中准确、可解释，优于短文本 embedding）。未归类率是词表质量的度量——抽样未归类池，漏掉的真题补 `domains` 词表，漏掉的噪声补过滤规则。
- **计划**：生成可打勾 checklist，每题带原帖链接。按实际总量均摊到每天，避免末日堆积；未归类题打散穿插到各核心域之后。

## 补齐小红书正文与图片

小红书搜索接口无正文，题目多在九宫格图片里。两套补采方式：

```bash
# CDP 取图 + 正文（推荐，绕开风控，能同时拿回正文文字）
python xhs_note_images.py <题库json> --limit 20 --outdir <图片目录>

# 详情接口取图（备选，约 24 秒/条，易触发风控，只适合定向抓高价值帖）
python xhs_images.py <题库json> --limit 15
python xhs_detail.py <题库json> --filter AI安全 --limit 15
```

取图后用 Read 工具直接读 PNG 提题——模型读图优于传统 OCR（对中文排版、彩色标记、多级标题更准）。正文回流用 `reflow_xhs_text.py`。

## 合规提醒

仅供个人学习与求职整理。采集请遵守目标网站条款、控制频率、不采集隐私信息。
