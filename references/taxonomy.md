# 八股分类体系（Taxonomy）

用于 Phase 3 分类归档。按此体系建立板块，每个问题归入且仅归入一个主分类；跨类考点用"关联考点"字段互相链接，不要复制多份。

## A. 通用部分（可跨公司复用，重点深挖）

### A1. Java 基础与集合
- 面向对象：封装/继承/多态、抽象类 vs 接口、重载 vs 重写
- 关键字：final、static、transient、synchronized、volatile
- 集合：ArrayList vs LinkedList、HashMap 底层与扩容、ConcurrentHashMap、HashSet、TreeMap、List/Set/Map 区别
- 异常、泛型、反射、注解、SPI、IO/NIO/AIO
- String/StringBuilder/StringBuffer、常量池
- Stream API、Lambda、函数式接口

### A2. JVM
- 内存区域与内存溢出、对象创建与分配、对象头与锁升级
- GC：可达性分析、引用类型、CMS/G1/ZGC、GC  roots、分代收集
- 类加载机制、双亲委派、破坏双亲委派
- 编译与执行：JIT、逃逸分析
- JVM 调优参数、OOM 排查、内存泄漏定位

### A3. 并发与多线程
- 线程基础：创建方式、生命周期、start vs run
- 锁：synchronized 原理、ReentrantLock、AQS、公平/非公平、读写锁、StampedLock
- volatile 与 JMM、happens-before、内存屏障
- 线程池：核心参数、拒绝策略、工作队列、源码执行流程
- CAS、Atomic 类、LongAdder、ThreadLocal 与内存泄漏
- CountDownLatch / CyclicBarrier / Semaphore / CompletableFuture
- 死锁条件与排查、并发容器、阻塞队列

### A4. Spring 生态
- IoC / DI、Bean 生命周期、循环依赖与三级缓存
- AOP 原理、代理方式（JDK/CGLIB）
- Spring 事务：传播行为、隔离级别、失效场景
- Spring MVC 执行流程、拦截器 vs 过滤器
- Spring Boot 自动配置原理、Starter、配置加载
- Spring Cloud：注册中心（Nacos/Eureka）、网关、Feign、配置中心

### A5. MySQL
- 存储引擎：InnoDB vs MyISAM
- 索引：B+树、聚簇/非聚簇、联合索引、最左前缀、覆盖索引、索引失效
- 事务：ACID、隔离级别、MVCC、undo/redo log、两阶段提交
- 锁：共享/排他、行锁/表锁、间隙锁、Next-Key Lock、死锁
- SQL 优化：explain、慢查询、分页优化
- 分库分表、主从复制、读写分离

### A6. Redis
- 数据结构与底层实现（SDS、跳表、哈希表、压缩列表/listpack）
- 缓存三件套：穿透/击穿/雪崩及解决方案
- 持久化：RDB、AOF、混合持久化
- 过期删除与内存淘汰策略
- 主从复制、哨兵、Cluster
- 分布式锁（Redlock、Redisson）、管道、事务、Lua
- 缓存一致性、大 key / 热 key 问题

### A7. 消息队列
- 作用：削峰、解耦、异步
- 可靠性：消息丢失/重复/积压、事务消息、确认机制
- 顺序消息、延迟消息、死信队列
- Kafka 架构与分区、RocketMQ、RabbitMQ 对比
- 高可用与副本机制

### A8. 分布式与微服务
- CAP / BASE、分布式事务（2PC/3PC/TCC/Saga/Seata）
- 分布式 ID、分布式锁、限流/熔断/降级（Sentinel/Hystrix）
- 负载均衡、服务发现、RPC 原理（Dubbo/gRPC）
- 一致性哈希、接口幂等、分布式 Session

### A9. 计算机网络
- TCP/IP 模型、三次握手四次挥手、TIME_WAIT
- TCP vs UDP、可靠传输、滑动窗口、拥塞控制
- HTTP/1.1 vs HTTP/2 vs HTTP/3、HTTPS 与 TLS、状态码
- Cookie/Session/Token/JWT、跨域 CORS
- DNS、CDN、ARP、IP、子网划分
- 输入 URL 到页面展示的全过程

### A10. 操作系统
- 进程与线程、协程、上下文切换
- 进程调度算法、进程通信方式
- 内存管理：分页/分段、虚拟内存、页面置换
- 死锁条件与处理、文件系统、IO 多路复用（select/poll/epoll）

### A11. 算法与数据结构（手撕/口述）
- 链表、二叉树、栈队列、哈希表、堆、图
- 排序与查找、双指针、滑动窗口、动态规划、回溯、贪心
- 高频题：LRU、TopK、两数之和、最长子串、快排

### A12. 设计模式与系统设计
- 单例、工厂、代理、观察者、装饰器、策略、模板方法等
- 设计原则（SOLID）
- 系统设计题：短链系统、秒杀、限流器、排行榜、 federated 架构等

### A13. Agent / 大模型应用（Agent 与大模型方向重点）
- LLM 基础：Transformer、Attention、Token、上下文窗口、幻觉、温度/top-p
- Prompt 工程：系统提示、少样本、CoT、结构化输出
- RAG：文档切分、Embedding、向量数据库、检索召回与重排、评估
- Agent：ReAct、Plan-and-Execute、工具调用 / Function Calling、记忆机制、多智能体协作
- 主流框架：LangChain / LangGraph、LlamaIndex、AutoGen、Dify 等
- MCP / A2A 协议、工具编排、Agent 可观测性与评估
- 微调：LoRA / QLoRA、SFT、RLHF 概念
- 大模型应用架构：流式输出、并发与限流、成本控制、安全与对齐

## B. 非通用部分（与简历项目强绑定，前期忽略、另列备查）

- "介绍你简历里的 XX 项目 / 你负责了哪块"
- 项目中的技术选型理由、遇到并解决的难点、数据结果与量化指标
- 针对某段实习 / 某个业务的深挖追问
- 行为面：为什么离职、职业规划、团队协作冲突

处理方式：记录题干与"需本人按简历准备"的标记，不写入通用考点主体，不为其编写通用答案。
