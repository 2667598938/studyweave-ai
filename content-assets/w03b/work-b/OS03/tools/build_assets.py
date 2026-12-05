# -*- coding: utf-8 -*-
"""W03b 辅助知识资产：公式、例题、术语、易错、卡片。

覆盖 K-OS03-006…010（信号量/PV、生产者—消费者、读者—写者、哲学家、管程）。
全部为原创改写/原创例题；不复制教材正文；状态 DRAFT / NOT_REVIEWED。
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-006", "K-OS03-007", "K-OS03-008", "K-OS03-009", "K-OS03-010"]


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


def formula(label, kid, title, tex, variables, conditions, derivation, examples, refs=None):
    return {
        "label": label,
        "knowledge_id": kid,
        "title": title,
        "tex": tex,
        "variables": [{"symbol": s, "meaning": m, "unit": u} for s, m, u in variables],
        "conditions": conditions,
        "derivation_summary": derivation,
        "unit_note": "符号单位见 variables；布尔/比例类为无量纲。",
        "source_refs": refs or ["ORIGINAL_DERIVATION"],
        "origin_type": "ORIGINAL_DERIVATION",
        "check": {"method": "逻辑推导 + 交错枚举/数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples,
        "layer": "E",
    }


FORMULAS = [
    formula("F-OS03-006", "K-OS03-006", "信号量计数不变式",
            r"S=c-\#P_{\mathrm{ok}}+\#V,\qquad S\ge -n_w",
            [("S", "信号量当前值", "个"), ("c", "初始资源数", "个"), ("#P_ok", "成功 P 次数", "次"), ("#V", "V 次数", "次"), ("n_w", "等待者数", "个")],
            "经典计数语义；每次 P 成功对应一次资源占用；每次 V 对应一次释放。",
            "初始 S=c；成功 P 减 1，V 加 1；负值绝对值编码等待者数，故 S≥−n_w。",
            ["E-OS03-006-01", "E-OS03-006-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-006b", "K-OS03-006", "P/V 原子性约束",
            r"(P:\ S\leftarrow S-1;\ \text{check};\ \text{block?}),\qquad (V:\ S\leftarrow S+1;\ \text{wake?})",
            [("S", "信号量值", "个"), ("P", "申请操作", "操作"), ("V", "释放操作", "操作")],
            "复合操作必须原子；无锁保护的读—改—写不成立。",
            "若 P 的减 1 与检查可分割，两个执行流可同时看到 S≥0 并同时进入；若 V 的加 1 与唤醒可分割，可能丢唤醒。",
            ["E-OS03-006-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-006c", "K-OS03-006", "负值与等待者数",
            r"S<0\ \Rightarrow\ n_w=-S",
            [("S", "信号量值", "个"), ("n_w", "等待队列长度", "个")],
            "无虚假唤醒、无信号丢失、经典计数语义。",
            "P 后 S<0 才入队；每个负值对应一个已申请未满足者；故 |S| 等于等待者数。",
            ["E-OS03-006-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-007", "K-OS03-007", "有界缓冲区守恒",
            r"empty+full=N,\qquad 0\le full\le N,\qquad 0\le empty\le N",
            [("empty", "空槽位信号量", "个"), ("full", "数据项信号量", "个"), ("N", "缓冲区容量", "个")],
            "每次生产恰好占一个空位并增加一个数据项；每次消费恰好释放一个空位并减少一个数据项。",
            "初始 (N,0)，和 N；生产 P(empty) 减 1、V(full) 加 1；消费 P(full) 减 1、V(empty) 加 1；总和不变。",
            ["E-OS03-007-01", "E-OS03-007-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-007b", "K-OS03-007", "缓冲区占用率",
            r"\rho=\frac{full}{N}=\frac{N-empty}{N},\qquad N>0",
            [("ρ", "缓冲区占用率", "无量纲"), ("full", "数据项数", "个"), ("N", "容量", "个"), ("empty", "空槽位数", "个")],
            "稳定状态；无在途 put/get；N>0。",
            "由守恒式 empty+full=N 直接代入。",
            ["E-OS03-007-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-007c", "K-OS03-007", "P/V 顺序约束",
            r"P(empty)\prec P(mutex),\qquad P(full)\prec P(mutex)",
            [("P(empty)", "生产者申请空位", "操作"), ("P(full)", "消费者申请数据", "操作"), ("P(mutex)", "申请缓冲区互斥", "操作"), ("≺", "必须在前", "关系")],
            "任何可能阻塞的资源信号量都必须在互斥信号量之前申请。",
            "反序时执行流持有 mutex 睡眠；能释放资源的对端又需要 mutex，形成死锁。",
            ["E-OS03-007-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-008", "K-OS03-008", "读写互斥不变式",
            r"(R>0\Rightarrow W=0)\ \land\ (W=1\Rightarrow R=0)\ \land\ W\in\{0,1\}",
            [("R", "活跃读者数", "个"), ("W", "活跃写者数", "个")],
            "读—写互斥、写—写互斥、读—读允许并发。",
            "第一个读者 P(rw) 后写者阻塞；最后一个读者 V(rw) 后写者可进；写者持 rw 时新读者首 P(rw) 阻塞。",
            ["E-OS03-008-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-008b", "K-OS03-008", "读者计数不变式",
            r"readcount=R\ge 0,\qquad readcount=0\Rightarrow rw\ \text{可用}",
            [("readcount", "登记的活跃读者数", "个"), ("R", "实际活跃读者数", "个"), ("rw", "读写信号量", "个")],
            "读者优先解法；readcount 的增减在 mutex 内；无计数溢出。",
            "每个读者进入 ++、退出 --；mutex 保证原子；最后一个读者 V(rw)，故为 0 时 rw 可用。",
            ["E-OS03-008-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-008c", "K-OS03-008", "读者优先的写者等待无界",
            r"\text{读者优先下}\ W_{\mathrm{wait}}\ \text{无上界}",
            [("W_wait", "写者等待时间/等待写者数", "时间单位/个")],
            "读者持续到达，任意读者离开前都有新读者进入。",
            "readcount 始终 >0，rw 不释放；写者等待趋于无穷。",
            ["E-OS03-008-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-009", "K-OS03-009", "哲学家叉子需求",
            r"n\ \text{位哲学家},\ n\ \text{把叉},\ \text{每人需 }2\ \text{把}",
            [("n", "人数/叉数", "个")],
            "标准圆桌模型；叉子不可复制；每人左右各一把。",
            "总需求 2n 把次，物理叉 n 把，必须分时复用。",
            ["E-OS03-009-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-009b", "K-OS03-009", "限流上限",
            r"P_{\max}=n-1",
            [("P_max", "同时允许尝试拿叉的人数", "个"), ("n", "叉数", "个")],
            "标准 n 人 n 叉模型；每人需 2 把；限流信号量初值 n−1。",
            "最多 n−1 人尝试，最多持有 n−1 把，至少 1 把自由；必有一人能拿两把并推进。",
            ["E-OS03-009-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-009c", "K-OS03-009", "资源有序",
            r"f_i\prec f_j\ \Longleftrightarrow\ i<j",
            [("f_i", "编号 i 的叉", "个"), ("≺", "申请顺序", "关系"), ("i,j", "叉编号", "整数")],
            "所有哲学家按同一全序申请；编号唯一。",
            "等待边只能从小号指向大号，不可能形成回到起点的环，故无循环等待。",
            ["E-OS03-009-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-010", "K-OS03-010", "管程互斥",
            r"N_{\mathrm{active}}\le 1",
            [("N_active", "管程内活跃执行流数", "个")],
            "所有入口过程自动获取管程锁；wait 原子释放锁；被唤醒后重新获取。",
            "入口 lock、出口 unlock；wait 释放锁后其他执行流可进；返回前重新 lock；故至多一个。",
            ["E-OS03-010-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-010b", "K-OS03-010", "条件等待原子性",
            r"wait(c):\ \langle \text{enqueue}(c),\ unlock,\ block\rangle_{\mathrm{atomic}}",
            [("c", "条件变量", "对象"), ("enqueue", "加入等待队列", "操作"), ("unlock", "释放管程锁", "操作"), ("block", "阻塞", "操作")],
            "管程/条件变量实现；入队、释放锁、阻塞三步不可分割。",
            "若先释放后入队，signal 可在空队列时丢失；故必须原子。",
            ["E-OS03-010-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-010c", "K-OS03-010", "信号丢失",
            r"signal(c)\ \land\ |Q_c|=0\ \Rightarrow\ \text{无效果}",
            [("Q_c", "条件 c 的等待队列", "集合"), ("signal", "唤醒操作", "操作")],
            "条件变量无记忆；signal 只对当前等待者有效。",
            "队列为空时没有可唤醒对象；信号不保存，后续 wait 收不到。",
            ["E-OS03-010-04"], refs=["ORIGINAL_DERIVATION"]),
]

EXAMPLES = [
    ("E-OS03-006-01", "K-OS03-006", "互斥", "S=1，两个线程各执行 P(S); count++; V(S);。说明互斥成立。", "第一个 P 后 S=0 进入；第二个 P 后 S=−1 阻塞；第一个 V 后 S=0 唤醒；任意时刻至多一个执行 count++。", "EASY"),
    ("E-OS03-006-02", "K-OS03-006", "同步", "S=0，要求 A 写 x 后 B 才能读 x。写出 A/B 的 P/V。", "A：写 x；V(S)。B：P(S)；读 x。B 先执行则 S=−1 阻塞，A 的 V 唤醒。", "EASY"),
    ("E-OS03-006-03", "K-OS03-006", "计数", "3 台打印机，用信号量管理。写出初值与申请/释放。", "S=3；申请 P(S)，释放 V(S)；第 4 个申请者 S=−1 阻塞。", "EASY"),
    ("E-OS03-006-04", "K-OS03-006", "负值", "S 初值 2，连续 4 个 P 后没有 V。S 与等待者数各是多少？", "2→1→0→−1→−2；S=−2，等待者数 n_w=2。", "MEDIUM"),
    ("E-OS03-007-01", "K-OS03-007", "初值", "N=4，初始各信号量是多少？生产 3 个后 empty/full 各是多少？", "empty=4, full=0, mutex=1；生产 3 个后 empty=1, full=3。", "EASY"),
    ("E-OS03-007-02", "K-OS03-007", "代码", "写出单生产者/单消费者的完整代码，要求先 P 资源再 P 互斥。", "生产者 P(empty)→P(mutex)→put→V(mutex)→V(full)；消费者 P(full)→P(mutex)→get→V(mutex)→V(empty)。", "MEDIUM"),
    ("E-OS03-007-03", "K-OS03-007", "死锁", "若生产者把 P(empty) 与 P(mutex) 交换，说明 N=1 且缓冲区满时的死锁过程。", "生产者持 mutex 后 P(empty) 阻塞；消费者 P(full) 后 P(mutex) 阻塞；互相等待，死锁。", "HARD"),
    ("E-OS03-007-04", "K-OS03-007", "计算", "N=2，操作序列 P,P,C,P,C,C；求每步 empty/full 与缓冲区。", "初始(2,0)[]；P→(1,0)[A]；P→(0,1)[A,B]；C→(1,0)[B]；P→(0,1)[B,C]；C→(1,0)[C]；C→(2,0)[]。", "HARD"),
    ("E-OS03-008-01", "K-OS03-008", "代码", "写出读者优先解法，标出第一个/最后一个读者的特殊操作。", "第一个读者 P(rw)，最后一个读者 V(rw)；readcount 用 mutex 保护；写者只 P(rw)。", "MEDIUM"),
    ("E-OS03-008-02", "K-OS03-008", "并发", "R1 在读，W1 等待，R2 到达。R2 能否进入？为什么？", "能。R1 已使 rw=0，W1 阻塞；R2 只增 readcount，不是第一个，不执行 P(rw)。", "EASY"),
    ("E-OS03-008-03", "K-OS03-008", "饥饿", "读者不断到达，写者会怎样？说明哪个互斥原则被破坏。", "写者无限等待；破坏有限等待/公平性；互斥仍成立。", "MEDIUM"),
    ("E-OS03-008-04", "K-OS03-008", "闸门", "在读者优先解法中加入 gate，说明写者如何阻止新读者。", "写者 P(gate) 关闭闸门；新读者在 P(gate) 阻塞；现有读者读完，最后一个 V(rw) 后写者进入；写者 V(gate) 放行。", "HARD"),
    ("E-OS03-009-01", "K-OS03-009", "死锁", "5 人 5 叉，朴素解法为什么死锁？画出等待环。", "五人各拿左叉，右叉在右邻手中；环 P0→f1→P1→f2→…→P4→f0→P0。", "MEDIUM"),
    ("E-OS03-009-02", "K-OS03-009", "有序", "写出资源有序解法，说明 P_i 的申请顺序。", "先 P(fork[min(i,(i+1)%5)])，再 P(fork[max(...)])；吃完逆序 V。", "MEDIUM"),
    ("E-OS03-009-03", "K-OS03-009", "仲裁", "仲裁者初值是多少？为什么不是 5？", "room=4；若为 5 等于不限制，五人可同时各持一把，仍死锁。", "EASY"),
    ("E-OS03-009-04", "K-OS03-009", "AND", "AND 信号量与“先拿左再拿右”有何本质差别？", "AND 一次原子申请两把，失败全不拿；先左后右是两次独立申请，中间可能持有一把阻塞。", "HARD"),
    ("E-OS03-010-01", "K-OS03-010", "组成", "管程的三要素是什么？互斥由谁保证？", "共享数据、操作过程、初始化；互斥由管程锁/编译器插入的 lock/unlock 自动保证。", "EASY"),
    ("E-OS03-010-02", "K-OS03-010", "wait", "wait 为什么要原子释放管程锁？", "若不原子，释放锁后、入队前可能被 signal；队列空导致信号丢失，等待者永久睡眠。", "MEDIUM"),
    ("E-OS03-010-03", "K-OS03-010", "Mesa", "Mesa 语义下，有界缓冲区为什么用 while (count==N)？", "signal 不立即移交；被唤醒者重新拿锁前条件可能已变；必须重新检查，否则 put 越界。", "HARD"),
    ("E-OS03-010-04", "K-OS03-010", "信号丢失", "signal 时队列为空会怎样？下一次 wait 能收到吗？", "无效果，信号丢失；下一次 wait 收不到，因为条件变量无记忆。", "EASY"),
]


def build_examples():
    items = []
    for eid, kid, kind, prompt, answer, diff in EXAMPLES:
        items.append({
            "example_id": eid,
            "knowledge_id": kid,
            "title": f"{kid} {kind}例题",
            "prompt": prompt,
            "answer": answer,
            "solution_steps": [s.strip() for s in answer.replace("；", "。").split("。") if s.strip()],
            "difficulty": diff,
            "source_type": "ORIGINAL",
            "source_note": "本包原创教学例题，不是真题；未取自任何教材/试卷原文。",
            "formula_refs": [],
            "layer": "E",
            "status": "DRAFT",
        })
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W03b-408-OS03", "items": items})


TERMS = [
    ("T-OS03-041", "信号量", "Semaphore", "K-OS03-006", "整数计数加等待队列的同步原语，只能通过 P/V 原子访问。"),
    ("T-OS03-042", "P 操作", "P / wait / down", "K-OS03-006", "申请一个资源：S 减 1，若 S<0 则阻塞。"),
    ("T-OS03-043", "V 操作", "V / signal / up", "K-OS03-006", "释放一个资源：S 加 1，若 S≤0 则唤醒一个等待者。"),
    ("T-OS03-044", "二值信号量", "Binary semaphore", "K-OS03-006", "初值 1、用于互斥或单事件的信号量；无所有权。"),
    ("T-OS03-045", "计数信号量", "Counting semaphore", "K-OS03-006", "初值为资源数的信号量，负值绝对值表示等待者数。"),
    ("T-OS03-046", "等待队列", "Wait queue", "K-OS03-006", "因 P 失败而阻塞的执行流队列。"),
    ("T-OS03-047", "原子性", "Atomicity", "K-OS03-006", "操作不可被交错分割的性质；P/V 必须原子。"),
    ("T-OS03-048", "信号量负值", "Negative semaphore value", "K-OS03-006", "表示已申请未满足的等待者数，不是错误。"),
    ("T-OS03-049", "有界缓冲区", "Bounded buffer", "K-OS03-007", "容量固定为 N 的环形队列，生产/消费共享。"),
    ("T-OS03-050", "生产者", "Producer", "K-OS03-007", "向缓冲区放入数据、P(empty)、V(full) 的执行流。"),
    ("T-OS03-051", "消费者", "Consumer", "K-OS03-007", "从缓冲区取走数据、P(full)、V(empty) 的执行流。"),
    ("T-OS03-052", "空槽位信号量", "Empty slots semaphore", "K-OS03-007", "初值 N，表示可放入的数据项数。"),
    ("T-OS03-053", "数据项信号量", "Full slots semaphore", "K-OS03-007", "初值 0，表示可消费的数据项数。"),
    ("T-OS03-054", "缓冲区守恒", "Buffer conservation", "K-OS03-007", "empty+full=N 的不变式。"),
    ("T-OS03-055", "P/V 顺序", "P/V ordering", "K-OS03-007", "先资源信号量、后互斥信号量的约束。"),
    ("T-OS03-056", "零容量缓冲区", "Zero-capacity buffer", "K-OS03-007", "N=0 的纯同步接力模型，不是普通有界缓冲区。"),
    ("T-OS03-057", "读者—写者问题", "Readers-writers problem", "K-OS03-008", "多读者可并发、写者独占的共享数据模型。"),
    ("T-OS03-058", "读者优先", "Reader preference", "K-OS03-008", "已有读者时新读者可继续进入，写者可能饥饿。"),
    ("T-OS03-059", "写者优先", "Writer preference", "K-OS03-008", "写者到达后新读者排队，读者可能饥饿。"),
    ("T-OS03-060", "读写锁", "Read-write lock", "K-OS03-008", "区分共享读与排他写的锁。"),
    ("T-OS03-061", "readcount", "Reader count", "K-OS03-008", "活跃读者计数，必须用 mutex 保护。"),
    ("T-OS03-062", "rw 信号量", "Read-write semaphore", "K-OS03-008", "读—写、写—写互斥的二值信号量。"),
    ("T-OS03-063", "闸门信号量", "Gate / turnstile", "K-OS03-008", "写者优先版本中阻止新读者进入的转向信号量。"),
    ("T-OS03-064", "有限等待", "Bounded waiting", "K-OS03-008", "请求者在有限时间内获得资源的公平性要求。"),
    ("T-OS03-065", "哲学家进餐问题", "Dining philosophers", "K-OS03-009", "n 人 n 叉、每人需两把的循环资源模型。"),
    ("T-OS03-066", "循环等待", "Circular wait", "K-OS03-009", "等待关系成环的死锁条件。"),
    ("T-OS03-067", "资源有序分配", "Resource ordering", "K-OS03-009", "按全序申请资源以破坏循环等待。"),
    ("T-OS03-068", "仲裁者", "Arbitrator", "K-OS03-009", "限制同时尝试人数的服务员信号量。"),
    ("T-OS03-069", "AND 信号量", "AND semaphore", "K-OS03-009", "原子地申请多个资源，失败则全不持有。"),
    ("T-OS03-070", "限流", "Admission limit", "K-OS03-009", "用计数信号量限制同时进餐人数≤n−1。"),
    ("T-OS03-071", "饥饿", "Starvation", "K-OS03-009", "某执行流长期得不到资源；与死锁不同。"),
    ("T-OS03-072", "奇偶分工", "Odd-even ordering", "K-OS03-009", "奇偶哲学家反向拿叉的方案，需按 n 验证。"),
    ("T-OS03-073", "管程", "Monitor", "K-OS03-010", "封装共享数据与操作、自动互斥的同步机制。"),
    ("T-OS03-074", "条件变量", "Condition variable", "K-OS03-010", "管程内的等待队列，提供 wait/signal，无记忆。"),
    ("T-OS03-075", "wait", "Condition wait", "K-OS03-010", "原子释放管程锁并进入条件队列睡眠。"),
    ("T-OS03-076", "signal", "Condition signal", "K-OS03-010", "唤醒条件队列中的一个等待者；空队列时无效果。"),
    ("T-OS03-077", "Hoare 语义", "Hoare semantics", "K-OS03-010", "signal 立即移交管程，发出者阻塞。"),
    ("T-OS03-078", "Mesa 语义", "Mesa semantics", "K-OS03-010", "signal 只移就绪，被唤醒者重新竞争锁，需 while。"),
    ("T-OS03-079", "信号丢失", "Lost wakeup", "K-OS03-010", "signal 早于 wait 或空队列时无效果，导致永久睡眠。"),
    ("T-OS03-080", "历史范围", "Historical scope", "K-OS03-010", "2013 大纲列出、2027 转载件未列的知识点状态。"),
]


def build_terms():
    rows = []
    for tid, zh, en, kid, definition in TERMS:
        rows.append([tid, zh, en, kid, definition, "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"])
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)


MIS = [
    ("M-OS03-006-01", "K-OS03-006", "P 是释放、V 是申请", "符号记忆颠倒", "P=wait/down=申请；V=signal/up=释放"),
    ("M-OS03-006-02", "K-OS03-006", "信号量值不能为负", "把计数变量当无符号数", "允许负值，绝对值=等待者数"),
    ("M-OS03-006-03", "K-OS03-006", "二值信号量就是互斥锁", "忽略所有权", "锁有持有者；信号量无所有权"),
    ("M-OS03-006-04", "K-OS03-006", "V 一定唤醒等待者", "忽略 S>0", "仅 S≤0 时有等待者需唤醒"),
    ("M-OS03-006-05", "K-OS03-006", "P/V 顺序可交换", "忽略持锁睡眠", "先资源后互斥；反序可能死锁"),
    ("M-OS03-006-06", "K-OS03-006", "信号量可替代条件变量", "忽略释放锁+睡眠原子性", "条件变量 wait 原子释放锁；信号量无此语义"),
    ("M-OS03-006-07", "K-OS03-006", "信号量等待一定 FIFO", "把队列当公平保证", "唤醒顺序取决于实现"),
    ("M-OS03-007-01", "K-OS03-007", "empty 初值 0、full 初值 N", "空/满颠倒", "empty=N，full=0"),
    ("M-OS03-007-02", "K-OS03-007", "先 P(mutex) 再 P(empty)", "持有互斥锁睡眠", "先资源信号量，后互斥信号量"),
    ("M-OS03-007-03", "K-OS03-007", "V(empty) 由生产者执行", "角色颠倒", "生产者 V(full)；消费者 V(empty)"),
    ("M-OS03-007-04", "K-OS03-007", "多生产者需额外 prod_mutex", "误以为 mutex 不够", "mutex 已保护缓冲区，无需额外生产者互斥"),
    ("M-OS03-007-05", "K-OS03-007", "empty+full=0", "守恒式写错", "empty+full=N"),
    ("M-OS03-007-06", "K-OS03-007", "full 可以大于 N", "忽略容量约束", "0≤full≤N"),
    ("M-OS03-007-07", "K-OS03-007", "N=1 不是生产者—消费者", "忽略退化模型", "N=1 仍是接力式有界缓冲区"),
    ("M-OS03-008-01", "K-OS03-008", "每个读者都 P(rw)", "误把读—写互斥当读—读互斥", "仅第一个读者 P(rw)，最后一个 V(rw)"),
    ("M-OS03-008-02", "K-OS03-008", "readcount 不加锁", "忽略并发计数竞态", "用 mutex 保护 readcount"),
    ("M-OS03-008-03", "K-OS03-008", "写者也要改 readcount", "角色混淆", "写者只操作 rw"),
    ("M-OS03-008-04", "K-OS03-008", "读者优先一定公平", "忽略写者饥饿", "读者优先可能饿死写者"),
    ("M-OS03-008-05", "K-OS03-008", "写者优先一定公平", "忽略读者饥饿", "写者优先可能饿死读者"),
    ("M-OS03-008-06", "K-OS03-008", "读写锁等于互斥锁", "忽略读并发", "读写锁允许多读；互斥锁只一个"),
    ("M-OS03-008-07", "K-OS03-008", "读者—写者等于生产者—消费者", "忽略取走语义", "读者不删除数据；消费者取走"),
    ("M-OS03-009-01", "K-OS03-009", "朴素解法一定死锁", "忽略调度顺序", "可能死锁，不是必然"),
    ("M-OS03-009-02", "K-OS03-009", "资源有序就是先左后右", "忽略编号全序", "先小号后大号；i=4 先 fork0"),
    ("M-OS03-009-03", "K-OS03-009", "room=5 能防死锁", "等于不限制", "room=n−1=4"),
    ("M-OS03-009-04", "K-OS03-009", "AND 信号量等于两次 P", "忽略原子性", "一次原子申请两把，失败全不拿"),
    ("M-OS03-009-05", "K-OS03-009", "奇偶方案对任意 n 无死锁", "未证明", "需按具体 n 验证"),
    ("M-OS03-009-06", "K-OS03-009", "无死锁等于无饥饿", "混淆两个性质", "可能无死锁但某哲学家饿死"),
    ("M-OS03-009-07", "K-OS03-009", "哲学家问题只考编程", "忽略死锁理论", "它是四条件/资源图的典型实例"),
    ("M-OS03-010-01", "K-OS03-010", "管程就是条件变量", "混淆整体与组件", "管程含共享数据+过程+条件变量"),
    ("M-OS03-010-02", "K-OS03-010", "wait 只睡眠不释放锁", "忽略原子释放", "wait 原子释放管程锁并入队"),
    ("M-OS03-010-03", "K-OS03-010", "signal 一定唤醒", "忽略空队列", "空队列时无效果，信号丢失"),
    ("M-OS03-010-04", "K-OS03-010", "条件变量有记忆", "当信号量用", "条件变量无计数、无记忆"),
    ("M-OS03-010-05", "K-OS03-010", "Mesa 下可用 if", "忽略重新竞争", "必须 while 重新检查谓词"),
    ("M-OS03-010-06", "K-OS03-010", "管程是 2027 必考", "范围错配", "2027 转载件未列；历史范围"),
    ("M-OS03-010-07", "K-OS03-010", "管程能跨进程直接用", "忽略共享内存", "通常进程内；跨进程需共享内存+进程共享锁"),
]


def build_mis():
    rows = [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS]
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"], rows)


def build_cards():
    rows = []
    prompts = {
        "K-OS03-006": ["P/V 分别是什么？", "S<0 代表什么？", "二值信号量初值？", "V 何时唤醒？", "P/V 顺序原则？", "信号量有所有权吗？"],
        "K-OS03-007": ["empty/full 初值？", "生产者完整顺序？", "消费者完整顺序？", "为什么先 P(empty)？", "empty+full 等于？", "N=1 是什么模型？"],
        "K-OS03-008": ["读者优先三变量？", "第一个读者做什么？", "最后一个读者做什么？", "readcount 谁保护？", "读者优先风险？", "gate 作用？"],
        "K-OS03-009": ["朴素解法死锁环？", "资源有序怎么做？", "仲裁者初值？", "AND 信号量语义？", "限流上限？", "无死锁等于无饥饿？"],
        "K-OS03-010": ["管程三要素？", "wait 的关键动作？", "signal 空队列？", "Hoare vs Mesa？", "Mesa 用 if 还是 while？", "管程 2027 范围？"],
    }
    answers = {
        "K-OS03-006": ["P=申请/wait/down；V=释放/signal/up。", "负值绝对值=等待者数。", "1，用于互斥/单事件。", "S≤0 时唤醒一个；S>0 不唤醒。", "先资源信号量，后互斥信号量。", "没有；任何执行流都可 V。"],
        "K-OS03-007": ["empty=N，full=0，mutex=1。", "P(empty)→P(mutex)→put→V(mutex)→V(full)。", "P(full)→P(mutex)→get→V(mutex)→V(empty)。", "避免持有 mutex 睡眠导致死锁。", "N（守恒）。", "接力式有界缓冲区。"],
        "K-OS03-008": ["rw=1，mutex=1，readcount=0。", "P(rw)，锁住写者。", "V(rw)，放行写者。", "mutex。", "写者可能饥饿。", "写者优先时阻止新读者。"],
        "K-OS03-009": ["每人持左叉等右叉，形成环。", "先小号后大号，逆序释放。", "n−1=4。", "一次原子申请两把，失败全不拿。", "P_max=n−1。", "不等于；可能饥饿。"],
        "K-OS03-010": ["共享数据、操作过程、初始化。", "原子释放管程锁并入队。", "无效果，信号丢失。", "Hoare 立即移交；Mesa 只移就绪。", "while。", "历史范围，2027 未列。"],
    }
    n = 0
    for kid in KIDS:
        for i, q in enumerate(prompts[kid]):
            n += 1
            rows.append({"card_id": f"FC-OS03-{n:03d}", "knowledge_id": kid, "front": q, "back": answers[kid][i], "tags": ["OS03", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W03b-408-OS03", "formulas": FORMULAS})
    build_examples()
    build_terms()
    build_mis()
    build_cards()
    print("assets written", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 30)


if __name__ == "__main__":
    main()
