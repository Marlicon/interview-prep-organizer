# 方向配置（Profiles）

本 skill 不绑定任何特定求职方向。采集词表、分级规则、知识域全部由这里的 JSON 配置驱动。想采集什么方向的面经，就定义一份自己的配置。

## 快速开始

```bash
# 用内置默认（通用软件工程）
python collect.py --sources all --max-kw 40

# 切换到内置的其他方向
INTERVIEW_PROFILE=java-agent python collect.py --sources all
INTERVIEW_PROFILE=security python collect.py --sources all
INTERVIEW_PROFILE=frontend python collect.py --sources all

# 聚类时用同样配置（重要：聚类要和采集用同一份配置）
INTERVIEW_PROFILE=java-agent python cluster.py <题库.json>
# 或命令行显式指定
python cluster.py <题库.json> --profile java-agent
```

Windows PowerShell 设环境变量：
```powershell
$env:INTERVIEW_PROFILE = "java-agent"
python collect.py --sources all
```

## 内置配置

| 配置名 | 方向 |
|---|---|
| `general` | 通用软件工程（默认）—— 后端/全栈/前端通用考点 |
| `java-agent` | Java 后端 / Agent / 全栈 |
| `security` | 安全 / AI 安全（skill 原始预设方向） |
| `frontend` | 前端开发 |

## 自定义你的方向

复制 `general.json` 为 `my-direction.json`，修改以下字段：

### 核心字段（决定采集什么）

| 字段 | 类型 | 说明 | 示例 |
|---|---|---|---|
| `name` | string | 配置名，打印用 | `"我的方向：数据分析"` |
| `role_words` | list[str] | 岗位词，生成「X 面经」 | `["数据分析师", "数据开发"]` |
| `tech_points` | list[str] | 技术考点，生成「X 面试」 | `["SQL", "Python", "Pandas"]` |
| `ecosystem` | list[str] | 生态/扩展词 | `["数据仓库", "ETL"]` |
| `companies` | list[str] | 目标公司，生成「X 面经」 | `["腾讯", "字节"]` |
| `domains` | list[[str, list[str]]] | 知识域及关键词，用于聚类 | `[["SQL", ["sql","join","窗口函数"]]]` |

### 过滤字段（决定排除什么）

| 字段 | 说明 |
|---|---|
| `role_title_words` | 标题命中即认定为「本方向岗位」的词 |
| `direction_keywords` | 方向相关度词（用于分级打分） |
| `other_role_words` | 其他方向词，标题命中则降档 |
| `non_tech_exclude` | 非技术岗，标题命中直接剔除 |
| `noise_words` | 软文/广告噪声，标题命中直接丢弃 |
| `exp_signal_words` | 面经必要信号（营销噪声重的源启用） |
| `clickbait_words` | 标题党特征词 |
| `boundary_keywords` | 短英文缩写，用词边界匹配防误命中 |

未填写的字段会继承 `general.json` 的默认值，`domains` 等核心字段建议显式定义。

### 配置示例：数据分析方向

```json
{
  "name": "数据分析",
  "role_words": ["数据分析师", "数据开发", "BI工程师"],
  "tech_points": ["SQL", "Python", "Pandas", "统计学"],
  "ecosystem": ["数据仓库", "ETL", "数据建模", "A/B测试"],
  "companies": ["腾讯", "字节", "美团", "阿里"],
  "domains": [
    ["SQL 与数据库", ["sql", "join", "窗口函数", "索引", "优化"]],
    ["Python 数据处理", ["python", "pandas", "numpy", "数据处理"]],
    ["统计学与分析方法", ["统计", "假设检验", "回归", "ab测试"]],
    ["业务理解", ["业务", "指标", "留存", "转化", "分析框架"]]
  ],
  "role_title_words": ["数据分析", "数据开发", "BI", "开发工程师"],
  "direction_keywords": ["数据", "分析", "sql", "python", "数仓"],
  "other_role_words": ["安全", "前端", "嵌入式", "产品经理"]
}
```

使用：
```bash
INTERVIEW_PROFILE=/绝对路径/my-direction.json python collect.py --sources all
```

## 设计说明

- 配置在进程启动时加载一次（`dirconfig.py` 有缓存），切换配置需新开进程或调用 `reload_config()`。
- `collect.py`（采集）和 `cluster.py`（聚类）必须用同一份配置，否则词表与知识域对不上。
- `keywords.py` 中与方向无关的通用规则（噪声词、标题党、非技术岗排除）仍内置在代码里，各方向共享；`other_role_words` 等方向敏感字段从配置读取。
