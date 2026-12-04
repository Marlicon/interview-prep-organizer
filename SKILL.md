---
name: interview-prep-organizer
description: 面经全流程工作台：多平台采集（牛客/B站/知乎/小红书/博客园）→ 标准化拆题 → 自测查漏 → 分类归档 → 高频标记 → 知识网络 → 面后复盘（含录音转写）。把面经拆成"通用部分 + 非通用部分"，沉淀为可持续填充的八股知识网络，并生成分域刷题计划。当用户提出"调研并整理面经""采集面经""多平台面经汇总""某方向面经""刷题计划""面试题分类""整理 Java/Agent 八股重点""总结高频面试题""把这份面经归类""面经标准化""录音转面经""面试复盘""面经复盘""帮我看看大厂最近问什么"等需求时使用。
agent_created: true
---

# 面经调研与整理（Interview Prep Organizer）

## Overview

把零散面经转化为结构化、可持续生长的知识网络。核心判断：真正反复考的通用考点就那么几个，提炼、分类、标记出来比从头硬背高效。

能力模块：**调研采集**（五源引擎）· **拆题自测**（通用/非通用拆分）· **知识网络**（聚合、计数、高频标记、刷题计划）· **复盘闭环**（面后回流、录音转写）。

## 核心原则

1. **只深挖通用部分**：每篇面经 = 通用考点（可跨公司复用）+ 非通用部分（与个人项目强绑定，前期跳过）。
2. **自测驱动查漏**：先自问能否答出；答不出再查资料，写**精简、可复述**的答案要点，目标不是复制长文。
3. **高频即重点**：出现 ≥3 次或覆盖 ≥3 家公司的考点置顶标记。
4. **分类归档建网络**：MySQL 归 MySQL、Redis 归 Redis，板块间建关联，绝不堆在一个文件里。
5. **持续填充 + 70% 规则**：掌握约 70% 高频考点就去实战，面后立即复盘回流。

## Workflow Decision Tree

| 用户输入 | 入口 |
|---|---|
| 采集面经 / 多平台汇总 / 刷题计划 | Phase 1（采集引擎） |
| 给出面经链接或要求联网调研 | Phase 1（抓取受限按 `sources-and-search.md` 降级，绝不编造） |
| 提供面经文本 / 截图 / 本地文件 | Phase 2（跳过采集；要 JSON 则按 `normalization-rules.md`） |
| 提供面试录音 / 要求转写 | Phase 6 录音入口（`scripts/transcribe/`） |
| 已有知识库要完善 / 归类 / 标记 | Phase 3（读取现有文档为锚点） |
| 模拟面试 / 面后复盘 | Phase 6（结果回流文档） |

信息不足时先确认岗位方向、公司层级与输出位置。**诚信底线：题目必须来自真实面经或用户材料，不得编造、不得按标题数字虚报收获。**

## Phase 1 — 调研采集

明确岗位方向、公司层级、样本量（前期 15–20 篇）。每篇登记来源/公司/岗位/时间/链接/原文摘要，用 `assets/interview-record-template.md` 记录。来源与检索词见 `references/sources-and-search.md`。

**采集引擎**（`scripts/collector/`，自带 vendor，复制即用）：

```bash
cd "<skill目录>/scripts/collector"
python doctor.py                                    # 换设备后体检
python dirconfig.py                                 # 查看方向配置
python collect.py --check                           # 各源可用性
INTERVIEW_PROFILE=java-agent python collect.py --topic "Java后端" --outdir <输出目录>
python rebuild.py <输出目录> --check                # 缺陷指标必须全 0
python merge.py <输出目录> --topic 总库             # 多批合并
INTERVIEW_PROFILE=java-agent python cluster.py <题库json>   # 聚类（须与采集同配置）
python plan.py <题库json> --days 14 --hours 2       # 刷题计划
```

方向配置由 `profiles/*.json` 驱动，默认 `general`，用 `INTERVIEW_PROFILE` 或 `--profile` 切换，详见 [profiles/README.md](scripts/collector/profiles/README.md)。完整命令、登录流程、脚本索引见 [collector-full-guide.md](references/collector-full-guide.md)；agent 执行纪律与 82 条踩坑见 [AGENT-NOTES.md](references/AGENT-NOTES.md)。

**三条硬纪律**：
1. 登录源贡献约 76% 数据，未登录须走 `--wait-login` 引导用户登录，不得直接用免登录源糊弄；唯一例外是用户明确说"不用登录"，且须注明覆盖缩水。
2. 标题带"面试真题库"、附"考生参考答案"的多为 AI 生成售卖题库，归入附录标注「非真实面经」，不与真题混排。
3. 题目必须带来源帖标题与 URL；图片长文写明"录得 N 道 + M 道未公开"，不按标题宣称收获。

## Phase 2 — 逐篇拆解与自测

1. 拆成通用 / 非通用两部分，非通用标记后跳过。
2. 逐条提取问题原文，必要时归一化为标准题干。
3. **自测**：能答出记"已掌握"、补一两句要点；答不出记"待补"，查资料后写简洁答案要点。
4. 按 `references/taxonomy.md` 判定分类，登记为结构化记录。

判定规则、答案来源优先级、去重合并见 `references/processing-rules.md`。

**标准化拆题**（用户要 JSON 时）：按 `references/normalization-rules.md` 输出，`index` 从 1 连续递增，文件名 `yyyyMMdd_HHmmss_SSS公司_岗位_轮次.json`。占位符：自我介绍 `$[自我介绍]`、项目强相关 `$[非八股项目问答]`、AI Coding `$[AICoding]:题`、手撕 `$[手撕]:题`、反问 `$[反问]`。判断原则：换一个候选人这题仍成立就保留为普通技术题。只输出题目、不写答案；行为类与 AI/Agent 通用知识即使出现在项目追问中也要保留。

## Phase 3 — 分类归档

按 `references/taxonomy.md` 建板块（Java 基础、JVM、并发、Spring、MySQL、Redis、消息队列、分布式、计网、OS、算法、Agent / 大模型、项目场景等）。用 `assets/knowledge-base-template.md` 结构写入；同考点跨面经重复时合并为一条并累加来源。每条保留：标准题干、答案要点、出现次数、来源公司、掌握状态、关联考点。

## Phase 4 — 频次统计与重点标记

统计出现次数与覆盖公司数，降序排列。≥3 次或 ≥3 家公司 → **高频重点**（置顶）；2 次 → 次要；1 次 → 普通。生成高频清单置顶作为背诵优先级。面经多时用 `scripts/organize.py` 自动聚合计数。

## Phase 5 — 生成知识网络文档

产出主文档（默认 `八股知识网络.md`）：高频清单 → 分类板块 → 待补清单 → 更新日志。顶部维护分类索引与锚点链接，形成网络而非线性列表。已有文档则追加/合并更新，保留历史。

## Phase 6 — 实战面试与复盘闭环

覆盖约 70% 高频考点后提示进入实战。面后记录被问题、答得不好的题、追问方式，回流知识网络对应分类，更新次数与掌握状态。用 `assets/review-log-template.md` 记录，结论必须回写主文档。

**录音入口**：见 `references/transcribe-full-guide.md`（含实录与逐题解析写法规范）。

```bash
python -c "import faster_whisper"   # 缺依赖：pip install -r scripts/transcribe/requirements.txt
python "<skill目录>/scripts/transcribe/transcribe.py" "<录音文件>" -l zh -m small
```

首次下载模型（small ~460MB）需提前告知；HuggingFace 连不上用 `HF_ENDPOINT=https://hf-mirror.com HF_HUB_DISABLE_XET=1`。整理成"面试官：/回答："实录 → 提炼 Q1/Q2 → 每题四要素（回答要点、诚实评价、标准回答、知识点）→ 算法题单独成板块 → 总结建议。全程本地处理，评价要诚实，回答要点必须来自转写稿。

## 交付前自检

- 所有考点来自真实面经或用户材料，无杜撰。
- 每条通用考点有分类、答案要点、出现次数、掌握状态。
- 非通用题目已剥离另列；高频重点已置顶；知识网络含索引与锚点。
- 明确告知覆盖进度与下一步建议。

## Resources

**scripts/**
- `organize.py`：结构化记录聚合、计数、高频标记、知识网络生成与增量更新。
- `collector/`：五源采集引擎（见 [collector-full-guide.md](references/collector-full-guide.md)）。
- `transcribe/`：faster-whisper 转写 + requirements。
- `generate_filename.py`：标准化拆题文件名。

**references/**
- `taxonomy.md`：分类体系与典型考点。
- `sources-and-search.md`：来源、检索词模板、筛选标准、降级策略。
- `processing-rules.md`：通用/非通用判定、自测标准、答案来源、频次阈值、知识网络维护。
- `collector-full-guide.md`：采集指南（五源、登录、命令、脚本索引）。
- `AGENT-NOTES.md`：agent 执行纪律、82 条踩坑、实测漏斗基线。
- `normalization-rules.md`：面经标准化 JSON 规则（含实录写法细则）。
- `transcribe-full-guide.md`：录音转面经完整流程。

**assets/**（模板）：`knowledge-base-template.md`（知识网络主文档）、`interview-record-template.md`（单篇面经记录）、`review-log-template.md`（复盘记录）、`report-template.md`（录音转写报告）。
