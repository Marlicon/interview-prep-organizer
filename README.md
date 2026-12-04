# Interview Prep Organizer · 面经全流程工作台

> 多平台面经采集 → 标准化拆题 → 自测查漏 → 分类归档 → 高频标记 → 知识网络 → 面后复盘

把零散的面经转化成一份**结构化、可持续生长**的八股知识网络。核心判断是：真正反复考的通用考点其实就那么几个，把它们提炼、分类、标记出来，比从头硬背高效得多。

**面向所有求职方向**——不绑定 Java、安全或任何特定岗位，通过一份 JSON 配置定义你的方向即可。

## 能做什么

- **五源采集**：牛客、B站专栏、知乎、小红书、博客园，自带依赖（`vendor/`），复制目录即可用
- **智能清洗**：跨平台去重、软文过滤、面经信号识别、岗位方向三档分级、时间窗过滤
- **题目抽取**：从面经正文提取题目，支持小红书图片长文补采（CDP + 读图）
- **断点续采**：每个源完成即落盘，中断不丢数据
- **知识网络**：标准考点归一化 + 出现次数/覆盖公司统计 + 高频标记 + 答案要点
- **分域刷题计划**：按方向优先级和频次生成可执行的每日安排

## 快速开始

```bash
# 1. 依赖：Python 3.8+，安装 requests
pip install requests websockets pillow

# 2. 体检
cd scripts/collector
python doctor.py
python collect.py --check

# 3. 选方向（默认 general，可切换内置或自定义）
python dirconfig.py
INTERVIEW_PROFILE=java-agent python collect.py --topic "Java后端" --outdir ./output

# 4. 整理成知识网络
python rebuild.py ./output --check
python cluster.py ./output/题库_*.json --profile java-agent
python plan.py ./output/题库_*.json --days 14 --hours 2
```

免登录源（牛客 + B站）开箱即用；浏览器源（知乎/小红书/博客园）需要 Chrome/Edge 并扫码登录一次。完整登录流程与 82 条实测踩坑见 [`references/collector-full-guide.md`](references/collector-full-guide.md)。

## 自定义方向

这是本仓库与"绑定单一方向的面经工具"的核心区别。见 [`scripts/collector/profiles/README.md`](scripts/collector/profiles/README.md)。

内置配置：`general`（通用）、`java-agent`、`security`（安全）、`frontend`（前端）。

```bash
# 切换方向只需一个环境变量
INTERVIEW_PROFILE=security python collect.py --topic "安全工程师" --outdir ./sec-output
```

自定义时复制 `profiles/general.json`，改 `role_words` / `tech_points` / `companies` / `domains` 即可，其余过滤规则可继承。

## 方法论

skill 的核心不是"收集更多面经"，而是：

1. **只深挖通用部分**：每篇面经 = 通用考点 + 个人项目题，后者前期忽略
2. **自测驱动查漏**：先自问能否讲清，答不出再查资料，写精简答案
3. **高频即重点**：出现 ≥3 次或覆盖 ≥3 家公司 → 高频重点，置顶
4. **分类归档建网络**：MySQL 归 MySQL、Redis 归 Redis，板块间建立关联
5. **以笔记为锚点持续填充**：后续遇到新题只需往对应分类填进去
6. **70% 规则**：掌握约 70% 高频考点就去实战，面后立即复盘回流

完整规则见 [`references/processing-rules.md`](references/processing-rules.md)。

## 目录结构

```
├── SKILL.md                      # 主流程（WorkBuddy skill 入口）
├── assets/                       # 文档模板
├── references/                   # 详细规则与指南
│   ├── collector-full-guide.md   # 采集完整指南（五源账本、踩坑、质量体检）
│   ├── processing-rules.md       # 通用/非通用判定、频次阈值、知识网络维护
│   ├── normalization-rules.md    # 面经标准化 JSON 规则
│   └── ...
└── scripts/
    ├── organize.py               # 考点聚合 + 知识网络文档生成
    ├── transcribe/               # 录音转面经
    └── collector/                # 采集引擎
        ├── collect.py            # 主入口
        ├── dirconfig.py          # 方向配置加载器
        ├── profiles/             # ★ 方向配置（自定义改这里）
        ├── vendor/               # 第三方内联依赖（见 NOTICE.md）
        └── ...
```

## 许可证与来源

- 本项目原创部分：**MIT**，见 [LICENSE](LICENSE)
- `scripts/collector/vendor/` 内联了第三方代码（xiaohongshu-skills、nowcoder-interview-crawler），著作权归原作者，**完整来源声明见 [NOTICE.md](NOTICE.md)**
- 合规提醒：仅供个人学习与求职整理，采集请遵守目标网站条款、控制频率、不采集隐私信息

## 适用环境

- WorkBuddy / Claude Code 等支持 SKILL.md 的 Agent 环境（作为 skill 安装）
- 也可独立使用 `scripts/` 下的 Python 脚本
- Windows / macOS / Linux；浏览器源需 Chrome 或 Edge（Chromium 内核）
