# Interview Prep Organizer · 面经全流程工作台

多平台面经采集 → 标准化拆题 → 自测查漏 → 分类归档 → 高频标记 → 知识网络 → 面后复盘。

把零散面经转化为结构化、持续生长的知识网络。真正反复考的通用考点就那么几个，提炼、分类、标记出来比从头硬背高效。**面向所有求职方向**——不绑定 Java 或安全，用一份 JSON 配置定义你的方向。

## 功能

- **五源采集**：牛客、B站、知乎、小红书、博客园，自带依赖；断点续采，中断不丢数据
- **智能清洗**：跨平台去重、软文过滤、面经信号识别、岗位方向三档分级、时间窗过滤
- **题目抽取**：从正文提取题目，支持小红书图片长文补采（CDP + 读图）
- **知识网络**：考点归一化 + 出现次数/覆盖公司统计 + 高频标记 + 答案要点
- **分域刷题计划**：按方向优先级和频次生成每日安排

## 快速开始

```bash
pip install requests websockets pillow
cd scripts/collector
python doctor.py && python collect.py --check

python dirconfig.py                                   # 查看方向配置
INTERVIEW_PROFILE=java-agent python collect.py --topic "Java后端" --outdir ./output
python rebuild.py ./output --check                    # 缺陷必须全 0
python cluster.py ./output/题库_*.json --profile java-agent
python plan.py ./output/题库_*.json --days 14 --hours 2
```

免登录源（牛客 + B站）开箱即用；浏览器源（知乎/小红书/博客园）需 Chrome/Edge 并扫码登录一次。详见 [采集指南](references/collector-full-guide.md)。

## 自定义方向

内置 `general`（通用）、`java-agent`、`security`、`frontend` 四个配置。切换只需一个环境变量：

```bash
INTERVIEW_PROFILE=security python collect.py --topic "安全工程师" --outdir ./out
```

复制 `scripts/collector/profiles/general.json` 改 `role_words` / `tech_points` / `companies` / `domains` 即可自定义，其余过滤规则可继承。详见 [profiles/README.md](scripts/collector/profiles/README.md)。

## 文档

| 文档 | 内容 |
|---|---|
| [SKILL.md](SKILL.md) | 六阶段完整工作流与触发规则 |
| [collector-full-guide.md](references/collector-full-guide.md) | 采集指南：五源、登录、命令、脚本 |
| [processing-rules.md](references/processing-rules.md) | 通用/非通用判定、自测标准、频次阈值 |
| [normalization-rules.md](references/normalization-rules.md) | 面经标准化 JSON 规则（含实录写法） |
| [taxonomy.md](references/taxonomy.md) | 八股分类体系 |
| [sources-and-search.md](references/sources-and-search.md) | 来源、检索词、筛选与降级 |
| [transcribe-full-guide.md](references/transcribe-full-guide.md) | 录音转面经流程 |
| [AGENT-NOTES.md](references/AGENT-NOTES.md) | agent 执行纪律、82 条踩坑、实测基线 |

## 许可证与来源

- 原创部分：**MIT**（[LICENSE](LICENSE)）
- `scripts/collector/vendor/` 内联第三方代码（xiaohongshu-skills、nowcoder-interview-crawler），著作权归原作者，完整声明见 [NOTICE.md](NOTICE.md)
- 仅供个人学习与求职整理；采集请遵守网站条款、控制频率、不采集隐私信息

适用：WorkBuddy / Claude Code 等支持 SKILL.md 的 Agent 环境，也可独立运行 `scripts/`；Windows / macOS / Linux，浏览器源需 Chrome 或 Edge。
