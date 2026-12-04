# -*- coding: utf-8 -*-
"""断点续采包装：每采完一个源就落盘，中断后重跑可跳过已完成的源。

用法同 collect.py，额外支持：
  --state <json>   中间状态文件（默认 <outdir>/.collect_state.json）
  --fresh          忽略已有 state，从头采集

设计：复用 collect.py 的 pipeline / write_all / ensure_login / build_matrix，
只在「逐源采集」这一层加增量保存，不改变过滤、分级、题目抽取逻辑。
"""
import os
import sys
import json
import time
import argparse
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deps  # noqa: E402
import sources  # noqa: E402
from keywords import build_matrix  # noqa: E402
from collect import ensure_login  # noqa: E402
from normalize import pipeline  # noqa: E402
from output import write_all  # noqa: E402


def load_state(path):
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_state(path, state):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description="断点续采（每源落盘）")
    ap.add_argument("--topic", default="AgentJava全栈")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--sources", default=",".join(sources.DEFAULT_SOURCES))
    ap.add_argument("--max-kw", type=int, default=32)
    ap.add_argument("--max-page", type=int, default=8)
    ap.add_argument("--days", type=int, default=365)
    ap.add_argument("--xhs-scroll", type=int, default=3)
    ap.add_argument("--wait-login", type=int, default=0)
    ap.add_argument("--no-company", action="store_true")
    ap.add_argument("--state", default="")
    ap.add_argument("--fresh", action="store_true")
    args = ap.parse_args()

    state_path = args.state or os.path.join(args.outdir, ".collect_state.json")
    state = {} if args.fresh else load_state(state_path)
    if state:
        print("[resume] 发现已有中间状态：已完成源 %s，累计 %d 条" %
              (", ".join(state.get("done", [])), len(state.get("raw", []))))

    extra = []
    queries = build_matrix(extra=extra, with_company=not args.no_company,
                           max_kw=args.max_kw)
    names = (sources.all_names() if args.sources.strip() == "all"
             else [s.strip() for s in args.sources.split(",") if s.strip()])

    print("=" * 56)
    print(" 方向：%s" % args.topic)
    print(" 关键词：%d 个" % len(queries))
    print(" 启用源：%s" % ", ".join(names))
    print("=" * 56)

    done = set(state.get("done", []))
    raw = state.get("raw", [])
    per_source = state.get("per_source", {})

    pending = [n for n in names if n not in done]
    if pending:
        ensure_login(pending, args.wait_login)

    for name in pending:
        mod = sources.get(name)
        if mod is None:
            print("\n[?] 未知源 %s，跳过" % name)
            continue
        print("\n>>> %s" % name)
        try:
            kwargs = {"max_page": args.max_page}
            if name in sources.BROWSER_SOURCES:
                kwargs["max_kw"] = max(len(queries), 1)
            if name == "xhs":
                kwargs["scroll"] = args.xhs_scroll
            got = mod.fetch(queries, **kwargs) or []
        except Exception as e:
            print("  [warn] %s 抛异常已隔离: %s" % (name, e))
            traceback.print_exc(limit=2)
            got = []
        per_source[name] = len(got)
        raw.extend(got)
        done.add(name)
        state.update({"done": sorted(done), "raw": raw, "per_source": per_source,
                      "queries": queries, "topic": args.topic,
                      "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")})
        save_state(state_path, state)
        print("  => %s 采集 %d 条 | 已落盘（累计 %d 条）" % (name, len(got), len(raw)))

    if not raw:
        print("\n[!] 所有源均无数据。未生成任何文件。")
        return 1

    print("\n" + "=" * 56)
    print(" 归一处理")
    print("=" * 56)
    items, bank, funnel = pipeline(raw, days=args.days)
    funnel["raw_by_source"] = per_source
    for k, v in funnel.items():
        if k not in ("by_source", "raw_by_source"):
            print("  %-18s %s" % (k, v))
    print("  分源入选：%s" % funnel.get("by_source"))

    paths = write_all(args.outdir, args.topic, items, bank, funnel, queries)
    print("\n产出：")
    for k, p in paths.items():
        print("  %-5s %s" % (k, p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
