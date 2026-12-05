# -*- coding: utf-8 -*-
"""W03c 辅助资产：条件变量、死锁四条件、资源分配图、死锁预防。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-011", "K-OS03-012", "K-OS03-013", "K-OS03-014"]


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
        "label": label, "knowledge_id": kid, "title": title, "tex": tex,
        "variables": [{"symbol": s, "meaning": m, "unit": u} for s, m, u in variables],
        "conditions": conditions, "derivation_summary": derivation,
        "unit_note": "符号单位见 variables；布尔/比例类为无量纲。",
        "source_refs": refs or ["ORIGINAL_DERIVATION"], "origin_type": "ORIGINAL_DERIVATION",
        "check": {"method": "逻辑推导 + 交错枚举/数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples, "layer": "E",
    }


FORMULAS = [
    formula("F-OS03-011", "K-OS03-011", "谓词不变式", r"\text{wait 返回后}\ P(x)\ \text{必须重新成立}",
            [("P(x)", "共享数据上的谓词", "布尔"), ("wait", "条件等待", "操作")],
            "Mesa 语义；被唤醒者重新竞争锁；其他执行流可能已修改共享数据。",
            "signal 只移就绪，不保证条件稳定；返回后必须重新检查，故 P 可能再次为假。",
            ["E-OS03-011-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-011b", "K-OS03-011", "wait 原子性",
            r"wait(c,m):\ \langle \text{enqueue}(c),\ unlock(m),\ block\rangle_{\mathrm{atomic}}",
            [("c", "条件变量", "对象"), ("m", "互斥锁", "对象"), ("enqueue", "入队", "操作"), ("unlock", "释放锁", "操作"), ("block", "阻塞", "操作")],
            "条件变量与互斥锁配套；调用前持有 m。",
            "若先释放后入队，signal 可在空队列时丢失；原子性防止丢唤醒。",
            ["E-OS03-011-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-011c", "K-OS03-011", "信号丢失",
            r"signal(c)\ \land\ |Q_c|=0\ \Rightarrow\ \text{无效果}",
            [("Q_c", "条件 c 的等待队列", "集合"), ("signal", "唤醒操作", "操作")],
            "条件变量无记忆；signal 只对当前队列有效。",
            "空队列无唤醒对象；信号不保存，后续 wait 收不到。",
            ["E-OS03-011-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-012", "K-OS03-012", "死锁的必要条件",
            r"DL\ \Rightarrow\ (M\ \land\ H\ \land\ N\ \land\ C)",
            [("DL", "死锁", "布尔"), ("M", "互斥", "布尔"), ("H", "占有并等待", "布尔"), ("N", "不可抢占", "布尔"), ("C", "循环等待", "布尔")],
            "资源死锁；四条件同时存在。",
            "任一条件不成立时，等待链可被共享/一次申请/抢占/无环打断，故死锁必四条件齐备。",
            ["E-OS03-012-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-012b", "K-OS03-012", "单实例有环即死锁",
            r"(\text{每类资源仅 1 实例})\ \land\ C\ \Rightarrow\ DL",
            [("C", "资源分配图有环", "布尔"), ("DL", "死锁", "布尔")],
            "每类资源恰 1 个实例；资源分配图模型。",
            "环上每进程等待的资源恰被下一进程持有；无额外实例可满足；全员永久阻塞。",
            ["E-OS03-012-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-012c", "K-OS03-012", "多实例有环不必然死锁",
            r"(\text{某类资源实例数}>1)\ \land\ C\ \nRightarrow\ DL",
            [("C", "有环", "布尔"), ("DL", "死锁", "布尔")],
            "存在多实例资源类；图模型。",
            "环外空闲实例可能满足环上请求，或环外进程释放实例打破环，故有环只是可能。",
            ["E-OS03-012-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-013", "K-OS03-013", "图规模",
            r"|E|=|E_{\mathrm{req}}|+|E_{\mathrm{assign}}|,\qquad |E_{\mathrm{assign}}|=\sum_j \text{已分配实例数}_j",
            [("E", "边集", "集合"), ("E_req", "请求边", "集合"), ("E_assign", "分配边", "集合"), ("j", "资源类", "索引")],
            "RAG 二部图；每条分配边对应一个已分配实例。",
            "请求边每个未满足请求一条；分配边每个已分配实例一条。",
            ["E-OS03-013-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-013b", "K-OS03-013", "单实例有环",
            r"\text{cycle}(G)\ \Longleftrightarrow\ DL,\qquad \text{每类资源 }m_j=1",
            [("cycle(G)", "图中有环", "布尔"), ("DL", "死锁", "布尔"), ("m_j", "资源类 j 的实例数", "个")],
            "每类资源实例数为 1。",
            "环上等待链与持有链重合；无额外实例；环上无人能推进，故等价。",
            ["E-OS03-013-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-013c", "K-OS03-013", "约简判据",
            r"\forall j:\ need_{ij}\le avail_j\ \Rightarrow\ P_i\ \text{可完成};\qquad avail_j\leftarrow avail_j+held_{ij}",
            [("need_ij", "进程 i 对资源类 j 的请求数", "个"), ("avail_j", "当前空闲实例数", "个"), ("held_ij", "进程 i 持有数", "个")],
            "多实例 RAG；请求向量与空闲向量逐类比较。",
            "请求全部可满足的进程可运行完成并释放持有；反复消去，若全消则无死锁。",
            ["E-OS03-013-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-014", "K-OS03-014", "资源全序约束",
            r"\forall i:\ req_i(R_a)\land req_i(R_b)\land a<b\ \Rightarrow\ R_a\ \text{先于}\ R_b",
            [("req_i(R)", "进程 i 请求资源 R", "布尔"), ("a,b", "资源编号", "整数"), ("先于", "申请顺序", "关系")],
            "所有进程遵守同一全序；编号稳定。",
            "申请只能递增，等待边不能回到起点，故无环。",
            ["E-OS03-014-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-014b", "K-OS03-014", "全序无环",
            r"\text{若所有申请沿全序递增，则等待图无环}",
            [("等待图", "进程等待关系", "图"), ("全序", "资源编号顺序", "关系")],
            "所有进程同一全序；无逆序申请。",
            "环上边对应编号严格递增，回到起点将得到 a<a，矛盾。",
            ["E-OS03-014-02"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS03-014c", "K-OS03-014", "一次性申请的等待",
            r"W_i\le \max(0,\ \sum_j need_{ij}-\sum_j avail_j)\ \text{的资源等待}",
            [("W_i", "进程 i 的等待", "时间单位"), ("need_ij", "需求", "个"), ("avail_j", "空闲", "个")],
            "一次性申请全部资源；资源不可抢占；需求可预知。",
            "一次拿不齐则整体等待；等待取决于最紧缺资源，可能很长。",
            ["E-OS03-014-03"], refs=["ORIGINAL_DERIVATION"]),
]

EXAMPLES = [
    ("E-OS03-011-01", "K-OS03-011", "等待", "写出等待 count>0 的标准代码，说明为什么用 while。", "lock(m); while(count==0) wait(c,m); 取数据; unlock(m)。Mesa 下被唤醒后条件可能再变，必须重新检查。", "EASY"),
    ("E-OS03-011-02", "K-OS03-011", "原子性", "wait 的三步原子操作是什么？先释放锁再入队会怎样？", "入队、释放锁、阻塞；先释放后入队会在空队列窗口丢 signal，等待者永久睡眠。", "MEDIUM"),
    ("E-OS03-011-03", "K-OS03-011", "丢失", "signal 时队列为空，下一次 wait 能收到吗？", "不能；条件变量无记忆，空队列 signal 无效果。", "EASY"),
    ("E-OS03-011-04", "K-OS03-011", "语义", "Mesa 与 Hoare 的 signal 差别？各对 while 的要求？", "Hoare 立即移交、条件稳定，可用 if；Mesa 只移就绪、条件可能再变，必须 while。", "HARD"),
    ("E-OS03-012-01", "K-OS03-012", "四条件", "写出死锁四条件，并说明资源有序破坏哪条。", "互斥、占有并等待、不可抢占、循环等待；资源有序破坏循环等待。", "EASY"),
    ("E-OS03-012-02", "K-OS03-012", "对应", "打印机+扫描仪例子中四条件分别对应什么？", "打印机/扫描仪一次一人=互斥；各持一个等另一个=占有并等待；不能抢=不可抢占；互等=循环等待。", "MEDIUM"),
    ("E-OS03-012-03", "K-OS03-012", "充分性", "单实例有环是否一定死锁？多实例呢？", "单实例一定；多实例不一定，需约简/银行家算法。", "MEDIUM"),
    ("E-OS03-012-04", "K-OS03-012", "区分", "死锁、活锁、饥饿各举一例。", "死锁：两人各持一笔互等；活锁：不断让步重试仍撞车；饥饿：低优先级长期抢不到锁。", "EASY"),
    ("E-OS03-013-01", "K-OS03-013", "画图", "P1 持 R1 等 R2，P2 持 R2 等 R1，各 1 实例；画图判死锁。", "R1→P1、P1→R2、R2→P2、P2→R1；环 P1→R2→P2→R1→P1；单实例死锁。", "MEDIUM"),
    ("E-OS03-013-02", "K-OS03-013", "多实例", "同上但 R1 有 2 实例、P1 只持 1 个；是否死锁？", "R1 空闲 1，P2 请求 R1 可满足；P2 完成释放 R2，P1 再完成；无死锁。", "HARD"),
    ("E-OS03-013-03", "K-OS03-013", "无环", "无环但有等待，为什么无死锁？", "等待链末端进程不请求他人资源，可完成并释放；链式推进，无永久阻塞。", "EASY"),
    ("E-OS03-013-04", "K-OS03-013", "约简", "P1 请求 R1（空闲 1），P2 请求 R2（空闲 0），P1 持 R2；能否约简？", "P1 的 R1 可满足→P1 完成释放 R2→P2 可完成；可约简，无死锁。", "MEDIUM"),
    ("E-OS03-014-01", "K-OS03-014", "对应", "四种预防手段各破坏哪条条件？", "共享/假脱机=互斥；一次性申请=占有并等待；抢占/回滚=不可抢占；资源编号=循环等待。", "EASY"),
    ("E-OS03-014-02", "K-OS03-014", "有序", "资源编号 R1<R2<R3，进程需 R3、R1；如何申请？", "先 R1 再 R3；不能先 R3 再 R1。", "EASY"),
    ("E-OS03-014-03", "K-OS03-014", "代价", "一次性申请为什么降低利用率？", "提前占用暂时不用的资源；大请求可能长期拿不齐，导致饥饿与并发下降。", "MEDIUM"),
    ("E-OS03-014-04", "K-OS03-014", "抢占", "抢占式预防需要保存什么？可能引发什么问题？", "保存寄存器/内存/事务状态，回滚到安全点；可能活锁、开销大、数据不一致。", "HARD"),
]

def build_examples():
    items = []
    for eid, kid, kind, prompt, answer, diff in EXAMPLES:
        items.append({"example_id": eid, "knowledge_id": kid, "title": f"{kid} {kind}例题",
                      "prompt": prompt, "answer": answer,
                      "solution_steps": [s.strip() for s in answer.replace("；", "。").split("。") if s.strip()],
                      "difficulty": diff, "source_type": "ORIGINAL",
                      "source_note": "本包原创教学例题，不是真题；未取自任何教材/试卷原文。",
                      "formula_refs": [], "layer": "E", "status": "DRAFT"})
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W03c-408-OS03", "items": items})

TERMS = [
    ("T-OS03-081", "条件变量", "Condition variable", "K-OS03-011", "等待谓词的队列，提供 wait/signal/broadcast，无计数、无记忆。"),
    ("T-OS03-082", "wait", "Condition wait", "K-OS03-011", "原子释放互斥锁并阻塞，返回时重新持锁。"),
    ("T-OS03-083", "signal", "Condition signal", "K-OS03-011", "唤醒一个等待者；空队列时无效果。"),
    ("T-OS03-084", "broadcast", "Broadcast / notifyAll", "K-OS03-011", "唤醒全部等待者；可能惊群。"),
    ("T-OS03-085", "谓词", "Predicate", "K-OS03-011", "共享数据上的条件表达式。"),
    ("T-OS03-086", "Mesa 语义", "Mesa semantics", "K-OS03-011", "signal 只移就绪，需 while 重新检查。"),
    ("T-OS03-087", "Hoare 语义", "Hoare semantics", "K-OS03-011", "signal 立即移交，条件稳定。"),
    ("T-OS03-088", "信号丢失", "Lost wakeup", "K-OS03-011", "空队列 signal 无效，后续 wait 收不到。"),
    ("T-OS03-089", "死锁", "Deadlock", "K-OS03-012", "一组执行流互相等待对方资源，永久阻塞。"),
    ("T-OS03-090", "互斥条件", "Mutual exclusion", "K-OS03-012", "资源一次只能一个执行流使用。"),
    ("T-OS03-091", "占有并等待", "Hold and wait", "K-OS03-012", "持有资源同时等待其他被占资源。"),
    ("T-OS03-092", "不可抢占", "No preemption", "K-OS03-012", "资源只能自愿释放，不能被强制夺走。"),
    ("T-OS03-093", "循环等待", "Circular wait", "K-OS03-012", "等待关系成环。"),
    ("T-OS03-094", "活锁", "Livelock", "K-OS03-012", "仍在运行/重试但无进展。"),
    ("T-OS03-095", "饥饿", "Starvation", "K-OS03-012", "个体长期得不到资源，系统仍推进。"),
    ("T-OS03-096", "通信死锁", "Communication deadlock", "K-OS03-012", "等待消息/应答形成的死锁。"),
    ("T-OS03-097", "资源分配图", "Resource allocation graph", "K-OS03-013", "进程/资源类/实例的二部有向图。"),
    ("T-OS03-098", "请求边", "Request edge", "K-OS03-013", "进程指向资源类，表示未满足请求。"),
    ("T-OS03-099", "分配边", "Assignment edge", "K-OS03-013", "资源实例指向进程，表示已分配。"),
    ("T-OS03-100", "等待图", "Wait-for graph", "K-OS03-013", "只含进程的等待关系图，单实例等价 RAG。"),
    ("T-OS03-101", "约简", "Reduction", "K-OS03-013", "删除可完成进程的边，反复消去判死锁。"),
    ("T-OS03-102", "实例", "Instance", "K-OS03-013", "资源类中的一个具体单位。"),
    ("T-OS03-103", "不可约简核", "Irreducible kernel", "K-OS03-013", "约简后剩余的可能死锁进程集合。"),
    ("T-OS03-104", "拓扑排序", "Topological sort", "K-OS03-013", "删除入度 0 结点判环。"),
    ("T-OS03-105", "死锁预防", "Deadlock prevention", "K-OS03-014", "静态破坏四条件之一。"),
    ("T-OS03-106", "假脱机", "Spooling", "K-OS03-014", "把独占设备改成队列化请求。"),
    ("T-OS03-107", "一次性申请", "All-or-none allocation", "K-OS03-014", "全拿或全不拿，破坏占有并等待。"),
    ("T-OS03-108", "抢占", "Preemption", "K-OS03-014", "强制夺走资源，需保存/回滚。"),
    ("T-OS03-109", "资源有序分配", "Resource ordering", "K-OS03-014", "按全序申请，破坏循环等待。"),
    ("T-OS03-110", "死锁避免", "Deadlock avoidance", "K-OS03-014", "动态判安全，如银行家算法。"),
    ("T-OS03-111", "安全状态", "Safe state", "K-OS03-014", "存在完成序列的状态。"),
    ("T-OS03-112", "优先级反转", "Priority inversion", "K-OS03-014", "低优先级持锁阻塞高优先级。"),
]

def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)

MIS = [
    ("M-OS03-011-01", "K-OS03-011", "条件变量就是锁", "混淆等待队列与互斥", "条件变量必须配互斥锁/管程"),
    ("M-OS03-011-02", "K-OS03-011", "wait 只睡眠不释放锁", "忽略原子释放", "wait 原子释放锁并入队"),
    ("M-OS03-011-03", "K-OS03-011", "用 if 检查条件", "忽略 Mesa 重新竞争", "必须 while 重新检查"),
    ("M-OS03-011-04", "K-OS03-011", "signal 一定唤醒", "忽略空队列", "空队列 signal 丢失"),
    ("M-OS03-011-05", "K-OS03-011", "条件变量有计数", "当信号量用", "条件变量无计数、无记忆"),
    ("M-OS03-011-06", "K-OS03-011", "signal 后条件一定为真", "忽略 Mesa", "Mesa 下可能再变；Hoare 才稳定"),
    ("M-OS03-011-07", "K-OS03-011", "可以不持锁 wait", "忽略前置条件", "必须持有互斥锁"),
    ("M-OS03-012-01", "K-OS03-012", "四条件成立就一定死锁", "把必要当充分", "多实例下不充分；单实例有环才充分"),
    ("M-OS03-012-02", "K-OS03-012", "有环就一定死锁", "忽略多实例", "多实例有环不一定"),
    ("M-OS03-012-03", "K-OS03-012", "死锁就是饥饿", "混淆整组/个体", "死锁整组阻塞；饥饿个体长期等待"),
    ("M-OS03-012-04", "K-OS03-012", "活锁就是死锁", "忽略仍在运行", "活锁不阻塞，状态在变但无进展"),
    ("M-OS03-012-05", "K-OS03-012", "资源共享就不会死锁", "忽略其他资源", "其他不可共享资源仍可能死锁"),
    ("M-OS03-012-06", "K-OS03-012", "可抢占资源也会死锁", "忽略不可抢占", "可抢占破坏死锁条件"),
    ("M-OS03-012-07", "K-OS03-012", "四条件缺一仍可能死锁", "违反必要性", "死锁必须四条同时成立"),
    ("M-OS03-013-01", "K-OS03-013", "有环就一定死锁", "忽略多实例", "单实例才等价；多实例需约简"),
    ("M-OS03-013-02", "K-OS03-013", "无环也可能死锁", "违反图论结论", "无环必无死锁（资源图模型内）"),
    ("M-OS03-013-03", "K-OS03-013", "分配边方向画反", "混淆谁持有", "资源实例→进程"),
    ("M-OS03-013-04", "K-OS03-013", "请求边方向画反", "混淆谁等待", "进程→资源类"),
    ("M-OS03-013-05", "K-OS03-013", "等待图可判多实例", "丢失实例计数", "等待图只适单实例"),
    ("M-OS03-013-06", "K-OS03-013", "约简一次就够", "忽略反复释放", "需循环约简直到不能删"),
    ("M-OS03-013-07", "K-OS03-013", "不可约简=必然已死锁", "忽略调度", "表示可能死锁，需结合状态"),
    ("M-OS03-014-01", "K-OS03-014", "预防=避免", "混淆静态/动态", "预防破坏条件；避免判安全"),
    ("M-OS03-014-02", "K-OS03-014", "资源有序=按大小排序申请", "忽略全序", "所有进程同一全序，递增申请"),
    ("M-OS03-014-03", "K-OS03-014", "一次性申请提高利用率", "忽略提前占用", "通常降低利用率"),
    ("M-OS03-014-04", "K-OS03-014", "抢占不会影响正确性", "忽略回滚", "需保存/恢复，可能不一致"),
    ("M-OS03-014-05", "K-OS03-014", "共享所有资源就能防所有死锁", "忽略通信死锁", "只防资源死锁"),
    ("M-OS03-014-06", "K-OS03-014", "编号可随意变化", "忽略全序稳定", "运行中编号必须稳定"),
    ("M-OS03-014-07", "K-OS03-014", "预防可完全消除饥饿", "混淆死锁/饥饿", "可能仍饥饿"),
]

def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])

def build_cards():
    prompts = {
        "K-OS03-011": ["条件变量是什么？", "wait 的三步？", "signal 空队列？", "Mesa 用 if 还是 while？", "条件变量有计数吗？", "broadcast 代价？"],
        "K-OS03-012": ["死锁四条件？", "四条件是充分吗？", "单实例有环？", "多实例有环？", "死锁 vs 饥饿？", "活锁是什么？"],
        "K-OS03-013": ["RAG 两种边方向？", "单实例判死锁？", "多实例判死锁？", "等待图何时等价？", "约简做什么？", "无环说明？"],
        "K-OS03-014": ["四种预防手段？", "资源有序破坏哪条？", "一次性申请代价？", "抢占需要什么？", "预防 vs 避免？", "假脱机是共享吗？"],
    }
    answers = {
        "K-OS03-011": ["等待谓词的队列，不是锁。", "入队、释放锁、阻塞。", "无效果，信号丢失。", "while。", "无计数、无记忆。", "惊群/无效竞争。"],
        "K-OS03-012": ["互斥、占有并等待、不可抢占、循环等待。", "必要不充分；多实例反例。", "有环即死锁。", "有环只是可能，需约简。", "死锁整组阻塞；饥饿个体。", "仍运行/重试但无进展。"],
        "K-OS03-013": ["进程→资源请求；资源→进程分配。", "找环，有环即死锁。", "约简，能全消则无死锁。", "单实例等价；多实例不等价。", "删除可完成进程，释放资源。", "无死锁。"],
        "K-OS03-014": ["共享、一次性申请、抢占、资源有序。", "循环等待。", "利用率低、饥饿。", "保存/回滚。", "静态破坏 vs 动态判安全。", "不是；是队列化虚拟化。"],
    }
    rows, n = [], 0
    for kid in KIDS:
        for i, q in enumerate(prompts[kid]):
            n += 1
            rows.append({"card_id": f"FC-OS03-{n:03d}", "knowledge_id": kid, "front": q, "back": answers[kid][i], "tags": ["OS03", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def main():
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W03c-408-OS03", "formulas": FORMULAS})
    build_examples(); build_terms(); build_mis(); build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 24)

if __name__ == "__main__":
    main()
