# -*- coding: utf-8 -*-
"""题库知识点聚类 —— 把扁平题目列表变成可用的复习地图。

为什么需要
--------
484 道题的扁平列表无法直接用于备考：不知道哪块考得多、哪块没覆盖、
按什么顺序复习。本脚本按安全领域知识体系做规则聚类，输出：
  1) 各知识域题目数与占比（识别高频考点）
  2) 每域题目清单（带来源链接）
  3) 覆盖缺口提示（哪些域题量偏少）

为什么用规则而不是 embedding
---------------------------
安全领域术语边界清晰（SQL注入/XSS/SSRF 各自明确），规则命中准确率高
且可解释、可审计；embedding 聚类结果不稳定且难解释来源。
题目短（中位 31 字）时规则更可靠。

用法
----
    python cluster.py <题库json路径> [--out <md路径>]
"""
import os
import re
import sys
import json
import io

# ---------- 知识域定义（有序，先匹配的优先）----------
# 每域: (域名, [关键词...])  关键词大小写不敏感
# ---------- 知识域定义：从方向配置动态加载（有序，先匹配的优先）----------
# 每域: (域名, [关键词...]) 关键词大小写不敏感
# 切换方向：INTERVIEW_PROFILE=<配置名或路径>，或 cluster.py --profile <...>
from dirconfig import get_config

DOMAINS = get_config()["domains"]


_CURRENT_CFG = get_config()


def reload_domains(profile=None):
    """切换方向配置后刷新知识域。"""
    global DOMAINS, _CURRENT_CFG
    _CURRENT_CFG = get_config(profile, reload=True)
    DOMAINS = _CURRENT_CFG["domains"]
    return DOMAINS
OTHER = "其他 · 未归类"


def classify(text):
    """返回命中的域列表（一题可属多域）。"""
    low = text.lower()
    hits = []
    for name, kws in DOMAINS:
        for kw in kws:
            if kw in low:
                hits.append(name)
                break
    return hits or [OTHER]


def build(questions):
    """返回 (域 -> 题目列表, 统计)。"""
    buckets = {}
    multi = 0
    for q in questions:
        text = q.get("question") or ""
        doms = classify(text)
        if len(doms) > 1:
            multi += 1
        for d in doms:
            buckets.setdefault(d, []).append(q)
    order = [n for n, _ in DOMAINS] + [OTHER]
    ordered = [(d, buckets[d]) for d in order if d in buckets]
    ordered.sort(key=lambda x: -len(x[1]))
    return ordered, {"multi_domain": multi}


def render(path_json, out_md):
    with io.open(path_json, encoding="utf-8") as f:
        d = json.load(f)
    qs = d.get("questions") or []
    if not qs:
        print("题库为空")
        return 1

    ordered, stat = build(qs)
    total = len(qs)

    L = []
    L.append("# 面经题库 · 知识点分布")
    L.append("")
    L.append("- 题目总数：**%d**" % total)
    L.append("- 知识域数：%d" % len(ordered))
    L.append("- 跨域题目：%d（一题命中多个知识域）" % stat["multi_domain"])
    L.append("")
    L.append("> 分类基于安全领域术语规则匹配，可解释、可追溯。"
             "一题可归属多个域，故各域题数之和大于题目总数。")
    L.append("")

    # ---- 分布总览 ----
    L.append("## 分布总览")
    L.append("")
    L.append("| 知识域 | 题数 | 占比 | 强度 |")
    L.append("|---|---:|---:|---|")
    for name, items in ordered:
        pct = 100.0 * len(items) / total
        bar = "█" * max(1, int(round(pct / 2)))
        L.append("| %s | %d | %.1f%% | %s |" % (name, len(items), pct, bar))
    L.append("")

    # ---- 复习优先级建议 ----
    top = [n for n, i in ordered if n != OTHER][:5]
    thin = [(n, len(i)) for n, i in ordered
            if n != OTHER and len(i) <= max(3, int(total * 0.015))]
    L.append("## 复习优先级")
    L.append("")
    L.append("**高频优先（题量最大的 5 个域）**")
    for i, n in enumerate(top, 1):
        L.append("%d. %s" % (i, n))
    L.append("")
    if thin:
        L.append("**题量偏少的域**（可能是采集覆盖不足，也可能确实少考）")
        for n, c in thin:
            L.append("- %s（%d 道）" % (n, c))
        L.append("")

    # ---- 各域题目 ----
    L.append("## 各域题目清单")
    L.append("")
    for name, items in ordered:
        L.append("### %s（%d 道）" % (name, len(items)))
        L.append("")
        for q in items:
            src = q.get("source", "")
            url = q.get("from_url", "")
            n = q.get("source_count", 1)
            mark = " `×%d源`" % n if n and n > 1 else ""
            L.append("- %s%s　<sub>[%s](%s)</sub>"
                     % (q.get("question", ""), mark, src, url))
        L.append("")

    with io.open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print("题目 %d 道 -> %d 个知识域" % (total, len(ordered)))
    print("")
    for name, items in ordered:
        print("  %-24s %4d  %5.1f%%"
              % (name, len(items), 100.0 * len(items) / total))
    print("")
    print("已输出: %s" % out_md)
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    src = sys.argv[1]
    out = None
    profile = None
    if "--out" in sys.argv:
        i = sys.argv.index("--out")
        if i + 1 < len(sys.argv):
            out = sys.argv[i + 1]
    if "--profile" in sys.argv:
        i = sys.argv.index("--profile")
        if i + 1 < len(sys.argv):
            profile = sys.argv[i + 1]
    if not out:
        base = os.path.basename(src).replace("题库_", "知识点分布_")
        out = os.path.join(os.path.dirname(src),
                           base.rsplit(".", 1)[0] + ".md")
    if profile:
        reload_domains(profile)
    print("方向配置: %s | 知识域 %d 个" % (_CURRENT_CFG["_name"], len(DOMAINS)))
    return render(src, out)


if __name__ == "__main__":
    sys.exit(main())
