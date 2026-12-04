# -*- coding: utf-8 -*-
"""把采集题库的 questions 归一化为标准考点，转成 organize.py 所需的 records 格式。

流程：
1. 按 from_url 分组（每篇面经一条 record），从标题提取公司/岗位
2. 每道原始题 → 标准考点（正则规则匹配；未命中则清洗后保留原文）
3. 判定通用/非通用（项目/简历强绑定 → specific）
4. 分类用 cluster.classify（若可用），否则留空由组织器推断
5. 输出 records JSON，交给 organize.py 聚合计数、生成知识网络

用法：
    python build_records.py <题库json> --out <records.json>
"""
import os
import re
import sys
import json
import argparse
from collections import OrderedDict

BIG_COMPANIES = [
    "字节跳动", "字节", "阿里巴巴", "阿里", "腾讯", "美团", "百度", "京东",
    "蚂蚁集团", "蚂蚁", "华为", "小米", "快手", "网易", "拼多多", "滴滴",
    "携程", "去哪儿", "得物", "大疆", "比亚迪", "小红书", "高驰", "微店",
    "水滴", "B站", "哔哩哔哩", "途虎", "满帮", "同花顺", "360", "科大讯飞",
]

# 标准考点规则：(正则, 标准题干, 分类)
CONCEPT_RULES = [
    # ===== Agent / 大模型 =====
    (r"mcp|model context protocol", "MCP 协议原理与应用", "Agent 与大模型应用"),
    (r"a2a|agent.to.agent", "A2A 协议原理与应用", "Agent 与大模型应用"),
    (r"function.?call|工具调用|tool.?call", "Function Calling 工具调用机制", "Agent 与大模型应用"),
    (r"rag|检索增强|向量检索|rerank|chunk|切片|召回率", "RAG 检索增强生成原理与优化", "Agent 与大模型应用"),
    (r"langgraph|langchain|dify|coze|workflow|智能体框架", "Agent 框架与工作流编排", "Agent 与大模型应用"),
    (r"react|plan.and.execute|reflection|agent范式|范式|推理模式", "Agent 范式（ReAct/Plan-and-Execute/Reflection）", "Agent 与大模型应用"),
    (r"prompt|提示词|上下文工程|context engineering", "Prompt 工程与上下文工程", "Agent 与大模型应用"),
    (r"幻觉|hallucination", "大模型幻觉成因与缓解", "Agent 与大模型应用"),
    (r"微调|fine.?tune|lora|sft|rlhf", "大模型微调与对齐", "Agent 与大模型应用"),
    (r"transformer|注意力|attention|self.attention", "Transformer 与注意力机制", "Agent 与大模型应用"),
    (r"token|上下文窗口|context window|长文本", "Token 与上下文窗口", "Agent 与大模型应用"),
    (r"向量数据库|embedding|向量化|相似度|milvus|faiss|pinecone", "向量数据库与 Embedding", "Agent 与大模型应用"),
    (r"多智能体|multi.agent|agent协作|多agent|协作", "多智能体协作架构", "Agent 与大模型应用"),
    (r"记忆|memory|长期记忆|短期记忆", "Agent 记忆管理", "Agent 与大模型应用"),
    (r"agent.*可靠|工具.*准确|错误参数|兜底|harness|评测|评估", "Agent 工程化与可靠性", "Agent 与大模型应用"),
    (r"模型.*路由|多模型|动态路由|选型|成本|延迟", "多模型路由与选型", "Agent 与大模型应用"),
    (r"sse|流式|streaming|stream输出", "流式输出与 SSE", "Agent 与大模型应用"),
    (r"大模型.*原理|llm.*原理|大模型基础|ai应用|大模型应用", "大模型应用开发基础", "Agent 与大模型应用"),
    (r"agent|智能体", "Agent 设计与实现", "Agent 与大模型应用"),
    (r"大模型|llm|aigc", "大模型原理与应用", "Agent 与大模型应用"),
    # ===== Java 基础 / JVM / 并发 =====
    (r"hashmap|hash表|concurrenthashmap|arraylist|linkedlist|集合|list|set|map", "Java 集合框架原理", "Java 基础与集合"),
    (r"string|stringbuilder|stringbuffer|equals|hashcode", "String 与对象相等性", "Java 基础与集合"),
    (r"泛型|反射|注解|异常|序列化|面向对象|接口|抽象类|继承|多态", "Java 语言特性", "Java 基础与集合"),
    (r"jvm|gc|垃圾回收|类加载|双亲委派|oom|堆|方法区|字节码|zgc|g1", "JVM 内存管理与 GC", "JVM 与性能调优"),
    (r"线程池|threadpool|并发|多线程|synchronized|volatile|lock|aqs|cas|threadlocal|死锁|原子类", "Java 并发与多线程", "Java 并发与多线程"),
    (r"spring|springboot|springcloud|mybatis|ioc|aop|bean|循环依赖|事务传播", "Spring 生态原理", "Spring 生态"),
    # ===== 数据库 / 缓存 / 中间件 =====
    (r"redis|缓存穿透|缓存击穿|缓存雪崩|缓存一致性|过期策略|淘汰策略|热key|大key", "Redis 与缓存设计", "Redis 与缓存"),
    (r"mysql|索引|事务|sql|慢查询|执行计划|分库分表|主从|mvcc|隔离级别|b\+树|explain", "MySQL 与数据库", "MySQL 与数据库"),
    (r"kafka|rabbitmq|rocketmq|消息队列|mq|消息堆积|消息重复|顺序消息", "消息队列与中间件", "消息队列与中间件"),
    (r"分布式|微服务|服务注册|分布式锁|分布式事务|限流|熔断|降级|网关|负载均衡|cap", "分布式与微服务", "分布式与微服务"),
    # ===== Python / 全栈 =====
    (r"gil|装饰器|生成器|迭代器|协程|asyncio|闭包|元类|python.*内存", "Python 语言特性", "Python 基础"),
    (r"django|flask|fastapi|orm|wsgi|asgi|uvicorn|pydantic|sqlalchemy", "Python Web 框架", "Python Web 框架"),
    (r"vue|react|typescript|javascript|node|前端|全栈|跨域|虚拟dom|响应式|状态管理|ssr", "前端与全栈开发", "前端与全栈"),
    # ===== 计算机基础 / 算法 =====
    (r"tcp|udp|http|https|dns|三次握手|四次挥手|状态码|cookie|session|cors", "计算机网络基础", "计算机网络"),
    (r"操作系统|linux|进程|线程.*操作|虚拟内存|epoll|io多路复用|文件系统", "操作系统基础", "操作系统"),
    (r"手撕|手写|算法|leetcode|力扣|时间复杂度|动态规划|二叉树|链表|滑动窗口|排序|双指针|回溯", "算法与手撕代码", "算法与手撕代码"),
    # ===== 场景 / HR =====
    (r"自我介绍|职业规划|优缺点|离职|薪资|offer|为什么选择|反问|团队协作|抗压", "HR 与软技能", "HR 与软技能"),
    (r"如何设计|怎么设计|设计一个|实现一个|场景题|项目难点|项目亮点|架构设计|线上问题|排查", "项目与场景设计", "项目与场景设计"),
]

NOISE_RE = re.compile(
    r"^(面试岗位|面试时间|面试公司|面试地点|面的岗位|岗位[:：是]|时间[:：]|地点[:：]|来源[:：]|作者[:：]|岗位内容|岗位需|岗位是)",
    re.I,
)
SPECIFIC_RE = re.compile(r"简历|你的项目|实习|你做的|你之前|你自己|项目中你|讲讲你|介绍你|你印象|为什么从这个项目")


def clean_text(s):
    s = re.sub(r"\s+", " ", (s or "").strip())
    s = re.sub(r"^[\d]+[\.、)]\s*", "", s)
    s = s.strip("。 ;；")
    return s


def extract_company(title):
    hits = []
    for c in BIG_COMPANIES:
        if c in title:
            # 避免"字节"被"字节跳动"重复计
            if any(c in h for h in hits):
                continue
            hits = [h for h in hits if h not in c]
            hits.append(c)
    return hits[0] if hits else ""


def normalize_question(q):
    """返回 (标准题干, 分类)。"""
    t = clean_text(q)
    if not t or len(t) < 6 or NOISE_RE.match(t):
        return None, None
    low = t.lower()
    for pat, concept, cat in CONCEPT_RULES:
        if re.search(pat, low, re.I):
            return concept, cat
    # 未命中：清洗后作为独立考点（只保留句子型）
    if len(t) > 100:
        t = t[:100]
    return t, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data = json.load(open(args.src, encoding="utf-8"))
    posts = {p["from_url"] if False else p["url"]: p for p in data.get("posts", [])}
    # 用 from_url 建索引（题库 question 的 from_url 对应 post 的 url）
    for p in data.get("posts", []):
        posts[p["url"]] = p

    grouped = OrderedDict()
    for q in data.get("questions", []):
        key = q.get("from_url") or ""
        grouped.setdefault(key, []).append(q)

    records = []
    stats = {"total": 0, "dropped": 0, "concepts": 0, "specific": 0}
    for url, qs in grouped.items():
        post = posts.get(url, {})
        title = post.get("title", "")
        company = extract_company(title)
        platform_map = {"nowcoder": "牛客", "bilibili": "B站专栏", "xhs": "小红书"}
        rec = {
            "platform": platform_map.get(post.get("source", ""), post.get("source", "")),
            "company": company,
            "role": "",
            "round": "",
            "date": post.get("date", ""),
            "url": url,
            "questions": [],
        }
        seen = set()
        for q in qs:
            text, cat = normalize_question(q.get("question", ""))
            stats["total"] += 1
            if not text:
                stats["dropped"] += 1
                continue
            if text in seen:
                continue
            seen.add(text)
            is_specific = bool(SPECIFIC_RE.search(q.get("question", ""))) or cat == "项目与场景设计"
            rec["questions"].append({
                "text": text,
                "aliases": [],
                "category": cat,
                "type": "specific" if is_specific else "common",
                "status": "待补",
                "answer": "",
                "source": "",
                "related": [],
                "followups": [],
            })
            if is_specific:
                stats["specific"] += 1
        if rec["questions"]:
            records.append(rec)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"records": records}, open(args.out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    stats["concepts"] = len({q["text"] for r in records for q in r["questions"]})
    print("记录数:", len(records), "| 原始题:", stats["total"],
          "| 丢弃噪声:", stats["dropped"], "| 独立考点:", stats["concepts"],
          "| 非通用:", stats["specific"])
    print("输出:", args.out)


if __name__ == "__main__":
    main()
