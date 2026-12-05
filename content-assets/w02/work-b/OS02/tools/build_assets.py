# -*- coding: utf-8 -*-
"""W02a 辅助知识资产：公式、例题、术语、易错、卡片、对比、总结、学习路线。

全部为原创改写/原创例题；不复制教材正文；状态 DRAFT / NOT_REVIEWED。
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-05"


def jwrite(rel, obj):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cwrite(rel, header, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- formulas
def formula(label, kid, title, tex, variables, conditions, derivation, examples, origin="ORIGINAL_DERIVATION", refs=None):
    return {
        "label": label,
        "knowledge_id": kid,
        "title": title,
        "tex": tex,
        "variables": [{"symbol": s, "meaning": m, "unit": u} for s, m, u in variables],
        "conditions": conditions,
        "derivation_summary": derivation,
        "unit_note": "符号单位见 variables；比例类为无量纲。",
        "source_refs": refs or ["ORIGINAL_DERIVATION"],
        "origin_type": origin,
        "check": {"method": "代数推导 + 数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples,
        "layer": "E",
    }


FORMULAS = [
    formula("F-OS02-001", "K-OS02-001", "PCB 常驻内存约束下的并发进程上界", r"N_{\max}=\left\lfloor\frac{K}{s+k}\right\rfloor",
            [("K", "可用于 PCB 与内核栈的常驻内存", "B"), ("s", "单进程 PCB 大小", "B"), ("k", "单进程内核栈大小", "B"), ("Nmax", "驻留进程数上界", "个")],
            "PCB 与内核栈常驻；大小固定；无交换；忽略页表等其它每进程开销。",
            "N 个进程占用 N(s+k) 字节，由 N(s+k)≤K 取整得上界；余量小于 s+k，故在模型内是紧的。",
            ["E-OS02-001-01"], refs=["SRC-001#2.2", "SRC-002#Ch.4"]),
    formula("F-OS02-001b", "K-OS02-001", "PID 编号空间上界", r"N_{\text{pid}}=2^{b}-r",
            [("b", "PID 位宽", "bit"), ("r", "保留编号数", "个"), ("Npid", "可分配编号数", "个")],
            "PID 为 b 位无符号编号；保留 r 个编号不可分配；不考虑命名空间。",
            "位宽 b 可表示 2^b 个编号，扣除保留编号得可用数；只约束编号，不约束驻留。",
            ["E-OS02-001-04"], refs=["SRC-001#2.2"]),
    formula("F-OS02-001c", "K-OS02-001", "PCB 与内核栈的内存占比", r"\eta=\frac{K}{M}\times100\%",
            [("M", "系统常驻内存总量", "B"), ("K", "PCB 与内核栈总占用", "B"), ("η", "占比", "%")],
            "K 与 M 单位一致；只统计 PCB 与内核栈，不含页表与文件表。",
            "占比定义为部分除以总量；用于评估进程规模对内存的压力。",
            ["E-OS02-001-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-002", "K-OS02-002", "五态模型合法迁移集合", r"E_5=\{(\text{new},\text{ready}),(\text{ready},\text{running}),(\text{running},\text{ready}),(\text{running},\text{blocked}),(\text{blocked},\text{ready}),(\text{running},\text{terminated})\}",
            [("E5", "合法有向边集合", "集合"), ("S", "五态状态集合", "集合")],
            "单 CPU；五态模型；不考虑挂起；每次迁移只走一条边。",
            "由创建、调度、抢占、阻塞、唤醒、终止六类事件穷举得到；阻塞不可直达运行。",
            ["E-OS02-002-01"], refs=["SRC-001#2.2"]),
    formula("F-OS02-002b", "K-OS02-002", "状态计数守恒", r"\sum_{s\in S} n_s=N,\qquad n_s\ge0",
            [("N", "进程总数", "个"), ("ns", "处于状态 s 的进程数", "个"), ("S", "所用状态集合", "集合")],
            "每个进程恰处于一个状态；状态互斥；不重复计数。",
            "状态是 PCB 的单值字段，进程集合被状态划分，故各状态计数之和等于总数。",
            ["E-OS02-002-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-002c", "K-OS02-002", "挂起数量下界", r"N_{\text{susp}}\ge N-M",
            [("N", "进程总数", "个"), ("M", "可驻留进程数", "个"), ("Nsusp", "至少挂起数", "个")],
            "N>M；挂起只改变驻留性；不考虑换出失败。",
            "主存最多容纳 M 个进程，超出部分必须挂起，故挂起数不少于 N−M。",
            ["E-OS02-002-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-003", "K-OS02-003", "连续 fork 的进程总数与新建数", r"N_n=2^{n},\qquad N_{\text{new}}=2^{n}-1",
            [("n", "连续 fork 次数", "次"), ("Nn", "第 n 次后的进程总数", "个"), ("Nnew", "新建进程数", "个")],
            "每次 fork 后父子都继续执行到下一次；无提前退出；无 fork 失败。",
            "每次 fork 使进程数翻倍，由 N0=1 递推得 2^n；扣除初始进程得新建数。",
            ["E-OS02-003-01"], refs=["SRC-002#Ch.5"]),
    formula("F-OS02-003b", "K-OS02-003", "循环内 printf 的调用次数", r"C_n=\sum_{i=1}^{n}2^{i-1}=2^{n}-1",
            [("n", "循环轮数", "轮"), ("Cn", "printf 总调用次数", "次")],
            "每轮先 printf 再 fork；父子都继续；不计缓冲导致的重复输出。",
            "第 i 轮有 2^{i-1} 个进程各调用一次，等比数列求和得 2^n−1。",
            ["E-OS02-003-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-003c", "K-OS02-003", "僵尸占用下的可用 PID 约束", r"N_{\text{live}}\le N_{\text{pid}}-N",
            [("Npid", "可用 PID 总数", "个"), ("N", "已占用 PID 数（含僵尸）", "个"), ("Nlive", "可再创建进程数", "个")],
            "僵尸保留 PID；无 PID 回收；单命名空间。",
            "已占用编号不能再分配，故可新建数不超过剩余编号数。",
            ["E-OS02-003-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-004", "K-OS02-004", "有界缓冲的占用与信号量关系", r"0\le n\le k,\qquad \text{empty}=k-n,\qquad \text{full}=n",
            [("k", "缓冲区容量", "槽"), ("n", "已占用槽数", "槽"), ("empty", "空槽计数", "个"), ("full", "满槽计数", "个")],
            "每槽一条消息；无消息合并；无优先级；信号量初值 empty=k、full=0。",
            "占用数受容量约束；空槽与满槽互补，二者之和为 k。",
            ["E-OS02-004-01"], refs=["SRC-002#Ch.30"]),
    formula("F-OS02-004b", "K-OS02-004", "管道容量与阻塞边界", r"0\le q\le C",
            [("C", "管道容量", "B"), ("q", "当前字节数", "B"), ("w", "一次写入字节数", "B")],
            "管道字节流；写端/读端状态会影响阻塞；超过 PIPE_BUF 的写不保证原子。",
            "q=C 时写阻塞；q=0 且写端全开时读阻塞；写端全关时读返回 0。",
            ["E-OS02-004-02"], refs=["SRC-005#pipe(7)"]),
    formula("F-OS02-004c", "K-OS02-004", "标准信号 pending 位上限", r"|\text{pending}|\le|\mathcal{S}|",
            [("S", "标准信号编号集合", "集合"), ("pending", "待处理位图", "位")],
            "仅标准信号；同一编号多次产生合并；实时信号不适用。",
            "pending 是每个编号一位的位图，故不同编号数不超过集合大小。",
            ["E-OS02-004-03"], refs=["SRC-005#signal(7)"]),
    formula("F-OS02-005", "K-OS02-005", "多线程进程的虚拟地址需求", r"M_{\text{th}}=n\left(s_{\text{stack}}+g\right)+M_{\text{shared}}",
            [("n", "线程数", "个"), ("s_stack", "单线程栈大小", "B"), ("g", "栈保护页", "B"), ("Mshared", "共享区大小", "B"), ("Mth", "总虚拟地址需求", "B")],
            "每线程独立栈；无栈复用；忽略 TCB/TLS 少量开销；虚拟保留不等于物理占用。",
            "n 份栈加保护页，再加一份共享区；共享区只分配一次。",
            ["E-OS02-005-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-005b", "K-OS02-005", "一对一模型的线程数上界", r"n_{\max}=\left\lfloor\frac{K_t}{u}\right\rfloor",
            [("Kt", "内核可用于线程栈与 TCB 的内存", "B"), ("u", "单线程内核开销", "B"), ("nmax", "线程数上界", "个")],
            "一对一模型；内核开销固定；用户栈受进程地址空间另行约束。",
            "每线程至少占 u 字节内核内存，由 n·u≤Kt 取整得上界。",
            ["E-OS02-005-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-005c", "K-OS02-005", "完美并行下的加速比上界", r"S\le\min(n,p)",
            [("n", "可运行线程数", "个"), ("p", "物理核数", "个"), ("S", "加速比", "倍")],
            "工作可完美并行；无线程创建/同步/调度开销；单核性能相同。",
            "同时运行的线程数不超过线程数与核数，故加速比不超过二者较小值；含串行部分用 Amdahl 定律。",
            ["E-OS02-005-04"], refs=["ORIGINAL_DERIVATION"]),
]

jwrite("formula/formulas.json", {
    "schema": "sw.os02.formulas.v1",
    "chapter_id": "OS02",
    "chapter_title": "进程、线程与调度（W02a 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "check_policy": "SELF_CHECK_ONLY_NOT_INDEPENDENT_REVIEW",
    "scope_note": "仅覆盖 K-OS02-001…005；006…015 的公式在 W02b/W02c 生产，编号延续，不重定义。",
    "formulas": FORMULAS,
})

# ---------------------------------------------------------------- examples
def example(eid, kid, title, typ, layer, diff, stem, answer, steps, formulas=None, mis=None, minutes=6):
    return {
        "example_id": eid, "knowledge_id": kid, "title": title, "type": typ, "layer": layer,
        "difficulty": diff, "stem": stem, "answer": answer, "solution_steps": steps,
        "formula_refs": formulas or [], "misconception_targets": mis or [],
        "source_type": "ORIGINAL", "estimated_minutes": minutes,
    }


EXAMPLES = [
    example("E-OS02-001-01", "K-OS02-001", "PCB 与内核栈容量估算", "calculation", "E", "基础",
            "某内核为 PCB 与内核栈预留 32 MiB；PCB 每进程 1.5 KiB，内核栈 8 KiB，页表另占每进程 2 KiB。求并发进程上界。",
            "约 2849 个进程。",
            ["单进程开销 1.5+8+2=11.5 KiB；K=32768 KiB。",
             "N=floor(32768/11.5)=2849；回乘 2849×11.5=32763.5 KiB，余 4.5 KiB 不足一个进程。",
             "若漏算页表，会得到偏大的 3480，属于典型口径错误。"],
            ["F-OS02-001"], ["M-OS02-001-05"]),
    example("E-OS02-001-02", "K-OS02-001", "PCB 字段归类", "classification", "E", "基础",
            "把字段归入 PCB 五类信息：优先级、页表基址、程序计数器、父进程 PID、退出码、打开文件表指针。",
            "调度；资源与管理；上下文；标识；状态；资源与管理。",
            ["优先级决定下一个选谁→调度信息。", "页表基址与文件表指针是资源→资源与管理信息。",
             "PC 是恢复执行所需→上下文信息。", "PPID 标识父子关系→标识信息。", "退出码在终止态保留→状态信息。"],
            [], ["M-OS02-001-01"]),
    example("E-OS02-001-03", "K-OS02-001", "PCB 开销占比", "calculation", "E", "基础",
            "系统常驻内存 512 MiB，PCB 与内核栈合计 48 MiB。求占比；若进程数翻倍、其它不变，占比变为多少？",
            "9.375%；18.75%。",
            ["η=48/512=0.09375=9.375%。", "翻倍后 96/512=18.75%。", "结论：PCB 开销随进程数线性增长，不能忽略。"],
            ["F-OS02-001c"], []),
    example("E-OS02-001-04", "K-OS02-001", "PID 位宽与驻留约束", "calculation", "E", "进阶",
            "PID 位宽 15 位、保留 1 个编号；系统稳态驻留 10000 个进程。问 PID 是否够用？若创建率提高 4 倍呢？",
            "当前够用（32767 个编号）；提高 4 倍后驻留约 40000，编号不够。",
            ["可用编号 2^15−1=32767。", "当前 10000<32767，余量约 3.2 倍。",
             "创建率×4、寿命不变→驻留约 40000>32767，必须先回收或加宽位宽。"],
            ["F-OS02-001b"], ["M-OS02-001-04"]),
    example("E-OS02-002-01", "K-OS02-002", "迁移序列纠错", "analysis", "E", "基础",
            "判断序列：new→ready→running→blocked→running→ready→running→terminated，指出第一处非法边。",
            "第 4 步 blocked→running 非法；应先 blocked→ready，再 ready→running。",
            ["逐边对照五态合法集合。", "阻塞进程不在就绪队列，不能被调度。",
             "正确序列：new→ready→running→blocked→ready→running→ready→running→terminated。"],
            ["F-OS02-002"], ["M-OS02-002-01"]),
    example("E-OS02-002-02", "K-OS02-002", "事件到迁移的映射", "classification", "E", "基础",
            "标注迁移：时间片用完、请求键盘输入、键盘输入完成、调用 exit、内存紧张被换出、被换出进程被激活。",
            "running→ready；running→blocked；blocked→ready；running→terminated；ready→ready-susp（或 blocked→blocked-susp）；ready-susp→ready。",
            ["先判断事件由谁发起：时钟/中断/进程/内核中级调度。",
             "抢占只到就绪；阻塞必须等事件；唤醒只到就绪；激活只到就绪。"],
            [], ["M-OS02-002-02", "M-OS02-002-04"]),
    example("E-OS02-002-03", "K-OS02-002", "状态计数自洽性", "calculation", "E", "基础",
            "单 CPU 系统共 10 个进程：运行 2、就绪 5、阻塞 3。判断是否可能；若不可能，给出一个自洽分布。",
            "不可能：单 CPU 运行至多 1。自洽例：运行 1、就绪 6、阻塞 3。",
            ["单 CPU 不变量 |running|≤1。", "状态计数和必须等于 N=10。",
             "改为运行 1、就绪 6、阻塞 3：和=10，且运行唯一。"],
            ["F-OS02-002b"], ["M-OS02-002-06"]),
    example("E-OS02-002-04", "K-OS02-002", "挂起数量与状态变化", "calculation", "E", "进阶",
            "内存最多容纳 8 个进程，现有 12 个，其中 5 个阻塞。至少挂起几个？挂起阻塞进程后状态如何变化？",
            "至少 4 个；阻塞进程变为 blocked-susp，事件完成后转 ready-susp，激活后转 ready。",
            ["N−M=12−8=4。", "挂起不改变等待原因，只改变驻留性。",
             "blocked→blocked-susp；事件完成→ready-susp；激活→ready。"],
            ["F-OS02-002c"], ["M-OS02-002-04"]),
    example("E-OS02-003-01", "K-OS02-003", "连续 fork 计数", "calculation", "E", "基础",
            "一个进程连续 fork 5 次，父子都继续。最终进程总数与新建数各是多少？",
            "总数 32，新建 31。",
            ["每次 fork 翻倍：1→2→4→8→16→32。", "新建数=总数−初始 1=31。",
             "若某分支提前 exit，则该分支不再分叉，不能直接用 2^n。"],
            ["F-OS02-003"], ["M-OS02-003-03"]),
    example("E-OS02-003-02", "K-OS02-003", "printf 调用与缓冲输出", "calculation", "E", "进阶",
            "循环 4 轮，每轮先 printf(\"A\") 再 fork，父子都继续。问 printf 调用次数；若从不 fflush，最终输出多少个 A？",
            "调用 15 次；输出 64 个 A。",
            ["第 i 轮有 2^{i-1} 个进程各调用一次，和=2^4−1=15。",
             "不刷新时缓冲随 fork 复制；最终 16 个进程各持有 4 个 A，共 64。",
             "若每轮 fflush，输出等于调用次数 15；若行缓冲且输出换行，也等于 15。"],
            ["F-OS02-003b"], ["M-OS02-003-04"]),
    example("E-OS02-003-03", "K-OS02-003", "fork 返回值与失败分支", "code_analysis", "E", "基础",
            "代码：p=fork(); if(p==0) printf(\"child\"); else printf(\"parent\"); 正常与失败时分别输出什么？",
            "正常：子输出 child，父输出 parent；失败：只输出 parent，且没有子进程。",
            ["父返回子 PID>0→else。", "子返回 0→if。", "失败返回 −1<0→也进入 else，需单独判断 errno。"],
            [], ["M-OS02-003-02"]),
    example("E-OS02-003-04", "K-OS02-003", "僵尸耗尽 PID 的时间", "calculation", "E", "进阶",
            "服务每秒创建 100 个子进程，子进程立即 exit，父进程从不 wait；PID 空间 32768。约多久后无法创建？",
            "约 328 秒（约 5.5 分钟）。",
            ["每个子进程留下一个僵尸，占 1 个 PID。", "32768/100=327.68 秒。",
             "修复：父进程 wait/waitpid，或 SIGCHLD 处理；双 fork 也可。"],
            ["F-OS02-003c"], ["M-OS02-003-04"]),
    example("E-OS02-004-01", "K-OS02-004", "有界缓冲的阻塞判断", "analysis", "E", "基础",
            "容量 k=8，当前 n=8。生产者与消费者分别在 P 哪个信号量时阻塞？取走一条后谁被唤醒？",
            "生产者 P(empty) 阻塞；消费者 P(full) 可成功。取走后 n=7，V(empty) 唤醒一个生产者。",
            ["empty=k−n=0，full=n=8。", "P(empty) 减到负→阻塞；P(full) 成功→取一条。",
             "取走后 V(empty) 增 1，唤醒等待的生产者。"],
            ["F-OS02-004"], ["M-OS02-004-01"]),
    example("E-OS02-004-02", "K-OS02-004", "管道 EOF 条件", "analysis", "E", "进阶",
            "父 pipe 后 fork，父子都保留读端和写端；父写一条后不关闭写端。子进程能读到 EOF 吗？如何修正？",
            "不能。必须关闭所有多余写端：父关读端、子关写端，父写完关闭自己的写端，子才读到 EOF。",
            ["EOF 条件是所有写端关闭。", "父子各持一份写端，任一份未关都不会 EOF。",
             "正确做法：父 close(fd[0])，子 close(fd[1])；父写完 close(fd[1])。"],
            ["F-OS02-004b"], ["M-OS02-004-02"]),
    example("E-OS02-004-03", "K-OS02-004", "标准信号合并", "analysis", "E", "基础",
            "进程一秒内收到 100 次 SIGUSR1，handler 只执行 1 次，是否异常？如何可靠计数？",
            "正常：标准信号不排队，pending 只有一位。可靠计数需实时信号排队或改用其它 IPC。",
            ["标准信号同编号多次只置一个 pending 位。", "递送一次后位清零，后续同编号再置位。",
             "实时信号（SIGRTMIN 起）可排队，配 SA_SIGINFO 可计数。"],
            ["F-OS02-004c"], ["M-OS02-004-03"]),
    example("E-OS02-004-04", "K-OS02-004", "共享内存的同步缺陷", "analysis", "E", "进阶",
            "两进程共享一个结构体，A 写、B 轮询标志位读取，未用锁与内存屏障。可能出什么问题？如何修？",
            "可能先看到标志再看到数据（重排），读到半更新；忙等浪费 CPU。应加互斥锁+条件变量，或原子标志+内存序。",
            ["编译器和 CPU 可重排普通读写。", "标志与数据不是原子整体。",
             "用 pthread_mutex/cond 或 C11 atomic 的 release/acquire。"],
            [], ["M-OS02-004-01"]),
    example("E-OS02-005-01", "K-OS02-005", "线程资源共享判断", "classification", "E", "基础",
            "判断私有/共享：PC、堆、栈、全局变量、打开文件表、errno、信号处理函数。",
            "私有：PC、栈、errno；共享：堆、全局变量、打开文件表、信号处理函数。",
            ["执行上下文（PC/栈/TLS）私有。", "地址空间与进程级资源（堆/全局/fd/handler）共享。",
             "信号掩码可线程私有，但 handler 表是进程级。"],
            [], ["M-OS02-005-02"]),
    example("E-OS02-005-02", "K-OS02-005", "线程栈总量估算", "calculation", "E", "基础",
            "200 个线程，每线程栈 8 MiB，保护页 4 KiB，共享区 100 MiB。求虚拟地址需求。",
            "约 1700.78 MiB（约 1.66 GiB）。",
            ["每线程 8 MiB+4 KiB=8.00390625 MiB。", "200×8.00390625=1600.78125 MiB。",
             "加共享区 100 MiB=1700.78125 MiB；物理页按需分配，不等于实际占用。"],
            ["F-OS02-005"], ["M-OS02-005-06"]),
    example("E-OS02-005-03", "K-OS02-005", "一对一模型的线程上界", "calculation", "E", "进阶",
            "内核为线程栈与 TCB 预留 64 MiB，单线程内核开销 16 KiB。求线程数上界；用户栈是否受此式约束？",
            "4096 个线程；用户栈不受此式约束，受进程虚拟地址空间约束。",
            ["64 MiB=65536 KiB；65536/16=4096。", "该式只算内核侧开销。",
             "每线程用户栈 8 MiB 时，4096 线程需 32 GiB 虚拟地址，通常先触顶。"],
            ["F-OS02-005b"], ["M-OS02-005-03"]),
    example("E-OS02-005-04", "K-OS02-005", "模型选择", "design", "E", "进阶",
            "进程要同时处理 4 个阻塞式网络连接，要求一个连接慢不影响其它连接，并利用 4 核。选哪种线程模型？",
            "一对一（或至少 4 个内核线程的多对多）。",
            ["多对一：一个阻塞系统调用卡住整个进程，且不能多核并行。",
             "一对一：每连接一线程，阻塞互不影响，可并行；代价是内核资源。",
             "连接数极大时改用事件循环+少量线程，避免栈耗尽。"],
            ["F-OS02-005c"], ["M-OS02-005-04"]),
    example("E-OS02-005-05", "K-OS02-005", "多线程 fork 的线程数", "analysis", "E", "基础",
            "8 线程进程调用 fork，子进程有几个线程？子进程到 exec 前有什么调用约束？",
            "1 个线程；只能调用 async-signal-safe 函数。",
            ["POSIX：fork 只复制调用线程。", "其它线程持有的锁在子进程中可能无人解锁。",
             "子进程应立即 exec，或只用 async-signal-safe 函数。"],
            [], ["M-OS02-005-05"]),
    example("E-OS02-005-06", "K-OS02-005", "同进程与跨进程切换", "comparison", "E", "进阶",
            "比较同进程两线程切换与跨进程切换，指出哪些动作前者可省。",
            "前者不换页表基址、不切换地址空间、TLB 影响小；仍需保存/恢复寄存器与栈。",
            ["切换本质是保存旧上下文、恢复新上下文。", "地址空间相同→页表基址不变。",
             "跨进程还需换页表、可能冲刷 TLB、切换内核栈。"],
            [], []),
]

jwrite("examples/examples.json", {
    "schema": "sw.os02.examples.v1",
    "chapter_id": "OS02",
    "chapter_title": "进程、线程与调度（W02a 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "source_policy": "ALL_EXAMPLES_ARE_ORIGINAL_NOT_PAST_EXAM_QUESTIONS",
    "scope_note": "仅 K-OS02-001…005，共 20 题；真题映射另行登记，不混入本题集。",
    "items": EXAMPLES,
})

# ---------------------------------------------------------------- terms
TERMS = [
    ("T-OS02-001", "进程", "process", "", "K-OS02-001", "程序在数据集合上的一次运行活动，是资源分配与调度的独立单位。", "不等于程序；程序静态，进程动态，一程序可对应多进程。", "同一浏览器开两个窗口是两个进程。", "SRC-001#2.1;SRC-002#Ch.4"),
    ("T-OS02-002", "进程映像", "process image", "", "K-OS02-001", "进程在某一时刻的完整存在形式，含用户地址空间与内核侧 PCB、内核栈等。", "映像是内容，PCB 是控制信息；映像可换出，PCB 通常常驻。", "挂起进程的用户页被换出，PCB 仍在。", "SRC-001#2.1;SRC-002#Ch.4"),
    ("T-OS02-003", "进程控制块", "process control block", "PCB", "K-OS02-001", "内核为每进程维护的控制结构，记录标识、状态、上下文、调度与资源信息。", "不等于进程；PCB 是进程存在的标志，但不是全部。", "创建进程先分配 PCB，终止后保留到 wait 回收。", "SRC-001#2.2;SRC-002#Ch.4"),
    ("T-OS02-004", "线程控制块", "thread control block", "TCB", "K-OS02-001;K-OS02-005", "保存线程 PC、寄存器、栈指针与状态的较小结构。", "与 PCB 分工：PCB 管进程资源，TCB 管线程执行上下文。", "同进程线程切换只换 TCB 与栈。", "SRC-001#2.5;SRC-002#Ch.26"),
    ("T-OS02-005", "内核栈", "kernel stack", "", "K-OS02-001", "进程/线程在内核态执行时使用的栈，保存系统调用返回地址与中断现场。", "不是用户栈；通常与 PCB 一同常驻内核。", "系统调用期间局部变量放在内核栈。", "SRC-001#2.2"),
    ("T-OS02-006", "进程标识符", "process identifier", "PID", "K-OS02-001", "内核分配给进程的编号，用于系统调用与信号寻址。", "编号可回收再分配；PID 数不等于可同时运行进程数。", "kill 用 PID 指定目标进程。", "SRC-001#2.2;SRC-005#fork(2)"),
    ("T-OS02-007", "僵尸进程", "zombie process", "", "K-OS02-001;K-OS02-003", "已终止但父进程尚未 wait 回收的进程，保留退出码与 PCB。", "不参与调度；占 PID 与表项，不是“死进程”那么简单。", "父进程不 wait 时 ps 显示 Z 状态。", "SRC-001#2.3;SRC-002#Ch.5"),
    ("T-OS02-008", "孤儿进程", "orphan process", "", "K-OS02-001;K-OS02-003", "父进程先终止而被 init/收养进程接管的进程。", "仍有 PCB；只是父进程关系改变，不是“无主内存”。", "父退出后子由 init 回收。", "SRC-001#2.3;SRC-002#Ch.5"),
    ("T-OS02-009", "进程实体", "process entity", "", "K-OS02-001", "由程序、数据、执行上下文与 PCB 四部分构成的整体。", "不要缩减为“PCB”或“程序”。", "四要素缺一不能完整描述进程。", "SRC-001#2.1"),
    ("T-OS02-010", "上下文", "context", "", "K-OS02-001;K-OS02-006", "继续运行所需的最小状态，含 PC、PSW、寄存器与栈指针。", "不等于“地址空间”；上下文是寄存器级状态。", "切换时保存到 PCB/TCB。", "SRC-001#2.2;SRC-002#Ch.6"),
    ("T-OS02-011", "新建状态", "new", "", "K-OS02-002", "进程正在创建、PCB 已分配但尚未进入就绪集合的状态。", "不等于就绪；创建完成才 admitted。", "fork 分配 PCB 后短暂处于 new。", "SRC-001#2.2"),
    ("T-OS02-012", "就绪状态", "ready", "", "K-OS02-002", "具备除 CPU 外全部运行条件、等待调度的状态。", "不等于运行；只差一次分派。", "时间片到期的进程回到就绪。", "SRC-001#2.2"),
    ("T-OS02-013", "运行状态", "running", "", "K-OS02-002", "占有 CPU 并执行的状态；单 CPU 至多一个。", "多核每核至多一个，全局可多个。", "被调度选中后进入运行。", "SRC-001#2.2"),
    ("T-OS02-014", "阻塞状态", "blocked", "", "K-OS02-002", "因等待事件而让出 CPU 的状态，即使 CPU 空闲也不可调度。", "不等于挂起；阻塞回答“为什么不能跑”。", "等待磁盘读完成时阻塞。", "SRC-001#2.2"),
    ("T-OS02-015", "终止状态", "terminated", "", "K-OS02-002", "进程已结束执行、资源已释放、PCB 可能保留退出码的状态。", "不等于已回收；僵尸是终止后的残留期。", "exit 后进入终止，wait 后 PCB 释放。", "SRC-001#2.2;SRC-002#Ch.5"),
    ("T-OS02-016", "挂起就绪", "ready-suspended", "", "K-OS02-002", "具备运行条件但映像被换出到外存、不在主存就绪队列的状态。", "与就绪的区别是驻留性，不是 CPU 条件。", "内存紧张时被换出的就绪进程。", "SRC-001#2.2"),
    ("T-OS02-017", "挂起阻塞", "blocked-suspended", "", "K-OS02-002", "既等待事件、映像又被换出的状态。", "事件完成后先转挂起就绪，激活后才转就绪。", "被换出且仍在等 I/O 的进程。", "SRC-001#2.2"),
    ("T-OS02-018", "抢占", "preemption", "", "K-OS02-002", "内核强制剥夺当前进程 CPU 的行为，通常由时间片到期或更高优先级到达触发。", "被抢占转就绪，不转阻塞。", "时间片轮转的时钟中断。", "SRC-001#2.2;SRC-002#Ch.7"),
    ("T-OS02-019", "中级调度", "medium-term scheduling", "", "K-OS02-002", "决定哪些进程被挂起或激活、以控制主存进程数的调度层次。", "区别于选择 CPU 的初级调度。", "换出/换入由中级调度决定。", "SRC-001#2.2"),
    ("T-OS02-020", "唤醒", "wakeup", "", "K-OS02-002", "等待事件完成后把阻塞进程转为就绪的动作。", "唤醒不等于运行；还需调度。", "磁盘中断唤醒等待进程。", "SRC-001#2.2;SRC-002#Ch.30"),
    ("T-OS02-021", "派生", "fork", "", "K-OS02-003", "创建调用者逻辑副本的系统调用；父返回子 PID，子返回 0。", "不等于 exec；fork 产生新进程，exec 替换映像。", "shell 用 fork+exec 运行命令。", "SRC-002#Ch.5;SRC-005#fork(2)"),
    ("T-OS02-022", "执行新程序", "exec", "", "K-OS02-003", "用新程序替换当前进程地址空间与上下文的系统调用族，PID 不变。", "不是创建新进程；成功不返回。", "子进程 fork 后 exec /bin/ls。", "SRC-002#Ch.5;SRC-005#execve(2)"),
    ("T-OS02-023", "退出", "exit", "", "K-OS02-003", "终止调用进程、释放资源并保留退出状态的动作。", "不等于回收；父进程 wait 才回收 PCB。", "子进程末尾 exit(0)。", "SRC-002#Ch.5;SRC-005#exit(3)"),
    ("T-OS02-024", "等待", "wait / waitpid", "", "K-OS02-003", "父进程等待并回收子进程退出状态的系统调用。", "只回收子进程；不回收则形成僵尸。", "父进程 waitpid(pid,&st,0)。", "SRC-002#Ch.5;SRC-005#wait(2)"),
    ("T-OS02-025", "写时复制", "copy-on-write", "COW", "K-OS02-003", "fork 后父子共享只读物理页，任一方写入时才复制该页的优化。", "逻辑上仍是独立地址空间；不是共享内存语义。", "fork 后子进程改变量触发复制。", "SRC-002#Ch.5;SRC-005#fork(2)"),
    ("T-OS02-026", "进程创建", "process creation", "", "K-OS02-003", "分配 PCB/PID、建立地址空间、初始化上下文并送入就绪集合的过程。", "失败必须逆序回滚。", "fork 的内核路径。", "SRC-001#2.3"),
    ("T-OS02-027", "进程终止", "process termination", "", "K-OS02-003", "释放资源、置终止态并保留退出状态的过程。", "分资源释放与状态保留两阶段。", "exit 的两阶段。", "SRC-001#2.3"),
    ("T-OS02-028", "回收", "reap", "", "K-OS02-003", "父进程读取子进程退出状态并释放其 PCB/PID 的动作。", "由 wait/waitpid 完成。", "wait 后僵尸消失。", "SRC-002#Ch.5;SRC-005#wait(2)"),
    ("T-OS02-029", "轻量级 fork", "vfork", "", "K-OS02-003", "子进程借用父地址空间运行且父被挂起、通常立即 exec 的变体。", "不是通用 fork；并发语义不同。", "vfork 后子进程只能 exec/_exit。", "SRC-005#vfork(2)"),
    ("T-OS02-030", "可移植进程派生", "posix_spawn", "", "K-OS02-003", "把 fork+exec 合并、减少页表复制的创建接口。", "不是复制调用者语义。", "posix_spawn 直接装入指定程序。", "SRC-005#posix_spawn(3)"),
    ("T-OS02-031", "进程间通信", "inter-process communication", "IPC", "K-OS02-004", "进程之间交换数据或控制信息的机制总称。", "含共享存储、消息传递、管道、信号等。", "生产者消费者用共享内存+信号量。", "SRC-001#2.4"),
    ("T-OS02-032", "共享存储", "shared memory", "", "K-OS02-004", "把同一物理页映射进多个进程地址空间、由进程直接读写的通信方式。", "内核不介入每次读写；同步由进程负责。", "shmget/shmat 或 mmap(MAP_SHARED)。", "SRC-001#2.4;SRC-005#shm_overview(7)"),
    ("T-OS02-033", "消息传递", "message passing", "", "K-OS02-004", "通过 send/receive 原语交换有格式消息、由内核拷贝与排队的通信方式。", "有消息边界；典型两次拷贝。", "消息队列发送一条记录。", "SRC-001#2.4"),
    ("T-OS02-034", "信箱", "mailbox", "", "K-OS02-004", "间接通信中存放消息的中间对象，可有多个发送者/接收者。", "不等于直接通信的进程对。", "多个生产者向同一信箱发送。", "SRC-001#2.4"),
    ("T-OS02-035", "管道", "pipe", "", "K-OS02-004", "内核维护的有界字节缓冲区，通过读端/写端文件描述符访问。", "字节流无消息边界；匿名管道限亲缘。", "ps | grep 使用管道。", "SRC-001#2.4;SRC-005#pipe(7)"),
    ("T-OS02-036", "命名管道", "named pipe / FIFO", "FIFO", "K-OS02-004", "有文件系统名字、可让无亲缘进程打开的管道。", "仍是字节流；不是消息队列。", "mkfifo /tmp/f。", "SRC-001#2.4;SRC-005#fifo(7)"),
    ("T-OS02-037", "信号", "signal", "", "K-OS02-004", "内核向进程递送的异步通知，携带编号与少量附加信息。", "不是数据传输；标准信号会合并。", "Ctrl-C 产生 SIGINT。", "SRC-001#2.4;SRC-005#signal(7)"),
    ("T-OS02-038", "待处理信号", "pending signal", "", "K-OS02-004", "已产生但尚未递送到进程处理的信号。", "被掩码时保持 pending。", "屏蔽 SIGUSR1 后它保持待处理。", "SRC-005#signal(7)"),
    ("T-OS02-039", "信号掩码", "signal mask", "", "K-OS02-004", "进程/线程设置的一组暂不递送的信号集合。", "掩码不等于忽略；解除后可递送。", "sigprocmask 阻塞 SIGINT。", "SRC-005#sigprocmask(2)"),
    ("T-OS02-040", "异步信号安全", "async-signal-safe", "", "K-OS02-004", "可在信号处理函数中安全调用的函数性质。", "printf/malloc 通常不安全。", "handler 只用 write/_exit。", "SRC-005#signal(7)"),
    ("T-OS02-041", "零拷贝", "zero-copy", "", "K-OS02-004", "通过页映射或描述符传递减少数据拷贝的通信优化。", "不改变消息语义；实现相关。", "sendfile 在文件与 socket 间零拷贝。", "SRC-005#sendfile(2)"),
    ("T-OS02-042", "有界缓冲", "bounded buffer", "", "K-OS02-004", "容量固定的缓冲区，生产者满则等、消费者空则等。", "与无界队列不同，必须处理满边界。", "k=8 的环形缓冲。", "SRC-002#Ch.30"),
    ("T-OS02-043", "线程", "thread", "", "K-OS02-005", "进程内的执行流，拥有独立 PC、寄存器、栈与 TLS，共享进程资源。", "调度单位，不是资源分配单位。", "浏览器渲染线程与网络线程。", "SRC-001#2.5;SRC-002#Ch.26"),
    ("T-OS02-044", "用户级线程", "user-level thread", "ULT", "K-OS02-005", "由用户态线程库创建与调度、内核不可见的线程。", "切换快；阻塞系统调用会阻塞整进程。", "早期绿色线程。", "SRC-001#2.5"),
    ("T-OS02-045", "内核级线程", "kernel-level thread", "KLT", "K-OS02-005", "由内核创建与调度、内核可见的线程。", "可多核并行；创建/切换开销较大。", "Linux 的调度实体。", "SRC-001#2.5;SRC-002#Ch.26"),
    ("T-OS02-046", "多对一模型", "many-to-one model", "", "K-OS02-005", "多个用户线程映射到一个内核线程的模型。", "不能多核并行；一个阻塞拖住全部。", "用户态调度器管理多个协程式线程。", "SRC-001#2.5"),
    ("T-OS02-047", "一对一模型", "one-to-one model", "", "K-OS02-005", "每个用户线程对应一个内核线程的模型。", "可并行、阻塞隔离；受内核资源限制。", "pthread 默认实现近此。", "SRC-001#2.5"),
    ("T-OS02-048", "多对多模型", "many-to-many model", "", "K-OS02-005", "n 个用户线程复用到 m 个内核线程的模型。", "兼顾并发与开销；实现复杂。", "两级模型的基础。", "SRC-001#2.5"),
    ("T-OS02-049", "线程局部存储", "thread-local storage", "TLS", "K-OS02-005", "每线程私有的数据区，如 errno、线程 ID。", "不是共享全局变量。", "errno 每线程一份。", "SRC-005#pthreads(7)"),
    ("T-OS02-050", "并发", "concurrency", "", "K-OS02-005", "多个执行流交替推进、在宏观上同时存在的性质。", "单核也可并发；不等于并行。", "时间片轮转产生并发。", "SRC-001#1.2"),
    ("T-OS02-051", "并行", "parallelism", "", "K-OS02-005", "多个执行流在同一时刻真正同时执行的性质。", "需要多核/多处理器。", "4 线程跑在 4 核上。", "SRC-002#Ch.26"),
    ("T-OS02-052", "线程池", "thread pool", "", "K-OS02-005", "应用层预先创建并复用固定数量线程的机制。", "不是内核映射模型；可建在一对一之上。", "Web 服务器工作线程池。", "SRC-005#pthreads(7)"),
    ("T-OS02-053", "协程", "coroutine", "", "K-OS02-005", "用户态协作式调度的执行流，通常不经过内核调度。", "不是 OS 线程；阻塞会卡住其调度器。", "Go goroutine、Python async。", "SRC-002#Ch.26"),
]

cwrite("terminology/terms.csv",
       ["term_id", "term_zh", "term_en", "abbreviation", "knowledge_ids", "definition_zh", "distinction_note", "example", "source_ref", "status"],
       [[t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], "DRAFT"] for t in TERMS])

# ---------------------------------------------------------------- misconceptions (parse B13 tables)
def parse_misconceptions():
    rows = []
    seq = {}
    for path in sorted((ROOT / "lessons").glob("K-OS02-*.md")):
        kid = re.match(r"(K-OS02-\d{3})", path.name).group(1)
        text = path.read_text(encoding="utf-8")
        m = re.search(r"## B13 .*?\n(.*?)\n## B14 ", text, re.S)
        if not m:
            continue
        table = m.group(1)
        for line in table.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 3 or cells[0] in ("错误表述",) or set(cells[0]) <= set("-: "):
                continue
            seq[kid] = seq.get(kid, 0) + 1
            rows.append([
                f"M-{kid}-{seq[kid]:02d}", kid, cells[0], cells[1], cells[2],
                "高" if seq[kid] <= 2 else "中",
                "高" if seq[kid] in (1, 2, 4) else "中",
                "", "DRAFT",
            ])
    return rows


MIS = parse_misconceptions()
cwrite("review/misconceptions.csv",
       ["misconception_id", "knowledge_id", "error_statement", "error_reason", "correct_statement", "severity", "exam_frequency", "related_example", "status"],
       MIS)

# ---------------------------------------------------------------- flashcards
def card(cid, kid, front, back, tags, layer="E", diff="基础"):
    return {"card_id": cid, "knowledge_id": kid, "front": front, "back": back, "tags": tags, "layer": layer, "difficulty": diff}


CARDS = [
    card("FC-OS02-001-01", "K-OS02-001", "PCB 的五类信息是什么？", "标识、状态、上下文、调度、资源与管理。", ["PCB", "高频"]),
    card("FC-OS02-001-02", "K-OS02-001", "PCB 为什么必须常驻内核空间？", "PCB 决定谁能运行、以何权限运行、访问哪些页；用户可写会破坏隔离。", ["保护", "辨析"]),
    card("FC-OS02-001-03", "K-OS02-001", "僵尸进程是否还有 PCB？", "有。终止后 PCB 保留退出码，等待父进程 wait 回收。", ["僵尸", "高频"]),
    card("FC-OS02-001-04", "K-OS02-001", "并发进程上界的容量公式？", "N_max=⌊K/(s+k)⌋；K 为 PCB 与内核栈可用内存，s/k 为单进程开销。", ["计算", "公式"]),
    card("FC-OS02-001-05", "K-OS02-001", "PCB 与 TCB 的分工？", "PCB 管进程资源与状态，TCB 管线程 PC/寄存器/栈。", ["辨析"]),
    card("FC-OS02-001-06", "K-OS02-001", "PCB 与进程映像的区别？", "映像是内容（地址空间+内核结构），PCB 是其中的控制信息；映像可换出，PCB 常驻。", ["辨析"]),
    card("FC-OS02-002-01", "K-OS02-002", "五态模型的六条合法边？", "new→ready、ready→running、running→ready、running→blocked、blocked→ready、running→terminated。", ["状态", "高频"]),
    card("FC-OS02-002-02", "K-OS02-002", "被唤醒后进程直接运行吗？", "不。blocked→ready，需调度器选中才 ready→running。", ["唤醒", "易错"]),
    card("FC-OS02-002-03", "K-OS02-002", "时间片到期属于哪种迁移？", "running→ready（抢占），不是阻塞。", ["抢占", "易错"]),
    card("FC-OS02-002-04", "K-OS02-002", "阻塞与挂起有何区别？", "阻塞=等待事件；挂起=映像不在主存。二者正交，可同时成立。", ["挂起", "辨析"]),
    card("FC-OS02-002-05", "K-OS02-002", "七态比五态多了哪两个状态与哪些边？", "挂起就绪、挂起阻塞；ready↔ready-susp、blocked↔blocked-susp、blocked-susp→ready-susp、激活回 ready/blocked。", ["七态"]),
    card("FC-OS02-002-06", "K-OS02-002", "单 CPU 的运行为何至多一个？", "一个核同一时刻只能执行一个上下文；多核则每核至多一个。", ["不变量"]),
    card("FC-OS02-003-01", "K-OS02-003", "fork 的返回值如何分工？", "父返回子 PID（>0），子返回 0，失败返回 −1。", ["fork", "高频"]),
    card("FC-OS02-003-02", "K-OS02-003", "n 次连续 fork 后有多少进程？", "2^n 个；新建 2^n−1 个。", ["计算", "高频"]),
    card("FC-OS02-003-03", "K-OS02-003", "exec 会改变 PID 吗？", "不会。exec 替换映像，PID 与父子关系保留。", ["exec", "易错"]),
    card("FC-OS02-003-04", "K-OS02-003", "僵尸与孤儿的区别？", "僵尸=子死父未 wait；孤儿=父先死，子被 init 收养。", ["辨析"]),
    card("FC-OS02-003-05", "K-OS02-003", "为什么 printf 调用次数可能不等于输出份数？", "stdio 缓冲随 fork 复制，未刷新时同一内容被多个进程各输出一次。", ["fork", "缓冲"]),
    card("FC-OS02-003-06", "K-OS02-003", "父进程不 wait 会怎样？", "子进程成僵尸，累积占用 PID/PCB，最终无法创建新进程。", ["僵尸"]),
    card("FC-OS02-004-01", "K-OS02-004", "共享存储为什么必须自带同步？", "内核不介入每次读写，并发写会产生数据竞争。", ["共享存储", "易错"]),
    card("FC-OS02-004-02", "K-OS02-004", "管道何时读到 EOF？", "所有写端关闭后；只要还有一个写端未关就不会 EOF。", ["管道", "高频"]),
    card("FC-OS02-004-03", "K-OS02-004", "写端向已关闭读端的管道写会怎样？", "收到 SIGPIPE（默认终止），或 write 返回 EPIPE。", ["管道"]),
    card("FC-OS02-004-04", "K-OS02-004", "标准信号为何会丢失？", "pending 是位图，同一编号多次产生合并为一位；实时信号可排队。", ["信号", "高频"]),
    card("FC-OS02-004-05", "K-OS02-004", "信号处理函数为什么不能 printf？", "printf 非异步信号安全，可能死锁/崩溃；应只用 write/_exit 等。", ["信号", "易错"]),
    card("FC-OS02-004-06", "K-OS02-004", "有界缓冲的两个阻塞边界？", "n=k 时生产者 P(empty) 阻塞；n=0 时消费者 P(full) 阻塞。", ["同步", "计算"]),
    card("FC-OS02-005-01", "K-OS02-005", "线程私有与共享的资源各有哪些？", "私有：PC、寄存器、栈、TLS；共享：地址空间、堆、全局、fd、handler。", ["线程", "高频"]),
    card("FC-OS02-005-02", "K-OS02-005", "三种线程映射模型？", "多对一、一对一、多对多（含两级模型）。", ["模型"]),
    card("FC-OS02-005-03", "K-OS02-005", "多对一为何不能多核并行？", "内核只见一个调度实体，同一时刻只能在一个核上运行。", ["模型", "易错"]),
    card("FC-OS02-005-04", "K-OS02-005", "同进程线程切换省了什么？", "不换页表基址、不换地址空间，TLB 影响小；仍要换寄存器与栈。", ["切换", "辨析"]),
    card("FC-OS02-005-05", "K-OS02-005", "多线程进程 fork 后有几个线程？", "1 个（调用 fork 的线程副本）；到 exec 前只能 async-signal-safe。", ["fork", "线程"]),
    card("FC-OS02-005-06", "K-OS02-005", "并发与并行的区别？", "并发可单核交替；并行需多核同时执行。", ["概念"]),
]

p = ROOT / "review/flashcards.jsonl"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CARDS) + "\n", encoding="utf-8")

print("formulas", len(FORMULAS), "examples", len(EXAMPLES), "terms", len(TERMS), "misconceptions", len(MIS), "cards", len(CARDS))
