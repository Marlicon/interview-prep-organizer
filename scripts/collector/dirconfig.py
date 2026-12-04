# -*- coding: utf-8 -*-
"""方向配置加载器 —— 让采集词表与知识域可自定义。

设计目标
--------
本 skill 面向所有求职者，不绑定特定技术方向。用户用一个 JSON 文件定义
自己的方向（岗位词、技术考点、目标公司、知识域），采集与聚类都读它。

配置优先级（从高到低）
--------------------
1. 显式传入 profile 路径（函数参数 / --profile）
2. 环境变量 INTERVIEW_PROFILE
3. 内置默认 profiles/general.json（通用软件工程方向）

用法（在游戏脚本里）
--------------------
    from dirconfig import get_config
    cfg = get_config()                      # 自动按环境变量/默认加载
    cfg["role_words"]                       # 岗位词列表
    cfg["tech_points"]                      # 技术考点
    cfg["domains"]                          # [(域名, [关键词...]), ...]

用法（命令行）
--------------
    INTERVIEW_PROFILE=/path/to/my.json python collect.py ...
    python cluster.py <题库json> --profile /path/to/my.json
"""
import os
import json
import io

HERE = os.path.dirname(os.path.abspath(__file__))
BUILTIN_PROFILES = os.path.join(HERE, "profiles")
DEFAULT_PROFILE = "general"
ENV_VAR = "INTERVIEW_PROFILE"


def _resolve(path_or_name):
    """把配置名或路径解析为实际文件路径。"""
    if not path_or_name:
        return None
    # 环境变量 / 显式路径
    p = os.path.expanduser(str(path_or_name))
    if os.path.isfile(p):
        return p
    # 内置 profile 名（profiles/<name>.json）
    builtin = os.path.join(BUILTIN_PROFILES, p + ("" if p.endswith(".json") else ".json"))
    if os.path.isfile(builtin):
        return builtin
    # 相对 HERE 的路径
    rel = os.path.join(HERE, p)
    if os.path.isfile(rel):
        return rel
    return None


# 配置字段默认值 —— 用户配置只需覆盖关心的字段
_DEFAULTS = {
    "name": "通用软件工程",
    "role_words": [],
    "tech_points": [],
    "ecosystem": [],
    "companies": [],
    "domains": [],
    "role_title_words": [],
    "direction_keywords": [],
    "other_role_words": [],
    "non_tech_exclude": [],
    "noise_words": [],
    "exp_signal_words": [],
    "clickbait_words": [],
    "boundary_keywords": [],
}

# 与方向无关的全局规则（所有方向通用，不放在 profile 里）
GLOBAL = {
    "strict_exp_sources": {"bilibili", "xhs", "cnblogs"},
    "clickbait_punct": ("！！", "!!", "？！", "?!", "！？"),
}


def load_profile(path_or_name=None):
    """加载方向配置，返回规范化后的 dict。"""
    target = _resolve(path_or_name) or _resolve(os.getenv(ENV_VAR)) or \
        _resolve(os.path.join(BUILTIN_PROFILES, DEFAULT_PROFILE + ".json"))
    if not target or not os.path.isfile(target):
        raise FileNotFoundError(
            "方向配置不存在：%s。可用内置配置：general / java-agent / security / frontend"
            % target)

    with io.open(target, encoding="utf-8") as f:
        raw = json.load(f)

    cfg = dict(_DEFAULTS)
    cfg.update(raw)

    # 规范化 domains: [[name, [kw...]], ...] -> [(name, [kw...]), ...]
    cfg["domains"] = [
        (d[0], list(d[1])) for d in cfg["domains"] if isinstance(d, (list, tuple)) and len(d) == 2
    ]
    # 列表字段去重保序
    for k in ("role_words", "tech_points", "ecosystem", "companies",
              "role_title_words", "direction_keywords", "other_role_words",
              "non_tech_exclude", "noise_words", "exp_signal_words",
              "clickbait_words", "boundary_keywords"):
        cfg[k] = list(dict.fromkeys(cfg[k]))
    cfg["_path"] = target
    cfg["_name"] = cfg["name"]
    return cfg


# 单例缓存（同一进程内只加载一次）
_CACHED = {}


def get_config(path_or_name=None, reload=False):
    key = path_or_name or os.getenv(ENV_VAR) or DEFAULT_PROFILE
    if reload or key not in _CACHED:
        _CACHED[key] = load_profile(path_or_name)
    return _CACHED[key]


def available_profiles():
    """列出内置可用配置。"""
    if not os.path.isdir(BUILTIN_PROFILES):
        return []
    return sorted(
        f[:-5] for f in os.listdir(BUILTIN_PROFILES)
        if f.endswith(".json")
    )


if __name__ == "__main__":
    print("内置方向配置：", ", ".join(available_profiles()))
    c = get_config()
    print("当前配置：", c["_name"], "->", c["_path"])
    print("岗位词：", len(c["role_words"]), "| 技术考点：", len(c["tech_points"]),
          "| 公司：", len(c["companies"]), "| 知识域：", len(c["domains"]))
