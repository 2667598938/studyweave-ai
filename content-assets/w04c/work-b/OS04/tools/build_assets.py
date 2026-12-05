# -*- coding: utf-8 -*-
"""W04c 辅助资产：OS04 011–015 TLB、分段、段页式、请求分页、缺页。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-011", "K-OS04-012", "K-OS04-013", "K-OS04-014", "K-OS04-015"]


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
    formula("F-OS04-011", "K-OS04-011", "TLB 有效访问时间", r"EAT=h(t_{TLB}+t_{mem})+(1-h)(t_{TLB}+L t_{mem}+t_{mem})",
            [("h", "命中率", "比例"), ("L", "页表级数", "整数"), ("t_TLB", "TLB 时间", "ns"), ("t_mem", "内存时间", "ns")],
            "一级/多级页表；忽略 Cache。", "命中/缺失按概率加权。", ["E-OS04-011-01"]),
    formula("F-OS04-011b", "K-OS04-011", "TLB 覆盖范围", r"C=N_{TLB}\cdot2^d",
            [("N_TLB", "TLB 项数", "项"), ("d", "页内偏移位数", "位")],
            "全相联；每项覆盖一页。", "项数×页大小。", ["E-OS04-011-02"]),
    formula("F-OS04-011c", "K-OS04-011", "缺失代价", r"T_{miss}=L t_{mem}+t_{mem}",
            [("L", "级数", "整数"), ("t_mem", "内存时间", "ns")],
            "无 TLB 命中。", "L 次查表+1 次数据。", ["E-OS04-011-03"]),
    formula("F-OS04-012", "K-OS04-012", "分段物理地址", r"PA=base(S)+d",
            [("base", "段基址", "字节"), ("d", "段内偏移", "字节")],
            "0≤d<len(S)。", "基址加偏移。", ["E-OS04-012-01"]),
    formula("F-OS04-012b", "K-OS04-012", "段表项地址", r"A_{STE}=STBR+S\cdot e",
            [("STBR", "段表基址", "地址"), ("S", "段号", "整数"), ("e", "段表项大小", "字节")],
            "段表连续。", "数组索引。", ["E-OS04-012-02"]),
    formula("F-OS04-012c", "K-OS04-012", "段式外部碎片", r"F_{ext}=\sum_k free_k-\max_k free_k",
            [("free_k", "空闲块", "KB")],
            "段大小不等。", "总量减最大块。", ["E-OS04-012-03"]),
    formula("F-OS04-013", "K-OS04-013", "段页式地址拆分", r"LA=S\cdot2^{p+d}+P\cdot2^d+d",
            [("S", "段号", "整数"), ("P", "段内页号", "整数"), ("d", "页内偏移", "整数")],
            "段号 s 位、页号 p 位、偏移 d 位。", "三维拼接。", ["E-OS04-013-01"]),
    formula("F-OS04-013b", "K-OS04-013", "段页式物理地址", r"PA=PFN\cdot2^d+d",
            [("PFN", "页框号", "整数"), ("d", "偏移", "字节")],
            "页表项给出 PFN。", "只换页框，偏移不变。", ["E-OS04-013-02"]),
    formula("F-OS04-013c", "K-OS04-013", "段页式访存次数", r"N=2+1=3\ \text{（无 TLB）}",
            [("2", "段表+页表", "次"), ("1", "数据", "次")],
            "段内页表一级。", "两次查表加一次数据。", ["E-OS04-013-03"]),
    formula("F-OS04-014", "K-OS04-014", "请求分页 EAT", r"EAT=(1-p)t_{hit}+p t_{fault}",
            [("p", "缺页率", "比例"), ("t_hit", "命中时间", "ns"), ("t_fault", "缺页时间", "ms")],
            "命中/缺页两态。", "加权平均。", ["E-OS04-014-01"]),
    formula("F-OS04-014b", "K-OS04-014", "缺页率", r"p=N_{fault}/N_{access}",
            [("N_fault", "缺页次数", "次"), ("N_access", "访问次数", "次")],
            "统计区间一致。", "次数比。", ["E-OS04-014-02"]),
    formula("F-OS04-014c", "K-OS04-014", "缺页处理时间", r"t_{fault}=t_{trap}+t_{check}+t_{frame}+t_{io}+t_{update}+t_{return}",
            [("t_io", "I/O 时间", "ms"), ("其他", "处理开销", "μs")],
            "含置换/写回。", "各阶段相加。", ["E-OS04-014-03"]),
    formula("F-OS04-015", "K-OS04-015", "缺页开销占比", r"\eta=\frac{p t_{fault}}{EAT}",
            [("p", "缺页率", "比例"), ("t_fault", "缺页时间", "ms")],
            "EAT 已算。", "缺页贡献/EAT。", ["E-OS04-015-01"]),
    formula("F-OS04-015b", "K-OS04-015", "有效访问时间", r"EAT=(1-p)t_{hit}+p t_{fault}",
            [("p", "缺页率", "比例"), ("t_hit", "命中", "ns"), ("t_fault", "缺页", "ms")],
            "同 014。", "加权。", ["E-OS04-015-02"]),
    formula("F-OS04-015c", "K-OS04-015", "缺页次数上界", r"N_{fault}\le N_{access}",
            [("N_fault", "缺页次数", "次"), ("N_access", "访问次数", "次")],
            "每次访问至多一次缺页。", "显然。", ["E-OS04-015-03"]),
]

EXAMPLES = [
    ("E-OS04-011-01", "K-OS04-011", "EAT", "TLB 5ns，内存 100ns，命中 80%，一级页表，EAT？", "0.8×105+0.2×205=125ns。", "EASY"),
    ("E-OS04-011-02", "K-OS04-011", "两级", "同上两级页表，EAT？", "0.8×105+0.2×305=145ns。", "MEDIUM"),
    ("E-OS04-011-03", "K-OS04-011", "权限", "TLB 命中但只读页写，会访问内存吗？", "不会，保护异常。", "MEDIUM"),
    ("E-OS04-011-04", "K-OS04-011", "覆盖", "64 项 TLB，4KiB 页，覆盖多少？", "256KiB。", "EASY"),
    ("E-OS04-012-01", "K-OS04-012", "翻译", "段 0 基址 1000 长 500，逻辑(0,120)？", "1120。", "EASY"),
    ("E-OS04-012-02", "K-OS04-012", "越界", "段 1 基址 3000 长 200，逻辑(1,250)？", "越界异常。", "EASY"),
    ("E-OS04-012-03", "K-OS04-012", "碎片", "段式主要什么碎片？", "外部碎片。", "MEDIUM"),
    ("E-OS04-012-04", "K-OS04-012", "二维", "分段地址为什么是二维？", "段号+段内偏移。", "MEDIUM"),
    ("E-OS04-013-01", "K-OS04-013", "拆分", "32 位、段 8/页 10/偏移 14，页大小？", "16KiB。", "MEDIUM"),
    ("E-OS04-013-02", "K-OS04-013", "翻译", "段表段长 5000、页表基址 8000、页 4KiB，LA(2,1,100)？", "偏移 4196，查页表得 PFN，拼 PA。", "HARD"),
    ("E-OS04-013-03", "K-OS04-013", "访存", "段页式无 TLB 访存几次？", "3 次。", "EASY"),
    ("E-OS04-013-04", "K-OS04-013", "越界", "LA(2,1,4200)，段长 5000？", "偏移 8296≥5000，越界。", "MEDIUM"),
    ("E-OS04-014-01", "K-OS04-014", "EAT", "缺页率 0.002，命中 100ns，缺页 8ms？", "约 16.1μs。", "MEDIUM"),
    ("E-OS04-014-02", "K-OS04-014", "流程", "缺页处理最后一步？", "恢复现场，重新执行指令。", "EASY"),
    ("E-OS04-014-03", "K-OS04-014", "脏页", "牺牲页 D=1 要做什么？", "写回外存。", "EASY"),
    ("E-OS04-014-04", "K-OS04-014", "TLB", "TLB 命中会缺页吗？", "不会，只缓存有效翻译。", "MEDIUM"),
    ("E-OS04-015-01", "K-OS04-015", "合法", "VMA 含地址、PTE P=0、读，如何处理？", "合法缺页，装入后重执行。", "EASY"),
    ("E-OS04-015-02", "K-OS04-015", "保护", "PTE P=1,W=0，用户写？", "保护异常；若写时复制则复制。", "MEDIUM"),
    ("E-OS04-015-03", "K-OS04-015", "非法", "地址不在 VMA，缺页？", "SIGSEGV，不装入。", "EASY"),
    ("E-OS04-015-04", "K-OS04-015", "页表页", "多级页表中间级 P=0？", "先装页表页，再重试。", "HARD"),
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
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W04c-408-OS04", "items": items})


TERMS = []
data = [
    ("快表", "TLB", "K-OS04-011", "缓存页表项的相联存储器。"),
    ("TLB 命中", "TLB hit", "K-OS04-011", "VPN 在 TLB 中，直接得 PFN。"),
    ("TLB 缺失", "TLB miss", "K-OS04-011", "需查页表并填 TLB。"),
    ("ASID", "Address Space ID", "K-OS04-011", "TLB 项的地址空间标识。"),
    ("TLB 刷新", "TLB flush", "K-OS04-011", "使旧翻译失效。"),
    ("有效访问时间", "EAT", "K-OS04-011", "含命中率的平均访存时间。"),
    ("相联存储器", "Associative memory", "K-OS04-011", "并行比较的存储器。"),
    ("全局位", "Global bit", "K-OS04-011", "内核页不随 ASID 失效。"),
    ("段", "Segment", "K-OS04-012", "按逻辑划分的地址空间单位。"),
    ("段表", "Segment table", "K-OS04-012", "段基址/段长/权限表。"),
    ("段号", "Segment number", "K-OS04-012", "逻辑地址高位。"),
    ("段内偏移", "Segment offset", "K-OS04-012", "相对段基址的位移。"),
    ("段长", "Segment length", "K-OS04-012", "段的字节长度。"),
    ("外部碎片", "External fragmentation", "K-OS04-012", "段间空闲分散。"),
    ("分段共享", "Segment sharing", "K-OS04-012", "多进程指向同一段。"),
    ("段表基址寄存器", "STBR", "K-OS04-012", "指向当前段表。"),
    ("段页式", "Segmented paging", "K-OS04-013", "先分段、段内分页。"),
    ("段内页号", "Page number in segment", "K-OS04-013", "段内页索引。"),
    ("页表基址", "Page-table base", "K-OS04-013", "段表项指向的页表地址。"),
    ("三维地址", "Three-dimensional address", "K-OS04-013", "段号/页号/偏移。"),
    ("段长检查", "Segment bound check", "K-OS04-013", "偏移小于段长。"),
    ("双重保护", "Dual protection", "K-OS04-013", "段级+页级权限。"),
    ("请求分页", "Demand paging", "K-OS04-014", "按需装入页。"),
    ("缺页", "Page fault", "K-OS04-014", "PTE P=0 触发异常。"),
    ("按需装入", "Demand loading", "K-OS04-014", "访问时才装入。"),
    ("预调页", "Prefetching", "K-OS04-014", "预先装入相邻页。"),
    ("写时复制", "Copy-on-write", "K-OS04-014", "写时才复制页。"),
    ("页面置换", "Page replacement", "K-OS04-014", "选牺牲页换出。"),
    ("存在位", "Present bit", "K-OS04-014", "页是否在内存。"),
    ("脏位", "Dirty bit", "K-OS04-014", "页是否被写过。"),
    ("缺页异常", "Page-fault exception", "K-OS04-015", "P=0 的同步异常。"),
    ("缺页地址", "Fault address", "K-OS04-015", "触发缺页的 VA。"),
    ("合法缺页", "Valid page fault", "K-OS04-015", "VMA 内、可修复。"),
    ("非法缺页", "Invalid page fault", "K-OS04-015", "越界/权限不符。"),
    ("缺页处理程序", "Page-fault handler", "K-OS04-015", "内核处理代码。"),
    ("错误码", "Error code", "K-OS04-015", "P/W/U/I 位。"),
    ("VMA", "Virtual memory area", "K-OS04-015", "进程地址区间描述。"),
    ("页表页缺失", "Page-table page fault", "K-OS04-015", "中间级 P=0。"),
    ("栈增长", "Stack growth", "K-OS04-015", "缺页扩展栈 VMA。"),
    ("缺页率", "Page-fault rate", "K-OS04-015", "缺页次数与访问次数之比。"),
]
for i, (zh, en, kid, d) in enumerate(data, 1):
    TERMS.append((f"T-OS04-{80+i:03d}", zh, en, kid, d))


def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)


MIS = []
mdata = [
    ("K-OS04-011", "TLB 存数据", "混淆 TLB/Cache", "TLB 存页表项"),
    ("K-OS04-011", "TLB 命中不查权限", "忽略权限", "仍要检查"),
    ("K-OS04-011", "TLB 缺失=缺页", "混淆缓存/存在", "缺失可能页表有效"),
    ("K-OS04-011", "缺失只查一次页表", "忽略多级", "多级 L 次"),
    ("K-OS04-011", "EAT 只算命中", "忽略缺失", "加权"),
    ("K-OS04-011", "切换进程不刷新", "忽略 ASID", "串进程"),
    ("K-OS04-011", "TLB 越大越好", "忽略成本", "权衡"),
    ("K-OS04-012", "段号当页号", "混淆表", "段号查段表"),
    ("K-OS04-012", "不查段长", "忽略越界", "d<len"),
    ("K-OS04-012", "分段无碎片", "忽略外部", "有外部碎片"),
    ("K-OS04-012", "分段地址一维", "忽略二维", "段号+偏移"),
    ("K-OS04-012", "段表项只有基址", "忽略字段", "还有段长/权限"),
    ("K-OS04-012", "共享段复制", "混淆映射", "同一物理段"),
    ("K-OS04-012", "分段一定优于分页", "绝对化", "各有场景"),
    ("K-OS04-013", "段页式=多级页表", "混淆结构", "段表+页表"),
    ("K-OS04-013", "段表项存段基址", "忽略分页", "存页表基址"),
    ("K-OS04-013", "忘记段长检查", "只查页表", "先查段长"),
    ("K-OS04-013", "访存 2 次", "漏段表", "3 次"),
    ("K-OS04-013", "段页式无碎片", "忽略最后一页", "有内部碎片"),
    ("K-OS04-013", "TLB 标签不含段号", "混淆段", "需含段号"),
    ("K-OS04-013", "地址二维", "漏页号", "三维"),
    ("K-OS04-014", "缺页=缺段", "混淆粒度", "页 vs 段"),
    ("K-OS04-014", "缺页后下一条", "忽略重执行", "重执行"),
    ("K-OS04-014", "脏页不写回", "丢数据", "写回"),
    ("K-OS04-014", "TLB 命中还查表", "忽略命中", "直接得 PFN"),
    ("K-OS04-014", "缺页率百分比", "单位", "转小数"),
    ("K-OS04-014", "置换=缺页", "混淆阶段", "置换是缺页一步"),
    ("K-OS04-014", "非法地址也装入", "忽略 VMA", "发信号"),
    ("K-OS04-015", "所有缺页可修复", "忽略非法", "非法发信号"),
    ("K-OS04-015", "缺页=段错误", "混淆", "合法可修复"),
    ("K-OS04-015", "写只读=缺页", "忽略 P=1", "保护异常"),
    ("K-OS04-015", "缺页后下一条", "忽略重执行", "重执行"),
    ("K-OS04-015", "多级只装数据页", "忽略页表页", "先装页表页"),
    ("K-OS04-015", "缺页不刷新 TLB", "旧项", "刷新"),
    ("K-OS04-015", "缺页率用百分比", "单位", "小数"),
]
for i, (kid, mis, reason, corr) in enumerate(mdata, 1):
    MIS.append((f"M-OS04-{i:03d}", kid, mis, reason, corr))


def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])


def build_cards():
    prompts = {
        "K-OS04-011": ["TLB 存什么？", "命中还查页表？", "缺失代价？", "EAT 怎么算？", "ASID 作用？", "TLB 与 Cache 区别？"],
        "K-OS04-012": ["分段地址几维？", "段表项字段？", "段式什么碎片？", "越界检查？", "共享怎么实现？", "分段 vs 分页？"],
        "K-OS04-013": ["段页式结构？", "地址几维？", "段表项存什么？", "访存几次？", "为什么无外部碎片？", "与多级页表区别？"],
        "K-OS04-014": ["请求分页是什么？", "页表项扩展？", "缺页流程？", "脏页怎么办？", "写时复制？", "缺页率公式？"],
        "K-OS04-015": ["缺页是什么异常？", "合法缺页条件？", "非法缺页？", "写时复制走哪？", "页表页缺失？", "处理后做什么？"],
    }
    answers = {
        "K-OS04-011": ["页表项副本（VPN→PFN）。", "不查，直接用 PFN。", "L 次查表+1 次数据。", "命中/缺失加权。", "区分进程翻译。", "TLB 缓存翻译，Cache 缓存数据。"],
        "K-OS04-012": ["二维，段号+偏移。", "基址/段长/权限。", "外部碎片。", "段号越界、偏移≥段长。", "段表项指向同一物理段。", "逻辑可变长 vs 物理固定长。"],
        "K-OS04-013": ["先分段、段内分页。", "三维，段号/页号/偏移。", "段长+页表基址。", "无 TLB 3 次。", "页可分散。", "段页式有段表/段长；多级页表没有。"],
        "K-OS04-014": ["按需装入页。", "加 P/A/D/外存地址。", "陷入→检查→装页→更新→重执行。", "脏则写回。", "写时复制页。", "p=Nfault/Naccess。"],
        "K-OS04-015": ["P=0 的同步异常。", "VMA 内、权限匹配、可装入。", "越界/权限不符→信号。", "保护异常分支。", "先装页表页。", "刷新 TLB、重执行。"],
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
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W04c-408-OS04", "formulas": FORMULAS})
    build_examples()
    build_terms()
    build_mis()
    build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 30)


if __name__ == "__main__":
    main()
