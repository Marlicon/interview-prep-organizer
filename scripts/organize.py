#!/usr/bin/env python3
"""面经记录聚合与知识网络文档生成器。

读取一份或多份结构化面经 JSON（文件或目录），按考点聚合、统计出现次数与公司覆盖、
标记高频重点，并生成 Markdown 知识网络文档。用于本 skill 的 Phase 4–5。

用法：
    python organize.py --input records.json --output 八股知识网络.md
    python organize.py --input ./records_dir --output out.md --threshold 3 --append \
        --direction "Java 后端 / Agent" --owner "张三"

输入 JSON 结构（详见 assets/interview-record-template.md）：
{
  "records": [
    {
      "platform": "牛客", "company": "字节跳动", "role": "Java后端",
      "round": "一面", "date": "2026-09", "url": "...",
      "questions": [
        {
          "text": "HashMap 底层实现与扩容机制",
          "aliases": ["HashMap底层原理"],
          "category": "Java 基础与集合",
          "type": "common",              # common=通用部分；specific=非通用（项目/简历）
          "status": "待补",              # 已掌握 / 模糊 / 待巩固 / 待补 / 待确认
          "answer": "结论：数组+链表/红黑树…（精简可复述）",
          "source": "JavaGuide",
          "related": ["ConcurrentHashMap"],
          "followups": ["为什么不直接用红黑树"]
        }
      ]
    }
  ]
}

统计规则：同一记录内重复题干只计 1 次；aliases 用于合并不同问法；
status 取所有记录中最需关注的；answer 取最长非空版本。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

# 分类展示顺序（与 references/taxonomy.md 保持一致）
CATEGORY_ORDER = [
    "Java 基础与集合", "JVM", "并发与多线程", "Spring 生态", "MySQL", "Redis",
    "消息队列", "分布式与微服务", "计算机网络", "操作系统",
    "算法与数据结构", "设计模式与系统设计", "Agent / 大模型应用", "项目与场景题（备查）",
]

# 状态紧急度：数字越小越需要关注
STATUS_RANK = {
    "待补": 0, "待确认": 1, "待巩固": 2, "模糊": 3,
    "已掌握": 4, "需本人按简历准备": 5, "": 6,
}
NEEDS_WORK = {"待补", "待确认", "待巩固", "模糊"}


class DSU:
    """并查集，用于按别名合并同一考点的不同问法。"""

    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def normalize(text: str) -> str:
    """归一化题干：去空白、统一小写，便于合并。"""
    return re.sub(r"\s+", "", str(text).strip()).lower()


def anchor(text: str) -> str:
    """生成 Markdown 锚点（兼容中文标题）。"""
    s = str(text).strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)  # 保留中文、字母、数字、下划线、连字符、空格
    return s.replace(" ", "-")


def load_records(inputs):
    """从文件或目录加载 records。"""
    files = []
    for p in inputs:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                if name.lower().endswith(".json"):
                    files.append(os.path.join(p, name))
        elif os.path.isfile(p):
            files.append(p)
        else:
            print(f"[警告] 输入不存在，已跳过：{p}", file=sys.stderr)

    records = []
    for f in files:
        try:
            with open(f, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            print(f"[警告] 读取失败，已跳过 {f}: {exc}", file=sys.stderr)
            continue
        recs = data.get("records", []) if isinstance(data, dict) else []
        if not recs:
            print(f"[警告] 未找到 records，已跳过：{f}", file=sys.stderr)
        records.extend(recs)

    if not records:
        print("[错误] 没有任何有效面经记录，退出。", file=sys.stderr)
        sys.exit(1)
    return records


def aggregate(records):
    """合并同考点，统计次数、公司覆盖、状态、答案等。"""
    dsu = DSU()
    for rec in records:
        for q in rec.get("questions", []):
            base = normalize(q.get("text", ""))
            if not base:
                continue
            dsu.find(base)
            for alias in q.get("aliases", []) or []:
                dsu.union(base, normalize(alias))

    agg = {}
    counted = set()  # (root, record_index) 保证同一记录内同考点只计一次

    for idx, rec in enumerate(records):
        company = str(rec.get("company", "") or "").strip()
        platform = str(rec.get("platform", "") or "").strip()
        for q in rec.get("questions", []):
            root = dsu.find(normalize(q.get("text", "")))
            if not root:
                continue
            if (root, idx) in counted:
                continue
            counted.add((root, idx))

            qtype = q.get("type", "common")
            status = ("需本人按简历准备" if qtype == "specific"
                      else str(q.get("status", "") or ""))
            d = agg.setdefault(root, {
                "names": Counter(), "companies": set(), "platforms": set(),
                "category": Counter(), "type": qtype, "status": status,
                "answer": "", "source": "", "related": set(),
                "followups": set(), "occurrences": 0,
            })

            d["occurrences"] += 1
            d["names"][q.get("text", "").strip()] += 1
            if company:
                d["companies"].add(company)
            if platform:
                d["platforms"].add(platform)
            if q.get("category"):
                d["category"][q["category"]] += 1
            if STATUS_RANK.get(status, 6) < STATUS_RANK.get(d["status"], 6):
                d["status"] = status
            answer = str(q.get("answer", "") or "").strip()
            if len(answer) > len(d["answer"]):
                d["answer"] = answer
            if q.get("source") and not d["source"]:
                d["source"] = q["source"]
            d["related"].update(x for x in (q.get("related") or []) if x)
            d["followups"].update(x for x in (q.get("followups") or []) if x)

    items = []
    for root, d in agg.items():
        display = sorted(d["names"].items(), key=lambda kv: (kv[1], len(kv[0])), reverse=True)[0][0]
        category = (d["category"].most_common(1)[0][0]
                    if d["category"] else
                    ("项目与场景题（备查）" if d["type"] == "specific" else "未分类"))
        items.append({
            "name": display,
            "category": category,
            "type": d["type"],
            "status": d["status"],
            "answer": d["answer"],
            "source": d["source"],
            "related": sorted(d["related"]),
            "followups": sorted(d["followups"]),
            "occurrences": d["occurrences"],
            "companies": sorted(d["companies"]),
            "platforms": sorted(d["platforms"]),
        })
    return items


def grade(item, threshold):
    """返回 (等级, 排序权重)。specific 不参与高频统计。"""
    if item["type"] == "specific":
        return "备查", -1
    n, c = item["occurrences"], len(item["companies"])
    if n >= threshold or c >= threshold:
        return "高频", 2
    if n == 2:
        return "次要", 1
    return "普通", 0


def read_old_log(path):
    """从已有文档读取更新日志表格的数据行，用于增量保留。"""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except Exception:  # noqa: BLE001
        return []
    if "## 五、更新日志" not in text:
        return []
    tail = text.split("## 五、更新日志", 1)[1]
    rows = []
    for line in tail.splitlines():
        s = line.strip()
        if s.startswith("|") and "---" not in s and "日期" not in s:
            rows.append(s)
    return rows[:50]


def build_document(items, threshold, direction, owner, sample_count, old_log_rows):
    """生成 Markdown 知识网络文档。"""
    today = datetime.now().strftime("%Y-%m-%d")
    lines = []
    lines.append(f"# 八股知识网络 · {direction}")
    lines.append("")
    lines.append(f"> 维护人：{owner or '—'}　|　最近更新：{today}　|　累计面经样本：{sample_count} 篇")
    lines.append("> 由 interview-prep-organizer 自动生成。每次调研或面后复盘请增量更新，保留更新日志。")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 一、分类索引
    by_cat = defaultdict(list)
    for it in items:
        by_cat[it["category"]].append(it)
    lines.append("## 一、分类索引")
    lines.append("")
    lines.append("| 板块 | 考点数 | 高频数 | 跳转 |")
    lines.append("|------|-------|-------|------|")
    ordered = [c for c in CATEGORY_ORDER if c in by_cat]
    ordered += sorted(c for c in by_cat if c not in CATEGORY_ORDER)
    for cat in ordered:
        freq = sum(1 for it in by_cat[cat] if grade(it, threshold)[0] == "高频")
        lines.append(f"| {cat} | {len(by_cat[cat])} | {freq} | [→](#{anchor(cat)}) |")
    lines.append("")

    # 二、高频重点清单
    high = sorted(
        [it for it in items if grade(it, threshold)[0] == "高频"],
        key=lambda it: (it["occurrences"], len(it["companies"])), reverse=True,
    )
    lines.append("## 二、🔥 高频重点清单")
    lines.append("")
    lines.append(f"> 背诵优先级。出现 ≥ {threshold} 次或覆盖 ≥ {threshold} 家公司的通用考点。")
    lines.append("")
    if high:
        lines.append("| 排名 | 考点 | 分类 | 出现次数 | 覆盖公司 | 掌握状态 |")
        lines.append("|------|------|------|---------|---------|---------|")
        for i, it in enumerate(high, 1):
            lines.append(
                f"| {i} | [{it['name']}](#{anchor(it['name'])}) | {it['category']} | "
                f"{it['occurrences']} | {'、'.join(it['companies']) or '—'} | {it['status'] or '—'} |"
            )
    else:
        lines.append("_暂无达到高频阈值的考点。_")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 三、分类板块
    lines.append("## 三、分类板块")
    lines.append("")
    lines.append("> 每个板块内部顺序：🔥 高频 → ⭐ 次要 → 普通。")
    lines.append("")
    rank_order = {"高频": 0, "次要": 1, "普通": 2, "备查": 3}
    for cat in ordered:
        lines.append(f"### {cat}")
        lines.append("")
        cat_items = sorted(
            by_cat[cat],
            key=lambda it: (rank_order[grade(it, threshold)[0]], -it["occurrences"]),
        )
        for it in cat_items:
            g, _ = grade(it, threshold)
            prefix = {"高频": "🔥 ", "次要": "⭐ ", "普通": "", "备查": ""}[g]
            # 显式锚点，保证高频清单里的链接能跳到带 emoji 前缀的标题
            lines.append(f'<a id="{anchor(it["name"])}"></a>')
            lines.append(f"#### {prefix}{it['name']}")
            lines.append(f"- **出现 / 公司**：{it['occurrences']} 次 / {'、'.join(it['companies']) or '—'}")
            lines.append(f"- **掌握状态**：{it['status'] or '—'}")
            if it["answer"]:
                lines.append("- **答案要点**：")
                for ln in it["answer"].splitlines():
                    lines.append(f"  {ln.strip()}")
            if it["followups"]:
                lines.append(f"- **常见追问**：{'；'.join(it['followups'])}")
            if it["related"]:
                lines.append("- **关联考点**：" + "、".join(f"[[{r}]]" for r in it["related"]))
            if it["source"]:
                lines.append(f"- **来源**：{it['source']}")
            lines.append("")
        lines.append("---")
        lines.append("")

    # 四、待补清单
    pending = [it for it in items if it["status"] in NEEDS_WORK]
    lines.append("## 四、待补清单")
    lines.append("")
    lines.append("> 汇总所有待补 / 待巩固 / 待确认 / 模糊考点，下一轮优先攻克。")
    lines.append("")
    if pending:
        for it in sorted(pending, key=lambda x: -x["occurrences"]):
            lines.append(f"- [ ] {it['name']}（{it['category']}，出现 {it['occurrences']} 次）— {it['status']}")
    else:
        lines.append("_暂无待补考点。_")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 五、更新日志
    lines.append("## 五、更新日志")
    lines.append("")
    lines.append("| 日期 | 动作 | 新增面经 | 新增考点 | 备注 |")
    lines.append("|------|------|---------|---------|------|")
    for row in old_log_rows:
        lines.append(row)
    new_note = f"自动生成：样本 {sample_count} 篇，考点 {len(items)} 个，高频 {len(high)} 个"
    lines.append(f"| {today} | 调研整理 / 复盘回流 | — | — | {new_note} |")
    lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="面经记录聚合与知识网络文档生成器")
    parser.add_argument("--input", "-i", nargs="+", required=True,
                        help="输入 JSON 文件或目录（可多个）")
    parser.add_argument("--output", "-o", default="八股知识网络.md", help="输出 Markdown 路径")
    parser.add_argument("--threshold", "-t", type=int, default=3,
                        help="高频阈值：出现次数或覆盖公司数 ≥ 该值（默认 3）")
    parser.add_argument("--direction", default="Java 后端 / Agent", help="岗位方向，写入标题")
    parser.add_argument("--owner", default="", help="维护人姓名")
    parser.add_argument("--append", action="store_true",
                        help="保留已有文档的更新日志并追加本次记录（其余内容按输入重建）")
    args = parser.parse_args()

    records = load_records(args.input)
    items = aggregate(records)
    old_log = read_old_log(args.output) if args.append else []

    sample_count = len(records)
    doc = build_document(items, args.threshold, args.direction, args.owner, sample_count, old_log)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(doc)

    high = sum(1 for it in items if grade(it, args.threshold)[0] == "高频")
    pending = sum(1 for it in items if it["status"] in NEEDS_WORK)
    print(f"[完成] 已生成：{args.output}")
    print(f"       面经记录 {sample_count} 篇 | 考点 {len(items)} 个 | 高频 {high} 个 | 待补 {pending} 个")


if __name__ == "__main__":
    main()
