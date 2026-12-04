# -*- coding: utf-8 -*-
"""把小红书补采的正文(题目列表)回流进题库，增补 questions。

输入：题库 JSON + 笔记图片目录（含各帖 正文.txt + index.json）
逻辑：
1. 读 index.json 建立 note_id -> 标题/url 映射
2. 解析每篇 正文.txt 中编号列出的题目（1、 1. Q1: 等）
3. 跳过话题标签、噪声行、过短行；去重
4. 增补进题库 questions（source=xhs, from_url 关联原帖）
5. 同时把正文写回对应 post 的 content 字段（补全空内容）

用法：
    python reflow_xhs_text.py <题库json> <笔记图片目录> [--out <新题库json>]
"""
import os
import re
import sys
import json
import argparse
from collections import Counter

NUM_RE = re.compile(r"^\s*(?:Q\s*)?(\d{1,2})\s*[、.．:：)）]\s*(.+)")
HASHTAG_RE = re.compile(r"#[^#]{1,12}#")
NOISE_RE = re.compile(r"^\s*(面试岗位|面试时间|面试地点|总时长|职位|岗位|来源|作者|https?://)", re.I)
# 追问行也算题目（图片里有，正文里偶尔有）
FOLLOW_RE = re.compile(r"^\s*[（(]追问[）)]\s*(.+)")


def clean(s):
    s = HASHTAG_RE.sub("", s)
    s = re.sub(r"\s+", " ", s).strip(" 。;；,，")
    return s


def parse_questions(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = NUM_RE.match(line)
        if m:
            q = clean(m.group(2))
            # 过滤轮次/公司标记行（如 "4 上海某小厂"、"5 小米(日常实习)"）
            if re.match(r"^[\u4e00-\u9fa5A-Za-z0-9()（）·\s]{2,20}$", q) and not any(
                k in q for k in ["？", "?", "介绍", "区别", "原理", "什么", "如何", "为什么", "讲讲", "说说", "实现", "优化", "设计"]
            ) and re.search(r"\d|小厂|实习|面|公司|厂", q):
                continue
            if q and len(q) >= 6 and not NOISE_RE.match(q):
                out.append(q)
            continue
        m = FOLLOW_RE.match(line)
        if m:
            q = clean(m.group(1))
            if q and len(q) >= 8:
                out.append(q)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("imgdir")
    ap.add_argument("--out")
    args = ap.parse_args()

    data = json.load(open(args.src, encoding="utf-8"))
    idx_path = os.path.join(args.imgdir, "index.json")
    index = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else []

    # 建立 note_id -> post 索引
    posts_by_nid = {}
    for p in data["posts"]:
        if p["source"] == "xhs" and ":" in p["uid"]:
            posts_by_nid[p["uid"].split(":", 1)[1]] = p

    # index.json 可能是 dict 或 list（只含首批，不能完全依赖）
    if isinstance(index, dict):
        index = list(index.values())

    # 主路径：直接扫描所有含 正文.txt 的子目录，用目录名末尾的 8 位 note id 匹配
    text_files = []
    for d in os.listdir(args.imgdir):
        sub = os.path.join(args.imgdir, d)
        if not os.path.isdir(sub):
            continue
        cand = os.path.join(sub, "正文.txt")
        if os.path.exists(cand):
            m = re.search(r"_([0-9a-f]{8})$", d)
            text_files.append((m.group(1) if m else d, cand))

    added = 0
    filled_content = 0
    posts_updated = 0
    for nid8, text_path in text_files:
        post = next((p for k, p in posts_by_nid.items() if k.startswith(nid8)), None)
        if not post:
            continue

        text = open(text_path, encoding="utf-8-sig").read()
        # 补全正文
        if not post.get("content") and text.strip():
            post["content"] = text.strip()
            filled_content += 1

        qs = parse_questions(text)
        if not qs:
            continue
        posts_updated += 1
        # 去重（题库中已有的不再加）
        existing = {q["question"] for q in data["questions"] if q.get("from_url") == post["url"]}
        for qtext in qs:
            if qtext in existing:
                continue
            existing.add(qtext)
            data["questions"].append({
                "question": qtext,
                "grade": post.get("grade", "B"),
                "source": "xhs",
                "from_title": post.get("title", ""),
                "from_url": post.get("url", ""),
                "date": post.get("date", ""),
            })
            added += 1

    out = args.out or args.src
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print("回流完成: 更新帖子", posts_updated, "| 补正文", filled_content,
          "| 新增题目", added, "| 题库总题", len(data["questions"]))
    print("输出:", out)


if __name__ == "__main__":
    main()
