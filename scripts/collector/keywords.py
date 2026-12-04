# -*- coding: utf-8 -*-
"""关键词矩阵 —— 从方向配置动态加载，支持任意求职方向。

设计原则
--------
单关键词在各站点普遍有召回上限（牛客 ~400 条），必须用矩阵交叉扩召回。
四条主线：岗位线、技术考点线、生态线、公司线，均来自当前方向配置。

方向配置
--------
默认用 profiles/general.json（通用软件工程）。切换方式：
    INTERVIEW_PROFILE=java-agent python collect.py ...    # 内置配置名
    INTERVIEW_PROFILE=/path/to/my.json python collect.py  # 自定义文件
详见 dirconfig.py 与 profiles/README.md。

注意：本模块在 import 时加载一次配置，进程内切换需调用 reload_config()。
"""

from dirconfig import get_config, GLOBAL

# ---------- 全局规则（与方向无关，所有方向通用）----------
SUFFIXES = ["面经", "面试", "面试题", "一面", "二面", "实习面试"]
STRICT_EXP_SOURCES = GLOBAL["strict_exp_sources"]
CLICKBAIT_PUNCT = GLOBAL["clickbait_punct"]

# 非技术岗硬排除（标题命中即剔）—— 几乎所有技术方向都适用
NON_TECH_EXCLUDE = {
    "法务", "法律", "律师", "知识产权", "合同", "诉讼", "法学", "司法",
    "财务", "会计", "税务", "审计岗", "内审", "风险管理", "风控岗",
    "投资", "投研", "券商", "银行管培", "管培", "人力", "HR面",
    "行政", "销售", "市场营销", "商务", "采购",
}

# 噪声/软文（标题命中即丢）—— 通用营销噪声
NOISE_WORDS = {
    "全套资料", "资料领取", "选型参考", "平台选型", "训练营", "报名",
    "限时", "免费领", "扫码", "公众号", "优惠", "招生", "内推码",
    "刷题班", "保offer", "包就业", "课程推荐", "付费咨询", "私信领",
    # --- B站专栏专属噪声 ---
    "软考", "备考", "考证", "证书含金量", "含金量", "学习计划",
    "学习路线", "零基础", "入门教程", "自学", "网课", "视频教程",
    "培训机构", "就业前景", "薪资待遇", "转行", "接单", "副业",
    "工具推荐", "神器", "白嫖", "领取", "关注我", "一篇搞懂",
    "看这一篇", "收藏", "干货分享", "知识点总结",
}

# 面经必要信号 —— 仅对营销噪声重的源启用
EXP_SIGNAL_WORDS = {
    "面经", "面试", "一面", "二面", "三面", "四面", "hr面", "总裁面",
    "交叉面", "面试题", "面试官", "offer", "oc", "凉经", "挂了",
    "笔试", "实习面", "校招", "秋招", "春招", "答辩",
    "面真题", "真题", "第n面", "已挂", "已过", "复盘", "面试复盘",
    "面筋", "面试记录", "面试分享",
}

# 标题党特征
CLICKBAIT_WORDS = {
    "速戳", "哇哦", "家人们", "一键解锁", "来救场", "通关宝典",
    "拿走", "轻松获取", "轻松通关", "轻松应对", "太实用", "赶紧",
    "别再", "还不知道", "码住", "冲冲冲", "绝了", "救命",
    "yyds", "打包带走", "无脑", "直接背", "闭眼入", "帮你拿offer",
}

# 短英文缩写词 —— 词边界匹配，防误命中（各方向通用）
BOUNDARY_KEYWORDS = {
    "AI", "MPC", "TEE", "DLP", "KMS", "JWT", "WAF", "XSS",
    "CSRF", "SSRF", "RBAC", "TLS", "SAST", "DAST", "SDL", "EDR",
    "MCP", "A2A", "RAG", "CoT", "ToT", "LLM", "TTFT", "SSE",
    "JVM", "GC", "GIL", "IO", "NIO", "RPC", "QPS", "TPS", "API", "SDK",
    "SQL", "Vue", "React", "HTTP", "TCP", "Node",
}


# ---------- 方向相关表：从配置动态加载 ----------
def _cfg():
    return get_config()


def reload_config(profile=None):
    """切换方向配置后刷新模块级派生表。"""
    global ROLE_WORDS, TECH_POINTS, AGENT_ECOSYSTEM, COMPANIES
    global DIRECTION_KEYWORDS, ROLE_TITLE_WORDS, OTHER_ROLE_WORDS
    c = get_config(profile, reload=True)
    ROLE_WORDS = c["role_words"]
    TECH_POINTS = c["tech_points"]
    AGENT_ECOSYSTEM = c["ecosystem"]
    COMPANIES = c["companies"]
    DIRECTION_KEYWORDS = set(c["direction_keywords"]) | set(ROLE_WORDS) | set(TECH_POINTS) | set(AGENT_ECOSYSTEM) | set(c["role_title_words"])
    ROLE_TITLE_WORDS = set(ROLE_WORDS) | set(c["role_title_words"]) | {
        "开发工程师", "研发", "校招", "秋招", "春招",
    }
    OTHER_ROLE_WORDS = set(c["other_role_words"])
    return c


# 首次加载
reload_config()


def build_matrix(extra=None, with_company=True, max_kw=48, with_agent=True):
    """生成关键词矩阵。

    排序：岗位线 → 公司线 → 技术考点线 → 生态线，
    保证 max_kw 截断时岗位、公司与技术考点都能覆盖到。
    """
    out = []
    for r in ROLE_WORDS:
        out.append(f"{r} 面经")
    if with_company:
        for c in COMPANIES:
            out.append(f"{c} 面经")
    for t in TECH_POINTS:
        out.append(f"{t} 面试")
    if with_agent:
        for t in AGENT_ECOSYSTEM:
            out.append(f"{t} 面试")
    if extra:
        for e in extra:
            e = e.strip()
            if not e:
                continue
            out.append(e if any(s in e for s in SUFFIXES) else f"{e} 面经")

    seen, uniq = set(), []
    for q in out:
        if q not in seen:
            seen.add(q)
            uniq.append(q)
    return uniq[:max_kw]


def current_profile_name():
    return _cfg()["_name"]
