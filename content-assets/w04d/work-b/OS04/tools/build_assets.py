# -*- coding: utf-8 -*-
"""W04d 辅助资产：OS04 016–020 FIFO/OPT/LRU/Clock/Belady。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-016", "K-OS04-017", "K-OS04-018", "K-OS04-019", "K-OS04-020"]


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
    formula("F-OS04-016", "K-OS04-016", "缺页率", r"p=N_{fault}/N_{access}", [("N_fault", "缺页次数", "次"), ("N_access", "访问次数", "次")], "统计区间一致。", "次数比。", ["E-OS04-016-01"]),
    formula("F-OS04-016b", "K-OS04-016", "FIFO 队列", r"Q=[p_1,\ldots,p_m]", [("Q", "队列", "页号"), ("m", "帧数", "整数")], "队头最老。", "淘汰队头，新页入队尾。", ["E-OS04-016-02"]),
    formula("F-OS04-016c", "K-OS04-016", "EAT", r"EAT=(1-p)t_{hit}+p t_{fault}", [("p", "缺页率", "比例"), ("t_hit", "命中", "ns"), ("t_fault", "缺页", "ms")], "两态。", "加权。", ["E-OS04-016-03"]),
    formula("F-OS04-017", "K-OS04-017", "OPT 选择", r"victim=\arg\max_{p\in F} next(p)", [("next", "未来下次位置", "下标"), ("F", "帧集合", "集合")], "需 future。", "选最远/∞。", ["E-OS04-017-01"]),
    formula("F-OS04-017b", "K-OS04-017", "OPT 缺页下界", r"N_{fault}^{OPT}=\min_{\mathcal{A}}N_{fault}^{\mathcal{A}}", [("A", "算法集合", "集合")], "给定串/帧数。", "最优。", ["E-OS04-017-02"]),
    formula("F-OS04-017c", "K-OS04-017", "性能比", r"\eta=N^{actual}/N^{OPT}", [("N", "缺页次数", "次")], "OPT 非零。", "接近 1 越好。", ["E-OS04-017-03"]),
    formula("F-OS04-018", "K-OS04-018", "LRU 选择", r"victim=\arg\min_{p\in F} last(p)", [("last", "最近访问时间", "时间")], "记录历史。", "选最久。", ["E-OS04-018-01"]),
    formula("F-OS04-018b", "K-OS04-018", "栈式包含", r"F_m(i)\subseteq F_{m+1}(i)", [("F", "驻留集", "集合")], "LRU/OPT。", "多帧保留更多。", ["E-OS04-018-02"]),
    formula("F-OS04-018c", "K-OS04-018", "缺页率", r"p=N_{fault}/N_{access}", [("N", "次数", "次")], "同 016。", "次数比。", ["E-OS04-018-03"]),
    formula("F-OS04-019", "K-OS04-019", "扫描上界", r"S\le 2n", [("S", "扫描次数", "次"), ("n", "帧数", "整数")], "全 A=1 最坏。", "两圈。", ["E-OS04-019-01"]),
    formula("F-OS04-019b", "K-OS04-019", "改进 Clock 优先级", r"(0,0)>(0,1)>(1,0)>(1,1)", [("A", "访问位", "布尔"), ("D", "脏位", "布尔")], "优先不脏不用。", "减少写回。", ["E-OS04-019-02"]),
    formula("F-OS04-019c", "K-OS04-019", "缺页率", r"p=N_{fault}/N_{access}", [("N", "次数", "次")], "同 016。", "次数比。", ["E-OS04-019-03"]),
    formula("F-OS04-020", "K-OS04-020", "驻留集包含", r"F_m(i)\subseteq F_{m+1}(i)", [("F", "驻留集", "集合")], "栈式算法。", "包含关系。", ["E-OS04-020-01"]),
    formula("F-OS04-020b", "K-OS04-020", "单调性", r"N_{fault}(m+1)\le N_{fault}(m)", [("N", "缺页次数", "次")], "栈式。", "缺页不增。", ["E-OS04-020-02"]),
    formula("F-OS04-020c", "K-OS04-020", "异常定义", r"N_{fault}(m+1)>N_{fault}(m)", [("N", "缺页次数", "次")], "非栈式可能。", "反例。", ["E-OS04-020-03"]),
]

EXAMPLES = [
    ("E-OS04-016-01", "K-OS04-016", "模拟", "串 1,2,3,4,1,2,5,1,2,3,4,5，3 帧 FIFO？", "9 次缺页。", "HARD"),
    ("E-OS04-016-02", "K-OS04-016", "模拟", "同上 4 帧 FIFO？", "10 次缺页（Belady）。", "HARD"),
    ("E-OS04-016-03", "K-OS04-016", "命中", "FIFO 命中时队列变化？", "不变。", "EASY"),
    ("E-OS04-016-04", "K-OS04-016", "脏页", "FIFO 淘汰 D=1 页？", "写回外存。", "EASY"),
    ("E-OS04-017-01", "K-OS04-017", "选择", "帧 [1,2,3]，future 1,2,5，淘汰谁？", "3（最远）。", "MEDIUM"),
    ("E-OS04-017-02", "K-OS04-017", "模拟", "反例串 3 帧 OPT？", "7 次。", "HARD"),
    ("E-OS04-017-03", "K-OS04-017", "性质", "OPT 可实现吗？", "不可，需未来。", "EASY"),
    ("E-OS04-017-04", "K-OS04-017", "Belady", "OPT 有 Belady 吗？", "无。", "EASY"),
    ("E-OS04-018-01", "K-OS04-018", "模拟", "串 1,2,3,4,1,2,5,1,2,3,4,5，3 帧 LRU？", "9 次。", "HARD"),
    ("E-OS04-018-02", "K-OS04-018", "模拟", "同上 4 帧 LRU？", "8 次。", "HARD"),
    ("E-OS04-018-03", "K-OS04-018", "命中", "LRU 命中如何调整？", "移到最近端。", "EASY"),
    ("E-OS04-018-04", "K-OS04-018", "实现", "LRU 最小开销结构？", "哈希+双向链表。", "MEDIUM"),
    ("E-OS04-019-01", "K-OS04-019", "选择", "指针页 A=1，缺页怎么办？", "清零，指针后移。", "EASY"),
    ("E-OS04-019-02", "K-OS04-019", "选择", "指针页 A=0，缺页怎么办？", "淘汰。", "EASY"),
    ("E-OS04-019-03", "K-OS04-019", "扫描", "所有 A=1，最坏扫描？", "2n。", "MEDIUM"),
    ("E-OS04-019-04", "K-OS04-019", "改进", "改进 Clock 优先淘汰？", "(A=0,D=0)。", "MEDIUM"),
    ("E-OS04-020-01", "K-OS04-020", "反例", "反例串 3 帧/4 帧 FIFO 缺页？", "9/10，异常。", "HARD"),
    ("E-OS04-020-02", "K-OS04-020", "栈式", "栈式算法定义？", "F_m⊆F_{m+1}。", "MEDIUM"),
    ("E-OS04-020-03", "K-OS04-020", "算法", "哪些算法无 Belady？", "LRU、OPT。", "EASY"),
    ("E-OS04-020-04", "K-OS04-020", "启示", "Belady 对页框分配？", "不能盲目加帧，算法要匹配。", "MEDIUM"),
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
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W04d-408-OS04", "items": items})


TERMS = []
data = [
    ("页面置换", "Page replacement", "K-OS04-016", "选牺牲页换出。"),
    ("置换算法", "Replacement algorithm", "K-OS04-016", "决定淘汰谁。"),
    ("FIFO", "First-In First-Out", "K-OS04-016", "淘汰最早进入页。"),
    ("队列", "Queue", "K-OS04-016", "FIFO 的实现结构。"),
    ("队头", "Queue head", "K-OS04-016", "最早进入页。"),
    ("队尾", "Queue tail", "K-OS04-016", "最新进入页。"),
    ("局部置换", "Local replacement", "K-OS04-016", "只在本进程选页。"),
    ("全局置换", "Global replacement", "K-OS04-016", "可在所有进程选页。"),
    ("最佳置换", "OPT", "K-OS04-017", "淘汰未来最远页。"),
    ("未来串", "Future string", "K-OS04-017", "当前位置之后的访问序列。"),
    ("理论最优", "Theoretical optimum", "K-OS04-017", "缺页最少。"),
    ("不可实现", "Unimplementable", "K-OS04-017", "需预知未来。"),
    ("上界", "Upper bound", "K-OS04-017", "实际算法不超过 OPT。"),
    ("MIN", "MIN", "K-OS04-017", "OPT 别名。"),
    ("最近最久未使用", "LRU", "K-OS04-018", "淘汰过去最久未用页。"),
    ("最近使用端", "MRU end", "K-OS04-018", "链表头。"),
    ("最久未用端", "LRU end", "K-OS04-018", "链表尾。"),
    ("栈式算法", "Stack algorithm", "K-OS04-018", "驻留集包含。"),
    ("LRU 栈", "LRU stack", "K-OS04-018", "按最近使用排序。"),
    ("访问时间戳", "Timestamp", "K-OS04-018", "最近访问时间。"),
    ("时钟算法", "Clock", "K-OS04-019", "FIFO+访问位。"),
    ("访问位", "Access bit", "K-OS04-019", "最近是否访问。"),
    ("第二次机会", "Second chance", "K-OS04-019", "A=1 跳过。"),
    ("指针", "Clock hand", "K-OS04-019", "循环扫描位置。"),
    ("改进 Clock", "Enhanced Clock", "K-OS04-019", "同时看 A/D。"),
    ("脏位", "Dirty bit", "K-OS04-019", "是否写过。"),
    ("循环队列", "Circular queue", "K-OS04-019", "Clock 结构。"),
    ("扫描次数", "Scan count", "K-OS04-019", "检查页数。"),
    ("Belady 异常", "Belady's anomaly", "K-OS04-020", "帧多缺页多。"),
    ("驻留集", "Resident set", "K-OS04-020", "内存中的页集合。"),
    ("包含关系", "Inclusion", "K-OS04-020", "子集关系。"),
    ("单调性", "Monotonicity", "K-OS04-020", "帧多缺页不增。"),
    ("非栈式", "Non-stack", "K-OS04-020", "不满足包含。"),
    ("反例", "Counterexample", "K-OS04-020", "证明异常。"),
    ("帧数", "Frame count", "K-OS04-020", "页框数量。"),
    ("缺页次数", "Fault count", "K-OS04-020", "缺页总数。"),
    ("栈式证明", "Stack proof", "K-OS04-020", "包含推单调。"),
    ("页框分配", "Frame allocation", "K-OS04-020", "给进程分帧。"),
    ("抖动", "Thrashing", "K-OS04-020", "频繁换页。"),
    ("缺页率", "Page-fault rate", "K-OS04-020", "缺页次数/访问次数。"),
]
for i, (zh, en, kid, d) in enumerate(data, 1):
    TERMS.append((f"T-OS04-{120+i:03d}", zh, en, kid, d))


def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)


MIS = []
mdata = [
    ("K-OS04-016", "FIFO 命中移动队列", "混淆 LRU", "命中不移动"),
    ("K-OS04-016", "FIFO 淘汰队尾", "方向反", "淘汰队头"),
    ("K-OS04-016", "FIFO 无 Belady", "错误", "有"),
    ("K-OS04-016", "置换=缺页", "混淆阶段", "置换是缺页一步"),
    ("K-OS04-016", "脏页不写回", "丢数据", "写回"),
    ("K-OS04-016", "全局/局部混淆", "范围", "区分"),
    ("K-OS04-016", "缺页率百分比", "单位", "小数"),
    ("K-OS04-017", "OPT 看过去", "混淆 LRU", "看未来"),
    ("K-OS04-017", "选最近", "方向反", "选最远"),
    ("K-OS04-017", "OPT 可实现", "错误", "不可"),
    ("K-OS04-017", "OPT 有 Belady", "错误", "无"),
    ("K-OS04-017", "当前页算 future", "起点错", "下一个"),
    ("K-OS04-017", "∞ 不优先", "排序错", "优先"),
    ("K-OS04-017", "多 ∞ 影响次数", "误解", "不影响"),
    ("K-OS04-018", "LRU 命中不调整", "混淆 FIFO", "调整"),
    ("K-OS04-018", "淘汰最近", "方向反", "淘汰最久"),
    ("K-OS04-018", "LRU 有 Belady", "错误", "无"),
    ("K-OS04-018", "LRU=OPT", "错误", "近似"),
    ("K-OS04-018", "链表方向反", "实现", "头近尾久"),
    ("K-OS04-018", "计数器选最大", "方向反", "最小"),
    ("K-OS04-018", "LRU 无开销", "忽略", "有开销"),
    ("K-OS04-019", "A=1 直接淘汰", "方向反", "清零跳过"),
    ("K-OS04-019", "A=0 跳过", "方向反", "淘汰"),
    ("K-OS04-019", "指针不后移", "实现", "后移"),
    ("K-OS04-019", "新页 A=0", "错误", "置 1"),
    ("K-OS04-019", "Clock=LRU", "错误", "近似"),
    ("K-OS04-019", "改进只看 A", "漏 D", "看 A/D"),
    ("K-OS04-019", "最坏 n 次", "低估", "2n"),
    ("K-OS04-020", "所有算法有 Belady", "错误", "LRU/OPT 无"),
    ("K-OS04-020", "帧多一定好", "错误", "FIFO 可能异常"),
    ("K-OS04-020", "3 帧 10/4 帧 9", "数字错", "9/10"),
    ("K-OS04-020", "包含方向反", "定义", "m⊆m+1"),
    ("K-OS04-020", "Belady=抖动", "混淆", "不同"),
    ("K-OS04-020", "Clock 必无", "不严格", "不讨论"),
    ("K-OS04-020", "异常=所有串", "绝对化", "特定串"),
]
for i, (kid, mis, reason, corr) in enumerate(mdata, 1):
    MIS.append((f"M-OS04-{i:03d}", kid, mis, reason, corr))


def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])


def build_cards():
    prompts = {
        "K-OS04-016": ["FIFO 淘汰谁？", "命中移动吗？", "Belady 是什么？", "反例数字？", "局部/全局？", "脏页？"],
        "K-OS04-017": ["OPT 淘汰谁？", "需要什么信息？", "可实现吗？", "有 Belady 吗？", "为什么最优？", "性能比？"],
        "K-OS04-018": ["LRU 淘汰谁？", "命中如何？", "栈式性质？", "实现结构？", "有 Belady 吗？", "与 OPT 关系？"],
        "K-OS04-019": ["Clock 是什么？", "A=1 怎么办？", "A=0 怎么办？", "最坏扫描？", "改进看什么？", "新页 A？"],
        "K-OS04-020": ["Belady 定义？", "反例数字？", "栈式定义？", "哪些算法无？", "FIFO 为什么有？", "启示？"],
    }
    answers = {
        "K-OS04-016": ["队头最早进入页。", "不移动。", "帧多缺页多。", "3帧9、4帧10。", "局部只本进程，全局可跨进程。", "D=1 写回。"],
        "K-OS04-017": ["未来最远/不再用。", "完整未来串。", "不可。", "无。", "交换论证。", "实际/OPT 缺页比。"],
        "K-OS04-018": ["过去最久未用。", "移到最近端。", "F_m⊆F_{m+1}。", "哈希+双向链表。", "无。", "LRU 近似 OPT。"],
        "K-OS04-019": ["FIFO+访问位。", "清零、指针后移。", "淘汰。", "2n。", "A 和 D。", "置 1。"],
        "K-OS04-020": ["帧多缺页多。", "3帧9、4帧10。", "F_m⊆F_{m+1}。", "LRU、OPT。", "非栈式。", "不能盲目加帧。"],
    }
    rows, n = [], 0
    for kid in KIDS:
        for i, q in enumerate(prompts[kid]):
            n += 1
            rows.append({"card_id": f"FC-OS04-{30+n:03d}", "knowledge_id": kid, "front": q, "back": answers[kid][i], "tags": ["OS04", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W04d-408-OS04", "formulas": FORMULAS})
    build_examples()
    build_terms()
    build_mis()
    build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 30)


if __name__ == "__main__":
    main()
