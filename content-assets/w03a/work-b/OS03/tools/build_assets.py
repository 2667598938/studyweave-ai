# -*- coding: utf-8 -*-
"""W03a 辅助知识资产：公式、例题、术语、易错、卡片。

覆盖 K-OS03-001…005（临界区、互斥四原则、软件方法、硬件方法、互斥锁）。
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


def formula(label, kid, title, tex, variables, conditions, derivation, examples, origin="ORIGINAL_DERIVATION", refs=None):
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
        "origin_type": origin,
        "check": {"method": "逻辑推导 + 交错枚举/数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples,
        "layer": "E",
    }


FORMULAS = [
    formula("F-OS03-001", "K-OS03-001", "临界区互斥不变式", r"0\le N_{\mathrm{CS}}(t)\le 1,\qquad \forall t",
            [("N_CS(t)", "时刻 t 处于同一临界区的执行流数", "个"), ("t", "任意时刻", "时间单位")],
            "所有访问同一临界资源的执行流遵守同一协议；协议进入/退出不可被交错破坏。",
            "进入区在已有执行流时拒绝后来者，退出区只在离开后放行；故 CS 内至多一个。",
            ["E-OS03-001-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-001b", "K-OS03-001", "访问冲突判定", r"\mathrm{conflict}(i,j)=(R_i\cap W_j\neq\varnothing)\lor(W_i\cap R_j\neq\varnothing)\lor(W_i\cap W_j\neq\varnothing)",
            [("R_i", "访问 i 的读集", "集合"), ("W_i", "访问 i 的写集", "集合"), ("∅", "空集", "集合")],
            "同一内存位置；至少一个写；无同步约束。",
            "纯读—读不改变状态；读—写/写—写可能因交错改变结果，故冲突。",
            ["E-OS03-001-01", "E-OS03-001-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-001c", "K-OS03-001", "临界区占比与加速上界", r"S(N)\le\frac{1}{f}",
            [("N", "核数", "个"), ("f", "临界区时间占总时间比例，0<f≤1", "无量纲"), ("S(N)", "加速比", "无量纲")],
            "临界区完全串行；忽略通信/调度开销；仅作上界估算。",
            "总时间下界 fT+(1−f)T/N；N→∞ 时并行项趋 0，上限 1/f。",
            ["E-OS03-001-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-002", "K-OS03-002", "互斥四原则的逻辑表述", r"\begin{aligned}&\mathrm{Idle}: N_{\mathrm{CS}}=0\land N_{\mathrm{req}}>0\Rightarrow \exists i\ \text{enter}_i;\\&\mathrm{Busy}: N_{\mathrm{CS}}=1\Rightarrow\text{wait};\\&\mathrm{Bounded}: \forall i,\ W_i\le B_i<\infty;\\&\mathrm{Yield}: \text{wait}\Rightarrow\text{block/yield}.\end{aligned}",
            [("N_CS", "临界区内执行流数", "个"), ("N_req", "请求进入者数", "个"), ("W_i", "请求 i 的等待", "时间单位"), ("B_i", "等待上界", "时间单位")],
            "同一临界资源、同一协议；B_i 可随系统状态变化；四原则为评价目标。",
            "四条分别对应进展、安全、公平、等待方式；去掉任一条产生不同后果。",
            ["E-OS03-002-01", "E-OS03-002-02"], refs=["SRC-001#2.4", "SRC-002#Ch.28-28.4"]),
    formula("F-OS03-002b", "K-OS03-002", "FIFO 等待上界", r"W_i\le(n-1)L,\qquad L=c_{\mathrm{entry}}+c_{\mathrm{CS}}+c_{\mathrm{exit}}",
            [("n", "竞争该资源的执行流数", "个"), ("L", "单次占用总时间", "时间单位"), ("W_i", "等待上界", "时间单位")],
            "FIFO 服务；每个执行流每次只请求一次；无额外阻塞/抢占延迟。",
            "请求 i 前面最多 n−1 个请求，每个最多 L，故等待不超过 (n−1)L。",
            ["E-OS03-002-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-002c", "K-OS03-002", "无饥饿条件", r"\forall i:\ \lim_{t\to\infty}W_i(t)<\infty",
            [("W_i(t)", "截至 t 的累计等待", "时间单位"), ("t", "时间", "时间单位")],
            "有限执行流；协议公平；无无限插队。",
            "等待最终有有限上界即无饥饿；若存在无限插队/永久压制则不成立。",
            ["E-OS03-002-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-003", "K-OS03-003", "Peterson 互斥不变式", r"\neg(\mathrm{in}_0\land\mathrm{in}_1),\qquad \mathrm{in}_i\Rightarrow \mathrm{flag}_i\land(\mathrm{turn}\neq i\lor\mathrm{flag}_j=0)",
            [("in_i", "P_i 是否在 CS", "布尔"), ("flag_i", "P_i 意愿标志", "布尔"), ("turn", "轮转变量，取值 0/1", "编号")],
            "双进程；抽象顺序一致；读写原子。",
            "两者同时在 CS 要求 turn 同时不等于 0 和 1，矛盾。",
            ["E-OS03-003-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-003b", "K-OS03-003", "Peterson 有限等待上界", r"W_i\le L_j",
            [("W_i", "P_i 从举手到进入的等待", "时间单位"), ("L_j", "P_j 单次临界区占用时间", "时间单位")],
            "双进程；对方至多再进入一次；无无限阻塞。",
            "P_j 再次请求时会写 turn=i，使 P_i 条件为假；故 P_i 最多等一次 P_j 的 CS。",
            ["E-OS03-003-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-003c", "K-OS03-003", "双标志先检查的失败条件", r"\mathrm{flag}_0=\mathrm{flag}_1=0\land\text{both check}\Rightarrow\text{both may enter}",
            [("flag_i", "设置前的标志值", "布尔"), ("check", "检查动作", "事件")],
            "检查与设置非原子；两进程并发。",
            "两个检查都发生在对方设置之前，均看到 0；随后各自设置并进入。",
            ["E-OS03-003-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-004", "K-OS03-004", "TAS 原子语义", r"(\mathrm{old},\mathrm{lock}_{\mathrm{new}})=(\mathrm{lock}_{\mathrm{old}},1),\qquad\text{read+write atomic}",
            [("lock_old", "执行前锁值", "0/1"), ("old", "返回值", "0/1"), ("lock_new", "执行后锁值", "0/1")],
            "单条原子指令；不保证有限等待。",
            "TAS 读取旧值并写 1，读与写不可分割；返回旧值用于判断是否获取成功。",
            ["E-OS03-004-01"], refs=["SRC-002#Ch.28-28.7"]),
    formula("F-OS03-004b", "K-OS03-004", "自旋锁不变式", r"\mathrm{lock}\in\{0,1\},\qquad \mathrm{owner}=i\Rightarrow\mathrm{lock}=1,\qquad N_{\mathrm{CS}}\le1",
            [("lock", "锁值，0 空闲/1 占用", "0/1"), ("owner", "持有者", "进程/线程"), ("N_CS", "临界区内执行流数", "个")],
            "所有访问用同一锁；释放写 0；TAS/Swap 原子。",
            "acquire 成功才置 1，release 置 0；同一锁保护下 CS 至多一个。",
            ["E-OS03-004-01", "E-OS03-004-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-004c", "K-OS03-004", "关中断临界区的时长约束", r"T_{\mathrm{CS}}\le T_{\mathrm{int,max}}",
            [("T_CS", "关中断临界区时长", "时间单位"), ("T_int_max", "可容忍最大中断延迟", "时间单位")],
            "单核；内核态；短临界区；超过则中断延迟/丢失风险上升。",
            "关中断期间中断被挂起；临界区越长，中断响应延迟越大。",
            ["E-OS03-004-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-005", "K-OS03-005", "互斥锁不变式", r"(\mathrm{lock}=0)\Leftrightarrow(\text{no owner}),\qquad(\mathrm{lock}=1)\Leftrightarrow(\text{one owner}),\qquad N_{\mathrm{CS}}\le1",
            [("lock", "锁值，0 空闲/1 占用", "0/1"), ("owner", "持有者", "进程/线程"), ("N_CS", "临界区内执行流数", "个")],
            "所有访问用同一锁；释放由持有者执行；锁操作原子。",
            "acquire 成功置 1，release 置 0；同一锁保护下 CS 至多一个。",
            ["E-OS03-005-01"], refs=["SRC-002#Ch.28", "SRC-004#Ch.6"]),
    formula("F-OS03-005b", "K-OS03-005", "自旋与阻塞的代价估算", r"C_{\mathrm{spin}}\approx W_{\mathrm{wait}},\qquad C_{\mathrm{block}}\approx2c+W_{\mathrm{wake}}",
            [("C_spin", "自旋消耗 CPU 时间", "时间单位"), ("W_wait", "等待时长", "时间单位"), ("c", "一次切换开销", "时间单位"), ("W_wake", "唤醒延迟", "时间单位"), ("C_block", "阻塞总代价", "时间单位")],
            "粗略估算；不含缓存污染；切换两次（睡眠/唤醒）。",
            "自旋浪费约等于等待时长；阻塞需两次切换加唤醒延迟；短等待自旋可能更便宜。",
            ["E-OS03-005-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-005c", "K-OS03-005", "锁保护的吞吐上界", r"X\le\frac{1}{L}",
            [("X", "每秒进入临界区次数", "次/时间单位"), ("L", "单次临界区占用时间", "时间单位")],
            "临界区完全串行；忽略等待/切换；用于说明竞争上限。",
            "每次至少占用 L，串行执行；单位时间最多 1/L 次。",
            ["E-OS03-005-02"], refs=["ORIGINAL_DERIVATION"]),
]

jwrite("formula/formulas.json", {
    "schema": "sw.os03.formulas.v1",
    "chapter_id": "OS03",
    "chapter_title": "同步、互斥与死锁（W03a 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "check_policy": "SELF_CHECK_ONLY_NOT_INDEPENDENT_REVIEW",
    "scope_note": "仅覆盖 K-OS03-001…005；006…017 见 W03b/W03c/W03d，编号延续，不重定义。",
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
    example("E-OS03-001-01", "K-OS03-001", "丢失更新", "analysis", "E", "基础",
            "两个线程各执行 count++，初值 5。列出一种交错使结果错误。",
            "最终为 6 而非 7；读—改—写被交错。",
            ["T1 读 5；T2 读 5；T1 写 6；T2 写 6。", "两次递增只加了一次。", "把 count++ 放入同一临界区可修复。"],
            ["F-OS03-001", "F-OS03-001b"], ["M-OS03-001-01"]),
    example("E-OS03-001-02", "K-OS03-001", "只读是否需要互斥", "analysis", "E", "基础",
            "两个线程只读全局常量表，是否需要互斥？",
            "不需要；有写者时需要。",
            ["纯读不改变状态，交错结果相同。", "若存在写者，读可能看到部分更新。", "可用读写锁/RCU 处理读多写少。"],
            ["F-OS03-001b"], ["M-OS03-001-02"]),
    example("E-OS03-001-03", "K-OS03-001", "临界区识别", "design", "E", "进阶",
            "if (balance >= amount) balance -= amount; 哪些部分应放入临界区？",
            "检查与扣款整体。",
            ["只锁扣款，检查与扣款之间可被插入。", "可能透支。", "整个 if 体作为同一临界区。"],
            ["F-OS03-001"], ["M-OS03-001-03"]),
    example("E-OS03-001-04", "K-OS03-001", "串行化上界", "calculation", "E", "基础",
            "临界区占总时间 20%，16 核。加速比上限？",
            "5。",
            ["f=0.2。", "上限 1/f=5。", "缩短临界区/减小粒度可提高上限。"],
            ["F-OS03-001c"], ["M-OS03-001-04"]),
    example("E-OS03-002-01", "K-OS03-002", "逐条检查协议", "analysis", "E", "进阶",
            "协议：while(lock); lock=1; CS; lock=0; 满足哪些原则？",
            "原子前提下前两条满足；有限等待/让权等待不满足。",
            ["空闲时 lock=0，循环通过。", "忙时循环等待。", "释放后任意自旋者可能抢到；等待占 CPU。"],
            ["F-OS03-002", "F-OS03-002c"], ["M-OS03-002-01"]),
    example("E-OS03-002-02", "K-OS03-002", "双标志先检查", "analysis", "E", "基础",
            "两个进程都先检查对方标志再设置自己的标志，会怎样？",
            "可能同时进入，违反忙则等待。",
            ["t0 两者都看到对方 0。", "t1 各自设置 1 并进入。", "修复需原子指令或 turn 仲裁。"],
            ["F-OS03-002"], ["M-OS03-002-02"]),
    example("E-OS03-002-03", "K-OS03-002", "FIFO 上界", "calculation", "E", "基础",
            "5 个进程竞争，单次占用 L=3 ms。FIFO 等待上界？",
            "12 ms。",
            ["(n−1)L=(5−1)×3。", "=12 ms。", "多次请求按请求次数重算。"],
            ["F-OS03-002b"], ["M-OS03-002-03"]),
    example("E-OS03-002-04", "K-OS03-002", "自旋 vs 让权", "analysis", "E", "进阶",
            "短临界区 1 μs 自旋等 100 μs；长临界区 10 ms 自旋等 10 ms。如何选？",
            "短临界区可自旋；长临界区应阻塞让权。",
            ["自旋浪费 CPU；短临界区切换开销可能更大。", "长临界区阻塞避免烧 CPU。", "按临界区长度/竞争度选。"],
            [], ["M-OS03-002-04"]),
    example("E-OS03-003-01", "K-OS03-003", "Peterson 互斥", "proof", "E", "进阶",
            "写出 Peterson 代码，并说明两人同时举手时谁进入。",
            "turn 指向者进，另一人等；不可能同时进。",
            ["flag[i]=true; turn=j; while(flag[j]&&turn==j);", "两者都举手时 turn 只能取 0/1。", "turn=1 → P0 等，P1 进。"],
            ["F-OS03-003"], ["M-OS03-003-01"]),
    example("E-OS03-003-02", "K-OS03-003", "双标志先检查", "analysis", "E", "基础",
            "两个进程都执行 while(flag[j]); flag[i]=true; 列出同时进入的交错。",
            "两者都先通过检查，再各自设置标志进入。",
            ["t0 P0 检查 flag[1]=0。", "t1 P1 检查 flag[0]=0。", "t2/t3 各自设置并进入。"],
            ["F-OS03-003c"], ["M-OS03-003-02"]),
    example("E-OS03-003-03", "K-OS03-003", "Peterson 有限等待", "calculation", "E", "进阶",
            "P0 已举手，P1 连续想进两次，P0 最多等多久？",
            "最多等 P1 一次 CS。",
            ["P1 第一次进完退出。", "第二次进前写 turn=0。", "P0 条件变假，P0 进。"],
            ["F-OS03-003b"], ["M-OS03-003-03"]),
    example("E-OS03-003-04", "K-OS03-003", "弱内存失效", "analysis", "E", "进阶",
            "Peterson 在弱内存多核偶尔失效，最可能缺什么？",
            "缺写屏障/顺序保证与原子读。",
            ["flag 与 turn 的写可能重排。", "读侧可能缓存 flag[j]。", "需原子读写+屏障。"],
            [], ["M-OS03-003-04"]),
    example("E-OS03-004-01", "K-OS03-004", "TAS 交错", "analysis", "E", "基础",
            "两个线程同时对 lock=0 执行 TAS，谁成功？",
            "恰一个成功；不可能两个都返回 0。",
            ["TAS 原子，二者有全序。", "先执行者读 0 并设 1。", "后执行者读 1，失败自旋。"],
            ["F-OS03-004", "F-OS03-004b"], ["M-OS03-004-01"]),
    example("E-OS03-004-02", "K-OS03-004", "Swap 自旋锁", "design", "E", "基础",
            "写出用 Swap 获取/释放的代码，并说明释放写什么。",
            "while(Swap(&lock,1)==1); 释放 lock=0。",
            ["Swap 返回旧值。", "旧值 1 表示已被占。", "旧值 0 表示获取成功。"],
            ["F-OS03-004"], ["M-OS03-004-02"]),
    example("E-OS03-004-03", "K-OS03-004", "关中断多核反例", "analysis", "E", "进阶",
            "核 A 关中断后修改全局 X，核 B 同时修改 X，会互斥吗？",
            "不会；关中断只保护本核。",
            ["关中断阻止核 A 的中断处理。", "不阻止核 B 执行。", "多核需原子指令/自旋锁。"],
            ["F-OS03-004c"], ["M-OS03-004-03"]),
    example("E-OS03-004-04", "K-OS03-004", "自旋 vs 阻塞选择", "analysis", "E", "进阶",
            "临界区 2 μs、切换 5 μs、低竞争；临界区 5 ms、高竞争。分别选什么？",
            "前者自旋；后者阻塞。",
            ["短临界区自旋避免切换。", "长临界区阻塞避免烧 CPU。", "按长度/竞争度选。"],
            [], ["M-OS03-004-04"]),
    example("E-OS03-005-01", "K-OS03-005", "TAS 自旋锁公平性", "analysis", "E", "基础",
            "写出 TAS 自旋锁 acquire/release，并说明是否公平。",
            "互斥；不保证有限等待。",
            ["while(TAS(&lock)); / lock=0;", "TAS 原子保证互斥。", "无排队，释放后任意自旋者可能抢到。"],
            ["F-OS03-005"], ["M-OS03-005-01"]),
    example("E-OS03-005-02", "K-OS03-005", "ticket lock", "calculation", "E", "进阶",
            "3 个线程取号 0/1/2，当前服务号 0。谁先进入？等待上界？",
            "号 0 先；上界 2L。",
            ["号 0 当前服务。", "号 1 等 1 个 CS，号 2 等 2 个。", "(n−1)L=2L。"],
            ["F-OS03-005c"], ["M-OS03-005-02"]),
    example("E-OS03-005-03", "K-OS03-005", "自旋 vs 阻塞代价", "calculation", "E", "进阶",
            "临界区 3 μs，切换 4 μs，等待预计 2 μs。选哪个？",
            "自旋。",
            ["自旋浪费约 2 μs。", "阻塞需 2×4=8 μs 加唤醒。", "短等待自旋更划算。"],
            ["F-OS03-005b"], ["M-OS03-005-03"]),
    example("E-OS03-005-04", "K-OS03-005", "锁顺序死锁", "analysis", "E", "进阶",
            "T1 先 A 后 B，T2 先 B 后 A，会怎样？",
            "循环等待，死锁。",
            ["T1 持 A 等 B。", "T2 持 B 等 A。", "统一锁顺序可预防。"],
            [], ["M-OS03-005-04"]),
]

jwrite("examples/examples.json", {
    "schema": "sw.os03.examples.v1",
    "chapter_id": "OS03",
    "chapter_title": "同步、互斥与死锁（W03a 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "source_policy": "ALL_EXAMPLES_ARE_ORIGINAL_NOT_PAST_EXAM_QUESTIONS",
    "scope_note": "仅 K-OS03-001…005，共 20 题；真题映射另行登记，不混入本题集。",
    "items": EXAMPLES,
})

# ---------------------------------------------------------------- terms
TERMS = [
    ("T-OS03-001", "临界资源", "critical resource", "", "K-OS03-001", "一次只允许一个执行流使用的共享资源。", "不等于临界区；资源是被保护对象。", "共享计数器/打印机。", "SRC-001#2.4;SRC-002#Ch.26"),
    ("T-OS03-002", "临界区", "critical section", "CS", "K-OS03-001", "访问临界资源的那段代码，同一时刻至多一个执行流进入。", "是代码段，不是资源本身。", "count++ 所在代码。", "SRC-001#2.4"),
    ("T-OS03-003", "互斥", "mutual exclusion", "", "K-OS03-001", "保证任意时刻至多一个执行流处于同一临界区。", "只管不同时，不管先后。", "锁保护的 CS。", "SRC-001#2.4"),
    ("T-OS03-004", "同步", "synchronization", "", "K-OS03-001", "约束执行流之间的先后次序，常与互斥配合。", "不等于互斥；同步还管顺序。", "生产者先放后消费者取。", "SRC-001#2.4"),
    ("T-OS03-005", "数据竞争", "data race", "", "K-OS03-001", "两个并发访问同一内存位置、至少一个写、且无同步约束。", "可能出错，不是必然出错；有同步则不算。", "两线程 count++。", "SRC-002#Ch.26"),
    ("T-OS03-006", "原子操作", "atomic operation", "", "K-OS03-001", "对外不可分割、中间状态不被观察的操作。", "单条指令原子≠多步临界区原子。", "TAS。", "SRC-002#Ch.28"),
    ("T-OS03-007", "忙等待", "busy waiting", "", "K-OS03-001", "等待进入临界区时循环检查条件、持续占用 CPU。", "与阻塞等待相对。", "while(lock);", "SRC-002#Ch.28"),
    ("T-OS03-008", "有限等待", "bounded waiting", "", "K-OS03-001", "请求者从提出到获准进入的等待存在上界。", "不等于 FCFS；是上界存在。", "FIFO 上界 (n−1)L。", "SRC-001#2.4"),
    ("T-OS03-009", "空闲让进", "idle→enter / progress", "", "K-OS03-002", "临界区空闲且有请求者时，应允许其中一个请求者进入，不能出现资源空闲却无人能进的僵局。", "不是“必须无等待者才能进”；谁先进由协议/队列决定。", "CS 空、多个请求者时选一个进入。", "SRC-001#2.4"),
    ("T-OS03-010", "忙则等待", "busy→wait", "", "K-OS03-002", "已有执行流在临界区时，其他请求者必须等待。", "是互斥的直接表述。", "lock=1 时自旋/阻塞。", "SRC-001#2.4"),
    ("T-OS03-011", "让权等待", "yield on wait", "", "K-OS03-002", "不能进入时释放 CPU（阻塞/让出），条件满足再唤醒。", "纯自旋不满足；是资源利用要求。", "阻塞锁睡眠。", "SRC-001#2.4"),
    ("T-OS03-012", "饥饿", "starvation", "", "K-OS03-002", "某执行流长期得不到资源/锁的现象。", "与死锁不同；可能仍在推进。", "TAS 自旋长期抢不到。", "SRC-002#Ch.28"),
    ("T-OS03-013", "锁护送", "lock convoy", "", "K-OS03-002", "多个执行流排队等同一锁导致频繁切换、吞吐下降。", "与 FCFS 护航效应不同。", "释放后频繁唤醒。", "ORIGINAL_DERIVATION"),
    ("T-OS03-014", "公平性", "fairness", "", "K-OS03-002", "协议是否给每个请求者合理的进入机会。", "与正确性/性能并列为评价维度。", "FIFO 队列。", "SRC-002#Ch.28-28.4"),
    ("T-OS03-015", "性能", "performance", "", "K-OS03-002", "锁/协议的开销、扩展性与吞吐。", "与公平性可能冲突。", "自旋 vs 阻塞。", "SRC-002#Ch.28-28.4"),
    ("T-OS03-016", "正确性", "correctness", "", "K-OS03-002", "协议是否保证互斥等语义性质。", "不等于公平/性能。", "反证同时进入。", "SRC-002#Ch.28-28.4"),
    ("T-OS03-017", "软件互斥", "software mutual exclusion", "", "K-OS03-003", "仅用普通读写/标志/轮转变量实现的互斥。", "依赖原子读写与顺序一致假设。", "Peterson。", "SRC-002#Ch.28-28.6"),
    ("T-OS03-018", "Peterson 算法", "Peterson's algorithm", "", "K-OS03-003", "双进程 flag+turn 软件互斥算法。", "只适用双进程；仍是忙等。", "flag[i]=true;turn=j;while(...);", "ORIGINAL_DERIVATION"),
    ("T-OS03-019", "Dekker 算法", "Dekker's algorithm", "", "K-OS03-003", "双进程 flag+turn、冲突时撤回重试的软件互斥算法。", "与 Peterson 结构不同，目的相同。", "撤回—重试。", "ORIGINAL_DERIVATION"),
    ("T-OS03-020", "双标志先检查", "two-flag check-first", "", "K-OS03-003", "先检查对方标志、后设置自己标志的软件协议。", "检查—设置窗口可导致同时进入。", "while(flag[j]);flag[i]=true;", "ORIGINAL_DERIVATION"),
    ("T-OS03-021", "双标志后检查", "two-flag set-first", "", "K-OS03-003", "先设置自己标志、后检查对方标志的软件协议。", "双方都设置后可能都进不去。", "flag[i]=true;while(flag[j]);", "ORIGINAL_DERIVATION"),
    ("T-OS03-022", "轮转变量", "turn", "", "K-OS03-003", "在双方都请求时决定谁先进入的变量。", "不是排队号；只仲裁双人。", "turn=j。", "ORIGINAL_DERIVATION"),
    ("T-OS03-023", "内存屏障", "memory barrier", "fence", "K-OS03-003", "限制编译器/CPU 读写重排的指令。", "弱内存下软件协议必需。", "release/acquire 屏障。", "ORIGINAL_DERIVATION"),
    ("T-OS03-024", "顺序一致", "sequential consistency", "", "K-OS03-003", "所有读写按程序顺序对其他执行流可见的模型。", "真实弱内存不保证。", "抽象机假设。", "ORIGINAL_DERIVATION"),
    ("T-OS03-025", "关中断", "disable interrupts", "", "K-OS03-004", "内核临界区前关闭本核中断响应、退出恢复。", "只保护本核；用户态无权。", "单核短临界区。", "SRC-002#Ch.28-28.5"),
    ("T-OS03-026", "测试并设置", "Test-and-Set", "TAS", "K-OS03-004", "原子读取锁旧值并写 1、返回旧值的指令。", "返回旧值，不是新值。", "while(TAS(&lock));", "SRC-002#Ch.28-28.7"),
    ("T-OS03-027", "交换", "Swap / XCHG", "", "K-OS03-004", "原子交换寄存器与内存值、返回旧值的指令。", "旧值 0 表示获取成功。", "while(Swap(&lock,1)==1);", "SRC-002#Ch.28-28.7"),
    ("T-OS03-028", "自旋锁", "spinlock", "", "K-OS03-004", "获取失败时循环重试、不睡眠的锁。", "适合短临界区；不保证公平。", "TAS 锁。", "SRC-002#Ch.28;SRC-004#Ch.6"),
    ("T-OS03-029", "原子指令", "atomic instruction", "", "K-OS03-004", "硬件保证单条读—改—写不可分割的指令。", "不等于整个临界区原子。", "TAS/Swap/CAS。", "SRC-002#Ch.28"),
    ("T-OS03-030", "缓存行弹跳", "cache-line bouncing", "", "K-OS03-004", "多核频繁争用同一缓存行导致的一致性流量。", "高竞争自旋的代价。", "TAS 自旋。", "ORIGINAL_DERIVATION"),
    ("T-OS03-031", "可睡眠上下文", "sleepable context", "", "K-OS03-004", "允许阻塞/睡眠的内核执行上下文。", "中断上下文不可睡眠。", "进程上下文。", "ORIGINAL_DERIVATION"),
    ("T-OS03-032", "关抢占", "preemption disable", "", "K-OS03-004", "暂时禁止内核抢占本执行流。", "与关中断不同；不阻止其他核。", "内核临界区。", "ORIGINAL_DERIVATION"),
    ("T-OS03-033", "互斥锁", "mutex lock", "", "K-OS03-005", "二值、强调所有权的同步对象，至多一个持有者。", "不等于计数信号量。", "pthread_mutex。", "SRC-002#Ch.28"),
    ("T-OS03-034", "获取", "acquire", "lock", "K-OS03-005", "尝试把锁从空闲变占用，成功则进入临界区。", "失败可自旋或阻塞。", "mutex_lock。", "SRC-002#Ch.28"),
    ("T-OS03-035", "释放", "release", "unlock", "K-OS03-005", "把锁从占用变空闲并唤醒等待者。", "通常只允许持有者释放。", "mutex_unlock。", "SRC-002#Ch.28"),
    ("T-OS03-036", "锁粒度", "lock granularity", "", "K-OS03-005", "一把锁保护的数据范围。", "粗粒度简单低并发；细粒度高并发高开销。", "全局锁 vs 每桶锁。", "ORIGINAL_DERIVATION"),
    ("T-OS03-037", "锁竞争", "lock contention", "", "K-OS03-005", "多个执行流同时尝试获取同一锁。", "竞争高时开销放大。", "多线程抢一把锁。", "ORIGINAL_DERIVATION"),
    ("T-OS03-038", "排队锁", "queued lock", "ticket lock", "K-OS03-005", "按票号/队列服务、保证 FIFO 的锁。", "有限等待优于 TAS。", "ticket lock。", "ORIGINAL_DERIVATION"),
    ("T-OS03-039", "读写锁", "read-write lock", "", "K-OS03-005", "读共享、写独占的锁。", "适合读多写少；写者可能饥饿。", "pthread_rwlock。", "ORIGINAL_DERIVATION"),
    ("T-OS03-040", "优先级反转", "priority inversion", "", "K-OS03-005", "高优先级等待低优先级持有的锁，被中优先级间接阻塞。", "与死锁不同；可用继承缓解。", "L 持锁、M 抢占。", "SRC-002#Ch.10"),
]

cwrite("terminology/terms.csv",
       ["term_id", "term_zh", "term_en", "abbreviation", "knowledge_ids", "definition_zh", "distinction_note", "example", "source_ref", "status"],
       [[t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], "DRAFT"] for t in TERMS])

# ---------------------------------------------------------------- misconceptions (parse B13 tables)
def parse_misconceptions():
    rows = []
    seq = {}
    for path in sorted((ROOT / "lessons").glob("K-OS03-*.md")):
        kid = re.match(r"(K-OS03-\d{3})", path.name).group(1)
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
    card("FC-OS03-001-01", "K-OS03-001", "临界资源与临界区的区别？", "资源是被保护对象；临界区是访问它的代码段。", ["概念", "高频"]),
    card("FC-OS03-001-02", "K-OS03-001", "count++ 为什么不是原子？", "读—改—写三步可被交错，导致丢失更新。", ["竞争", "高频"]),
    card("FC-OS03-001-03", "K-OS03-001", "纯读需要互斥吗？", "通常不需要；有写者时需要同步。", ["读共享", "易错"]),
    card("FC-OS03-001-04", "K-OS03-001", "互斥与同步的区别？", "互斥管不同时；同步管先后。", ["辨析"]),
    card("FC-OS03-001-05", "K-OS03-001", "临界区四段？", "进入区、临界区、退出区、剩余区。", ["结构"]),
    card("FC-OS03-001-06", "K-OS03-001", "临界区占比 f 的加速上界？", "S≤1/f；f 为 CS 时间占比。", ["公式"]),
    card("FC-OS03-002-01", "K-OS03-002", "互斥四原则？", "空闲让进、忙则等待、有限等待、让权等待。", ["四原则", "高频"]),
    card("FC-OS03-002-02", "K-OS03-002", "忙则等待与让权等待区别？", "前者管不进入；后者管等待时不占 CPU。", ["辨析"]),
    card("FC-OS03-002-03", "K-OS03-002", "FIFO 等待上界？", "W≤(n−1)L。", ["公式"]),
    card("FC-OS03-002-04", "K-OS03-002", "有限等待=先来先服务吗？", "不是；FIFO 是充分条件，不是必要。", ["易错"]),
    card("FC-OS03-002-05", "K-OS03-002", "纯自旋满足四原则吗？", "前三条可满足，不满足让权等待。", ["自旋"]),
    card("FC-OS03-002-06", "K-OS03-002", "正确性/公平性/性能各看什么？", "互斥/有限等待/开销与扩展。", ["三准则"]),
    card("FC-OS03-003-01", "K-OS03-003", "Peterson 适用几个进程？", "2 个；n 进程需面包店等。", ["Peterson", "高频"]),
    card("FC-OS03-003-02", "K-OS03-003", "Peterson 代码顺序？", "flag[i]=true; turn=j; while(flag[j]&&turn==j);", ["代码"]),
    card("FC-OS03-003-03", "K-OS03-003", "双标志先检查错在哪？", "检查与设置非原子，双方可同时通过。", ["易错"]),
    card("FC-OS03-003-04", "K-OS03-003", "双标志后检查错在哪？", "双方都设置后互等，都进不去。", ["易错"]),
    card("FC-OS03-003-05", "K-OS03-003", "Peterson 有限等待上界？", "W_i≤L_j（对方一次 CS）。", ["公式"]),
    card("FC-OS03-003-06", "K-OS03-003", "弱内存下 Peterson 缺什么？", "原子读写与内存屏障。", ["扩展"]),
    card("FC-OS03-004-01", "K-OS03-004", "关中断保护范围？", "仅本核；多核无效。", ["关中断", "高频"]),
    card("FC-OS03-004-02", "K-OS03-004", "TAS 返回什么？", "返回旧值，并把 lock 设为 1。", ["TAS", "易错"]),
    card("FC-OS03-004-03", "K-OS03-004", "TAS 保证有限等待吗？", "不保证；无排队，可能饥饿。", ["公平性"]),
    card("FC-OS03-004-04", "K-OS03-004", "Swap 获取成功的标志？", "Swap 返回 0。", ["Swap"]),
    card("FC-OS03-004-05", "K-OS03-004", "自旋锁适用场景？", "多核、短临界区、低竞争。", ["选择"]),
    card("FC-OS03-004-06", "K-OS03-004", "原子指令=临界区原子吗？", "不；单条原子，多步仍需锁。", ["易错"]),
    card("FC-OS03-005-01", "K-OS03-005", "互斥锁与信号量区别？", "锁二值/所有权；信号量计数/同步。", ["辨析", "高频"]),
    card("FC-OS03-005-02", "K-OS03-005", "自旋 vs 阻塞如何选？", "短等待自旋；长等待阻塞。", ["选择"]),
    card("FC-OS03-005-03", "K-OS03-005", "ticket lock 为什么公平？", "票号单调、按号服务，FIFO。", ["排队锁"]),
    card("FC-OS03-005-04", "K-OS03-005", "锁粒度越细越好吗？", "不；开销/死锁风险增加。", ["粒度"]),
    card("FC-OS03-005-05", "K-OS03-005", "锁顺序死锁如何预防？", "全局统一锁顺序/超时/检测。", ["死锁"]),
    card("FC-OS03-005-06", "K-OS03-005", "锁保护吞吐上界？", "X≤1/L。", ["公式"]),
]

p = ROOT / "review/flashcards.jsonl"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CARDS) + "\n", encoding="utf-8")

print("formulas", len(FORMULAS), "examples", len(EXAMPLES), "terms", len(TERMS), "misconceptions", len(MIS), "cards", len(CARDS))
