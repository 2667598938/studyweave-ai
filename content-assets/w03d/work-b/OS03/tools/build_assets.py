# -*- coding: utf-8 -*-
"""W03d 辅助资产：银行家算法、安全状态、死锁检测与解除。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS03-015", "K-OS03-016", "K-OS03-017"]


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


def formula(label, kid, title, tex, variables, conditions, derivation, examples):
    return {
        "label": label, "knowledge_id": kid, "title": title, "tex": tex,
        "variables": [{"symbol": s, "meaning": m, "unit": u} for s, m, u in variables],
        "conditions": conditions, "derivation_summary": derivation,
        "unit_note": "符号单位见 variables；布尔/比例类为无量纲。",
        "source_refs": ["ORIGINAL_DERIVATION"], "origin_type": "ORIGINAL_DERIVATION",
        "check": {"method": "逻辑推导 + 数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples, "layer": "E",
    }


FORMULAS = [
    formula("F-OS03-015", "K-OS03-015", "银行家算法安全性检查",
            r"Work\leftarrow Available;\quad Need_i\le Work\Rightarrow Work\leftarrow Work+Allocation_i",
            [("Work", "试探向量", "资源单位"), ("Available", "当前空闲", "资源单位"), ("Need_i", "进程 i 最大剩余需求", "资源单位"), ("Allocation_i", "进程 i 已持有", "资源单位")],
            "Need=Max-Allocation；进程最终会请求到 Max；分配前试探。",
            "若 Need_i≤Work，假设 i 完成并归还 Allocation_i；反复推进，全部完成则安全。",
            ["E-OS03-015-02"]),
    formula("F-OS03-015b", "K-OS03-015", "请求合法性检查",
            r"Req_i\le Need_i\ \land\ Req_i\le Available\ \Rightarrow\ \text{试探分配};\ \text{否则等待}",
            [("Req_i", "进程 i 当前请求", "资源单位"), ("Need_i", "最大剩余需求", "资源单位"), ("Available", "当前空闲", "资源单位")],
            "请求不得超过已声明最大需求，也不得超过当前空闲。",
            "超过 Max 说明进程违约；超过 Available 说明暂时无资源，只能等待。",
            ["E-OS03-015-03"]),
    formula("F-OS03-015c", "K-OS03-015", "资源守恒",
            r"\sum_i Allocation_i+Available=Total",
            [("Allocation_i", "进程 i 持有", "资源单位"), ("Available", "空闲", "资源单位"), ("Total", "资源总量", "资源单位")],
            "资源不丢失、不凭空产生；不考虑换出/外部资源。",
            "每个实例要么被持有要么空闲；试探分配只改变二者划分，不改变总和。",
            ["E-OS03-015-01"]),
    formula("F-OS03-016", "K-OS03-016", "安全状态定义",
            r"\exists \sigma=(\sigma_1,\dots,\sigma_n):\ \forall k,\ Need_{\sigma_k}\le Work_k,\ Work_{k+1}=Work_k+Allocation_{\sigma_k}",
            [("σ", "进程完成顺序", "排列"), ("Work_k", "第 k 步空闲", "资源单位"), ("Need", "最大剩余需求", "资源单位")],
            "存在一个完成序列，使每步请求都可满足。",
            "按 σ 依次完成，每步释放资源；全部完成即安全。",
            ["E-OS03-016-02"]),
    formula("F-OS03-016b", "K-OS03-016", "Work 单调不减",
            r"Work_{k+1}=Work_k+Allocation_{\sigma_k}\ \Rightarrow\ Work_{k+1}\ge Work_k",
            [("Work_k", "第 k 步试探向量", "资源单位"), ("Allocation", "释放量", "资源单位")],
            "资源只增不减（试探中不回滚已完成进程）。",
            "每完成一个进程只增加空闲量；故向量逐分量不减。",
            ["E-OS03-016-03"]),
    formula("F-OS03-016c", "K-OS03-016", "安全蕴含不死锁",
            r"\text{Safe}(S)\ \Rightarrow\ \neg Deadlock(S)",
            [("Safe", "存在安全序列", "布尔"), ("Deadlock", "死锁", "布尔")],
            "安全序列上的进程可依次完成；死锁要求无人能完成。",
            "若存在完成序列，则至少首进程可完成，与“全员永久阻塞”矛盾。",
            ["E-OS03-016-04"]),
    formula("F-OS03-017", "K-OS03-017", "死锁检测推进",
            r"Work\leftarrow Available;\quad Request_i\le Work\Rightarrow Work\leftarrow Work+Allocation_i",
            [("Work", "检测副本", "资源单位"), ("Request_i", "当前请求", "资源单位"), ("Allocation_i", "持有", "资源单位")],
            "检测在分配后运行；只看当前已请求量。",
            "当前请求可满足的进程可完成并释放；反复推进，剩余进程即死锁组。",
            ["E-OS03-017-02"]),
    formula("F-OS03-017b", "K-OS03-017", "检测成本",
            r"C_{\mathrm{detect}}=f\cdot c_d",
            [("C_detect", "单位时间检测开销", "时间/单位时间"), ("f", "检测频率", "次/单位时间"), ("c_d", "单次检测成本", "时间")],
            "每次检测成本近似固定；忽略缓存/增量优化。",
            "总开销=频率×单次成本；频率越高，发现越早但开销越大。",
            ["E-OS03-017-03"]),
    formula("F-OS03-017c", "K-OS03-017", "牺牲者代价",
            r"Cost_i=w_1 held_i+w_2 remaining_i+w_3 rollback_i+w_4 prio_i",
            [("held", "持有资源数", "个"), ("remaining", "剩余执行时间", "时间"), ("rollback", "回滚成本", "时间"), ("prio", "优先级权重", "无量纲")],
            "选择代价最小者作为牺牲者；权重由策略定。",
            "四项加权求和；实际系统可按策略裁剪。",
            ["E-OS03-017-04"]),
]

EXAMPLES = [
    ("E-OS03-015-01", "K-OS03-015", "资源守恒", "Total=(10,5,7)，Allocation 合计=(7,2,5)，Available 应为多少？", "Available=(3,3,2)；逐类做减法，验证总和守恒。", "EASY"),
    ("E-OS03-015-02", "K-OS03-015", "安全序列", "经典 5 进程 3 资源，Available=(3,3,2)，求一个安全序列。", "P1→P3→P4→P0→P2；每步 Need≤Work，完成后加 Allocation。", "MEDIUM"),
    ("E-OS03-015-03", "K-OS03-015", "请求检查", "P1 请求 (1,0,2)，Need=(1,2,2)，Available=(3,3,2)；能否试分配？", "请求≤Need 且≤Available；试分配后 Available=(2,3,0)，再判安全。", "MEDIUM"),
    ("E-OS03-015-04", "K-OS03-015", "拒绝", "P4 请求 (3,3,0) 为什么被拒？", "虽≤Need=(3,3,2) 且≤Available=(3,3,2)，但试分配后无安全序列，拒绝并回滚。", "HARD"),
    ("E-OS03-016-01", "K-OS03-016", "定义", "安全状态的定义是什么？", "存在进程完成序列，使每个进程都能获得其最大剩余需求并完成。", "EASY"),
    ("E-OS03-016-02", "K-OS03-016", "判定", "Available=(3,3,2)，如何用 Work/Finish 判安全？", "Work=Available；反复找 Need≤Work 的进程，完成并加 Allocation；全完成则安全。", "MEDIUM"),
    ("E-OS03-016-03", "K-OS03-016", "多解", "一个状态可以有几个安全序列？", "可以多个；只要存在一个即可，不要求唯一。", "EASY"),
    ("E-OS03-016-04", "K-OS03-016", "反例", "不安全是否一定死锁？", "不一定；不安全只是“不能保证”，可能实际请求更小而未死锁。", "HARD"),
    ("E-OS03-017-01", "K-OS03-017", "单实例", "等待图 P1→P2→P1，是否死锁？", "有环，单实例下即死锁；可杀 P1/P2 或抢占回滚。", "EASY"),
    ("E-OS03-017-02", "K-OS03-017", "多实例", "Available=(0,0)，P1/P2 互等，P3 不请求；是否死锁？", "P3 Request=(0,0) 可完成，Work 变 (1,1)，P1/P2 依次完成；无死锁。", "MEDIUM"),
    ("E-OS03-017-03", "K-OS03-017", "频率", "检测频率翻倍，开销如何变？", "近似翻倍；恢复延迟下降，需权衡。", "EASY"),
    ("E-OS03-017-04", "K-OS03-017", "牺牲者", "如何选择被终止进程？", "按持有少、剩余短、回滚小、优先级低、被抢次数少综合打分，选代价最小。", "HARD"),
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
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W03d-408-OS03", "items": items})

TERMS = [
    ("T-OS03-113", "银行家算法", "Banker's algorithm", "K-OS03-015", "分配前试探，保证进入安全状态的死锁避免算法。"),
    ("T-OS03-114", "最大需求", "Maximum claim", "K-OS03-015", "进程声明对每类资源的最大需求量 Max。"),
    ("T-OS03-115", "剩余需求", "Need", "K-OS03-015", "Max-Allocation，进程还可能申请的量。"),
    ("T-OS03-116", "试探分配", "Tentative allocation", "K-OS03-015", "假定满足请求，检查安全性；不安全则回滚。"),
    ("T-OS03-117", "安全序列", "Safe sequence", "K-OS03-015", "使每个进程都能依次完成的进程顺序。"),
    ("T-OS03-118", "资源向量", "Resource vector", "K-OS03-015", "Available/Allocation/Need/Max 的逐类表示。"),
    ("T-OS03-119", "回滚", "Rollback", "K-OS03-015", "撤销试探分配，恢复原状态。"),
    ("T-OS03-120", "请求向量", "Request vector", "K-OS03-015", "本次请求各资源数量。"),
    ("T-OS03-121", "安全状态", "Safe state", "K-OS03-016", "存在安全序列的状态。"),
    ("T-OS03-122", "不安全状态", "Unsafe state", "K-OS03-016", "不存在安全序列，但不一定已死锁。"),
    ("T-OS03-123", "完成序列", "Completion sequence", "K-OS03-016", "按序完成全部进程的序列。"),
    ("T-OS03-124", "Work 向量", "Work vector", "K-OS03-016", "安全性检查中的试探空闲量。"),
    ("T-OS03-125", "Finish 标记", "Finish flag", "K-OS03-016", "标记进程是否已被假设完成。"),
    ("T-OS03-126", "保守判定", "Conservative check", "K-OS03-016", "按最大需求判定，可能把安全余量判没。"),
    ("T-OS03-127", "安全序列多解", "Multiple safe sequences", "K-OS03-016", "同一状态可有多个合法完成顺序。"),
    ("T-OS03-128", "死锁检测", "Deadlock detection", "K-OS03-017", "允许死锁发生后发现它。"),
    ("T-OS03-129", "等待图", "Wait-for graph", "K-OS03-017", "单实例下进程等待关系图，有环即死锁。"),
    ("T-OS03-130", "检测矩阵", "Detection matrix", "K-OS03-017", "Available/Allocation/Request 三表。"),
    ("T-OS03-131", "当前请求", "Current request", "K-OS03-017", "已发生但未满足的请求，区别于 Need。"),
    ("T-OS03-132", "终止解除", "Termination recovery", "K-OS03-017", "杀进程释放资源。"),
    ("T-OS03-133", "抢占解除", "Preemption recovery", "K-OS03-017", "夺走资源并让被夺者回滚。"),
    ("T-OS03-134", "牺牲者", "Victim", "K-OS03-017", "被选为终止/抢占的进程。"),
    ("T-OS03-135", "饥饿", "Starvation", "K-OS03-017", "同一进程被反复选中，长期得不到资源。"),
    ("T-OS03-136", "检查点", "Checkpoint", "K-OS03-017", "保存进程状态以便回滚重启。"),
]

def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)

MIS = [
    ("M-OS03-015-01", "K-OS03-015", "银行家算法检查的是当前请求", "混淆 Need 与 Request", "安全性检查用 Need；请求检查才用 Request"),
    ("M-OS03-015-02", "K-OS03-015", "试分配后不必回滚", "忽略拒绝路径", "不安全必须回滚到原状态"),
    ("M-OS03-015-03", "K-OS03-015", "Need 可以大于 Max", "违反定义", "Need=Max-Allocation，必≤Max"),
    ("M-OS03-015-04", "K-OS03-015", "安全序列唯一", "忽略多解", "只要存在一个，可能多解"),
    ("M-OS03-015-05", "K-OS03-015", "请求超过 Available 也可试分配", "违反资源约束", "超过 Available 只能等待"),
    ("M-OS03-015-06", "K-OS03-015", "银行家算法能防所有死锁", "忽略前提", "要求预知 Max、无环外资源、不可抢占模型"),
    ("M-OS03-015-07", "K-OS03-015", "分配后总量会变", "忽略守恒", "试探不改变 Total，只改变划分"),
    ("M-OS03-016-01", "K-OS03-016", "安全=不会死锁", "混淆保证与实际", "安全⇒不死锁；不安全不一定死锁"),
    ("M-OS03-016-02", "K-OS03-016", "不安全=已死锁", "把保守判定当事实", "不安全只是不能保证"),
    ("M-OS03-016-03", "K-OS03-016", "Work 从 0 开始", "漏掉 Available", "Work 初始=Available"),
    ("M-OS03-016-04", "K-OS03-016", "完成后不加 Allocation", "漏释放", "必须加 Allocation"),
    ("M-OS03-016-05", "K-OS03-016", "只完成一部分也算安全", "忽略全部完成", "所有 Finish 为真才安全"),
    ("M-OS03-016-06", "K-OS03-016", "安全序列必须按 PID 升序", "混淆编号与顺序", "任意合法顺序均可"),
    ("M-OS03-016-07", "K-OS03-016", "Need 是下一次请求", "混淆最大/当前", "Need 是最大剩余需求"),
    ("M-OS03-017-01", "K-OS03-017", "检测用 Need", "混淆未来/当前", "检测用 Request"),
    ("M-OS03-017-02", "K-OS03-017", "多实例有环必死锁", "忽略外部释放", "需 Work 推进判断"),
    ("M-OS03-017-03", "K-OS03-017", "检测到就必须杀全部", "忽略逐个终止", "可逐个杀/抢占"),
    ("M-OS03-017-04", "K-OS03-017", "抢占不用回滚", "忽略一致性", "被抢者必须回滚"),
    ("M-OS03-017-05", "K-OS03-017", "检测越频繁越好", "忽略开销", "频率与延迟权衡"),
    ("M-OS03-017-06", "K-OS03-017", "牺牲者只看优先级", "忽略代价/饥饿", "综合持有/剩余/回滚/次数"),
    ("M-OS03-017-07", "K-OS03-017", "检测算法能预防死锁", "混淆事后/事前", "检测只在发生后发现"),
]

def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])

def build_cards():
    prompts = {
        "K-OS03-015": ["银行家算法输入哪四表？", "安全序列怎么找？", "请求检查两个条件？", "试分配不安全怎么办？", "Need 与 Max 关系？", "银行家能防所有死锁吗？"],
        "K-OS03-016": ["安全状态定义？", "Work 初值？", "完成后 Work 怎么变？", "安全⇒不死锁？", "不安全⇒死锁？", "安全序列唯一吗？"],
        "K-OS03-017": ["单实例检测用什么？", "多实例检测三表？", "检测与银行家输入差别？", "检测到死锁怎么解除？", "抢占为什么要回滚？", "牺牲者怎么选？"],
    }
    answers = {
        "K-OS03-015": ["Available、Max、Allocation、Need。", "Work=Available，反复找 Need≤Work，完成加 Allocation。", "Req≤Need 且 Req≤Available。", "回滚，进程等待。", "Need=Max-Allocation。", "不能；需预知 Max 等前提。"],
        "K-OS03-016": ["存在完成序列的状态。", "Available。", "加该进程 Allocation。", "是。", "不一定。", "不唯一。"],
        "K-OS03-017": ["等待图，有环即死锁。", "Available、Allocation、Request。", "检测用 Request，银行家用 Need。", "终止进程或抢占+回滚。", "保持一致性。", "按持有/剩余/回滚/优先级/被抢次数综合。"],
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
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W03d-408-OS03", "formulas": FORMULAS})
    build_examples(); build_terms(); build_mis(); build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 18)

if __name__ == "__main__":
    main()
