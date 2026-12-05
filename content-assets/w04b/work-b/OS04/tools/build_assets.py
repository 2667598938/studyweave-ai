# -*- coding: utf-8 -*-
"""W04b 辅助资产：OS04 006–010 最佳适应、碎片、分页、页表、多级页表。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-006", "K-OS04-007", "K-OS04-008", "K-OS04-009", "K-OS04-010"]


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
    formula("F-OS04-006", "K-OS04-006", "最佳适应选择", r"h^*=\arg\min_{h.len\ge need} h.len",
            [("h.len", "空闲区长度", "KB"), ("need", "请求", "KB"), ("h*", "选中块", "空闲区")],
            "遍历所有可行块。", "选长度最小（剩余最小）的块。", ["E-OS04-006-01"]),
    formula("F-OS04-006b", "K-OS04-006", "剩余块", r"r=h^*.len-need,\quad r\ge threshold\Rightarrow 分裂",
            [("r", "剩余", "KB"), ("threshold", "阈值", "KB")],
            "剩余达到阈值才分裂。", "否则整块分配，剩余成内部碎片。", ["E-OS04-006-02"]),
    formula("F-OS04-006c", "K-OS04-006", "查找次数", r"C_{scan}=|H|\ \text{（地址表）}",
            [("H", "空闲区集合", "集合")],
            "地址表无大小序。", "必须全扫，O(n)。", ["E-OS04-006-03"]),
    formula("F-OS04-007", "K-OS04-007", "内部碎片", r"F_{int}=\sum_i(alloc_i-need_i)",
            [("alloc_i", "分配量", "KB"), ("need_i", "需求", "KB")],
            "分配单元内剩余不可用。", "求和即总浪费。", ["E-OS04-007-01"]),
    formula("F-OS04-007b", "K-OS04-007", "外部碎片", r"F_{ext}=\sum_k free_k-\max_k free_k",
            [("free_k", "空闲块", "KB")],
            "空闲块分散。", "总量减最大块，表示被碎片占住部分。", ["E-OS04-007-02"]),
    formula("F-OS04-007c", "K-OS04-007", "紧凑代价", r"C_{compact}=\sum_i size_i\cdot d_i",
            [("size_i", "进程大小", "KB"), ("d_i", "移动距离", "KB")],
            "动态重定位。", "拷贝量与大小/距离成正比。", ["E-OS04-007-03"]),
    formula("F-OS04-008", "K-OS04-008", "地址拆分", r"VPN=LA\gg d,\quad offset=LA\ \&\ (2^d-1)",
            [("d", "偏移位数", "位"), ("VPN", "页号", "整数"), ("offset", "偏移", "字节")],
            "页大小 2^d。", "低位偏移、高位页号。", ["E-OS04-008-01"]),
    formula("F-OS04-008b", "K-OS04-008", "地址拼接", r"PA=PFN\cdot2^d+offset",
            [("PFN", "页框号", "整数"), ("offset", "偏移", "字节")],
            "页框同大小。", "翻译只换页号，偏移不变。", ["E-OS04-008-02"]),
    formula("F-OS04-008c", "K-OS04-008", "单级页表大小", r"S_{PT}=2^{n-d}\cdot e",
            [("n", "地址位数", "位"), ("d", "偏移位数", "位"), ("e", "PTE 大小", "字节")],
            "单级连续页表。", "页数×每项大小。", ["E-OS04-008-03"]),
    formula("F-OS04-009", "K-OS04-009", "页表项地址", r"A_{PTE}=PTBR+VPN\cdot e",
            [("PTBR", "页表基址", "地址"), ("VPN", "页号", "整数"), ("e", "PTE 大小", "字节")],
            "页表连续存放。", "数组索引：基址+页号×项大小。", ["E-OS04-009-01"]),
    formula("F-OS04-009b", "K-OS04-009", "页表大小", r"S_{PT}=2^{n-d}\cdot e",
            [("n", "地址位数", "位"), ("d", "偏移位数", "位"), ("e", "PTE 大小", "字节")],
            "单级页表。", "页数×项大小。", ["E-OS04-009-02"]),
    formula("F-OS04-009c", "K-OS04-009", "有效映射", r"Map(VPN)=PFN\iff PTE.V=1\land perm\ \text{匹配}",
            [("PTE.V", "有效位", "布尔"), ("perm", "权限", "布尔")],
            "查表后检查。", "V=1 且权限允许才算有效可访问。", ["E-OS04-009-03"]),
    formula("F-OS04-010", "K-OS04-010", "多级地址拆分", r"LA=\sum_j idx_j\cdot2^{shift_j}+offset",
            [("idx_j", "第 j 级索引", "整数"), ("shift_j", "第 j 级移位量", "位")],
            "各级索引位数+偏移位数=地址位数。", "按级从高到低拆。", ["E-OS04-010-01"]),
    formula("F-OS04-010b", "K-OS04-010", "页表页大小", r"S_{level}=2^{b}\cdot e",
            [("b", "该级索引位数", "位"), ("e", "PTE 大小", "字节")],
            "每级页表页通常等于页大小。", "2^b 项×e 字节。", ["E-OS04-010-02"]),
    formula("F-OS04-010c", "K-OS04-010", "多级查找次数", r"N_{access}=L\ \text{（无 TLB）}",
            [("L", "级数", "整数")],
            "无 TLB；每级一次内存访问。", "TLB 命中可降为 0 次额外访问。", ["E-OS04-010-03"]),
]

EXAMPLES = [
    ("E-OS04-006-01", "K-OS04-006", "选择", "空闲 [0,100],[200,50],[300,80]，请求 60，最佳适应选谁？", "[300,80]，剩余 20。", "EASY"),
    ("E-OS04-006-02", "K-OS04-006", "请求45", "同上请求 45，选谁？", "[200,50]，剩余 5（小于阈值则整块）。", "MEDIUM"),
    ("E-OS04-006-03", "K-OS04-006", "对比", "空闲 [0,30],[100,100],[200,60]，请求 40，最佳/首次各选谁？", "最佳 [200,60]；首次 [100,100]。", "HARD"),
    ("E-OS04-006-04", "K-OS04-006", "碎片", "最佳适应为何产生小碎片？", "每次选最贴近块，剩余常小于后续请求，累积成小洞。", "MEDIUM"),
    ("E-OS04-007-01", "K-OS04-007", "内部", "固定分区 200/300/500，需求 180/250/480，内部碎片？", "20+50+20=90 KB。", "EASY"),
    ("E-OS04-007-02", "K-OS04-007", "外部", "空闲 [0,30],[50,30],[100,40]，总空闲/最大块/外部碎片？", "100/40/60；请求 90 不能分配。", "MEDIUM"),
    ("E-OS04-007-03", "K-OS04-007", "分页", "页 4 KiB，进程 10 KB，内部碎片？", "最后一页用 2 KB，浪费 2 KB。", "EASY"),
    ("E-OS04-007-04", "K-OS04-007", "紧凑", "紧凑需要什么条件？", "动态重定位、暂停、更新基址/页表、DMA 安全。", "MEDIUM"),
    ("E-OS04-008-01", "K-OS04-008", "拆分", "页 4 KiB，LA=0x12345，VPN/offset？", "VPN=0x12，offset=0x345。", "EASY"),
    ("E-OS04-008-02", "K-OS04-008", "拼接", "PFN=0x10，offset=0x345，PA？", "0x10345。", "EASY"),
    ("E-OS04-008-03", "K-OS04-008", "页表", "32 位、4 KiB 页、4 B PTE，单级页表多大？", "2^20 项，4 MiB。", "MEDIUM"),
    ("E-OS04-008-04", "K-OS04-008", "碎片", "分页有外部碎片吗？", "没有；只有最后一页内部碎片。", "MEDIUM"),
    ("E-OS04-009-01", "K-OS04-009", "PTE地址", "PTBR=0x1000，VPN=0x20，e=4，PTE 地址？", "0x1080。", "EASY"),
    ("E-OS04-009-02", "K-OS04-009", "权限", "PTE V=1,W=0,U=1，用户写会怎样？", "保护异常，只读页不允许写。", "MEDIUM"),
    ("E-OS04-009-03", "K-OS04-009", "独立", "为什么每进程独立页表？", "同一 VPN 可映射不同 PFN，权限独立，切换 PTBR。", "MEDIUM"),
    ("E-OS04-009-04", "K-OS04-009", "页表页", "页表页由谁分配？", "OS；xv6 walk(alloc=1) 调 kalloc()。", "HARD"),
    ("E-OS04-010-01", "K-OS04-010", "拆分", "32 位、4 KiB 页、两级 10+10+12，LA=0x00456789 各级索引？", "一级 0x001，二级 0x456，偏移 0x789。", "MEDIUM"),
    ("E-OS04-010-02", "K-OS04-010", "空间", "同上，单级 4 MiB；只用两个 4 KiB 页，两级最少几页？", "1 个页目录+1/2 个二级页表页，约 8–12 KiB。", "HARD"),
    ("E-OS04-010-03", "K-OS04-010", "Sv39", "Sv39 的 9+9+9+12 各是什么？", "三级索引各 9 位，页内偏移 12 位。", "EASY"),
    ("E-OS04-010-04", "K-OS04-010", "TLB", "TLB 命中时多级查找几次内存？", "0 次额外访问，直接得 PFN。", "MEDIUM"),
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
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W04b-408-OS04", "items": items})


TERMS = []
data = [
    ("最佳适应", "Best Fit", "K-OS04-006", "选长度最小的足够空闲区。"),
    ("剩余块", "Remainder", "K-OS04-006", "分配后剩下的空闲部分。"),
    ("小碎片", "Tiny fragment", "K-OS04-006", "最佳适应产生的极小空闲块。"),
    ("全扫查找", "Full scan", "K-OS04-006", "地址表需遍历全部块。"),
    ("分裂阈值", "Split threshold", "K-OS04-006", "剩余小于该值不分裂。"),
    ("最坏适应", "Worst Fit", "K-OS04-006", "选最大空闲区。"),
    ("大小有序表", "Size-ordered list", "K-OS04-006", "按长度排序的空闲表。"),
    ("局部最优", "Local optimum", "K-OS04-006", "本次剩余最小，非全局最优。"),
    ("内部碎片", "Internal fragmentation", "K-OS04-007", "分配单元内浪费。"),
    ("外部碎片", "External fragmentation", "K-OS04-007", "空闲块分散、最大块不够。"),
    ("紧凑", "Compaction", "K-OS04-007", "移动进程合并空闲区。"),
    ("碎片率", "Fragmentation rate", "K-OS04-007", "空闲中不可用比例。"),
    ("伙伴系统", "Buddy system", "K-OS04-007", "按 2 的幂分配/合并。"),
    ("最大可分配块", "Largest free block", "K-OS04-007", "决定大请求能否满足。"),
    ("内存不足", "Out of memory", "K-OS04-007", "总空闲小于请求。"),
    ("形状问题", "Shape problem", "K-OS04-007", "总空闲够但最大块不够。"),
    ("页", "Page", "K-OS04-008", "逻辑地址固定大小单元。"),
    ("页框", "Page frame", "K-OS04-008", "物理内存固定大小单元。"),
    ("页表", "Page table", "K-OS04-008", "VPN 到 PFN 的映射表。"),
    ("页表项", "PTE", "K-OS04-008", "页表中的一项。"),
    ("页号", "VPN", "K-OS04-008", "逻辑地址高位。"),
    ("页内偏移", "Offset", "K-OS04-008", "逻辑地址低位。"),
    ("页框号", "PFN", "K-OS04-008", "物理页编号。"),
    ("内部碎片", "Internal fragmentation", "K-OS04-008", "最后一页不满的浪费。"),
    ("页表基址寄存器", "PTBR", "K-OS04-009", "指向当前页表。"),
    ("有效位", "Valid bit", "K-OS04-009", "PTE 是否存在映射。"),
    ("权限位", "Permission bits", "K-OS04-009", "R/W/X/U 等。"),
    ("访问位", "Accessed bit", "K-OS04-009", "页是否被访问。"),
    ("脏位", "Dirty bit", "K-OS04-009", "页是否被写过。"),
    ("页表页", "Page-table page", "K-OS04-009", "存放 PTE 的物理页。"),
    ("反置页表", "Inverted page table", "K-OS04-009", "按物理页框建表。"),
    ("页表共享", "Page-table sharing", "K-OS04-009", "内核区共享页表页。"),
    ("多级页表", "Multi-level page table", "K-OS04-010", "分级页表，按需分配。"),
    ("页目录", "Page directory", "K-OS04-010", "第一级页表。"),
    ("索引位段", "Index field", "K-OS04-010", "每级地址索引位数。"),
    ("稀疏地址空间", "Sparse address space", "K-OS04-010", "只用少数区域。"),
    ("大页", "Huge page", "K-OS04-010", "一级 PTE 映射大块。"),
    ("按需分配页表", "On-demand page table", "K-OS04-010", "用到才分配下级页表页。"),
    ("时间换空间", "Time-space tradeoff", "K-OS04-010", "多级省空间但查找慢。"),
    ("页表遍历", "Page walk", "K-OS04-010", "逐级查 PTE。"),
]
for i, (zh, en, kid, d) in enumerate(data, 1):
    TERMS.append((f"T-OS04-{40+i:03d}", zh, en, kid, d))


def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)


MIS = []
mdata = [
    ("K-OS04-006", "最佳适应选第一个足够块", "混淆首次适应", "选全局最小足够块"),
    ("K-OS04-006", "最佳适应=最优利用率", "局部最优≠全局", "只保证剩余最小"),
    ("K-OS04-006", "最佳适应不用遍历", "地址表无序", "地址表需全扫"),
    ("K-OS04-006", "最佳适应不产生碎片", "忽略小洞", "产生大量小碎片"),
    ("K-OS04-006", "最佳适应查找 O(1)", "忽略表结构", "地址表 O(n)"),
    ("K-OS04-006", "最佳适应适合所有负载", "忽略小请求", "小请求多时碎片严重"),
    ("K-OS04-006", "剩余一律分裂", "忽略阈值", "太小整块分配"),
    ("K-OS04-007", "分页有外部碎片", "混淆页/段", "分页只有内部碎片"),
    ("K-OS04-007", "固定分区有外部碎片", "混淆内外", "固定分区主要内部碎片"),
    ("K-OS04-007", "总空闲够就能分配", "忽略最大块", "需最大连续块≥请求"),
    ("K-OS04-007", "紧凑不需要重定位", "忽略移动", "需动态重定位"),
    ("K-OS04-007", "紧凑无代价", "忽略拷贝/暂停", "有拷贝、暂停、TLB 失效"),
    ("K-OS04-007", "碎片=内存不足", "混淆形状/总量", "外部碎片是形状问题"),
    ("K-OS04-007", "伙伴系统无内部碎片", "忽略取整", "最多约 50% 内部碎片"),
    ("K-OS04-008", "页号在低位", "混淆拆分", "页号在高位"),
    ("K-OS04-008", "翻译改变偏移", "忽略页大小相同", "偏移不变"),
    ("K-OS04-008", "分页有外部碎片", "混淆页/段", "分页只有内部碎片"),
    ("K-OS04-008", "页表项只有页框号", "忽略标志位", "还有 V/RW/U/X"),
    ("K-OS04-008", "单级页表很小", "忽略地址空间", "32 位可达 4 MiB"),
    ("K-OS04-008", "页表不占内存", "忽略页表页", "页表本身占页框"),
    ("K-OS04-008", "页越大越好", "忽略内部碎片", "大页内部碎片大"),
    ("K-OS04-009", "页表项只有 PFN", "忽略标志位", "还有 V/RW/X/U/A/D"),
    ("K-OS04-009", "所有进程共享一张页表", "忽略独立地址空间", "每进程独立"),
    ("K-OS04-009", "页表在磁盘", "混淆页表/交换区", "页表在物理内存"),
    ("K-OS04-009", "V=1 就一定可访问", "忽略权限", "还要权限匹配"),
    ("K-OS04-009", "页表大小=页数", "忽略项大小", "页数×每项字节"),
    ("K-OS04-009", "页表页不需要分配", "忽略页表本身", "由 kalloc 分配"),
    ("K-OS04-009", "改 PTE 不用刷新 TLB", "忽略缓存", "需刷新/ASID"),
    ("K-OS04-010", "多级页表一定省空间", "忽略页表页开销", "稀疏时省，密集时可能更多"),
    ("K-OS04-010", "多级页表查找更快", "忽略层级", "无 TLB 时更慢"),
    ("K-OS04-010", "页目录项直接存数据 PFN", "混淆级", "存下一级页表页 PFN"),
    ("K-OS04-010", "每级索引位数任意", "忽略页大小", "需满足页表页大小"),
    ("K-OS04-010", "所有进程共享页目录", "忽略独立地址空间", "每进程独立"),
    ("K-OS04-010", "多级页表不用 TLB", "忽略性能", "TLB 关键"),
    ("K-OS04-010", "大页没有内部碎片", "忽略大页粒度", "大页内部碎片大"),
]
for i, (kid, mis, reason, corr) in enumerate(mdata, 1):
    MIS.append((f"M-OS04-{i:03d}", kid, mis, reason, corr))


def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])


def build_cards():
    prompts = {
        "K-OS04-006": ["最佳适应怎么选？", "为什么有小碎片？", "地址表查找几次？", "剩余太小怎么办？", "与首次区别？", "全局最优吗？"],
        "K-OS04-007": ["内部碎片定义？", "外部碎片定义？", "总空闲够为何失败？", "紧凑条件？", "分页有外部碎片吗？", "伙伴碎片上界？"],
        "K-OS04-008": ["页/页框区别？", "地址怎么拆？", "翻译偏移变吗？", "分页什么碎片？", "单级页表多大？", "PTE 有哪些位？"],
        "K-OS04-009": ["PTBR 作用？", "PTE 地址怎么算？", "每进程独立页表？", "V=1 就可访问？", "页表页谁分配？", "页表在哪？"],
        "K-OS04-010": ["为什么多级？", "地址怎么拆？", "页目录项存什么？", "查找几次？", "一定省空间吗？", "TLB 作用？"],
    }
    answers = {
        "K-OS04-006": ["遍历选长度最小的足够块。", "每次剩余太小，累积成小洞。", "地址表全扫 O(n)。", "不分裂，整块分配。", "首次看地址，最佳看大小。", "不，只局部最优。"],
        "K-OS04-007": ["分配单元内浪费。", "空闲分散、最大块不够。", "最大连续块不够。", "动态重定位、暂停、更新映射。", "没有，只有内部碎片。", "约 50%。"],
        "K-OS04-008": ["逻辑单元/物理单元。", "高位页号，低位偏移。", "不变。", "内部碎片。", "2^(n-d)*e。", "V/RW/X/U/A/D。"],
        "K-OS04-009": ["指向当前页表。", "PTBR+VPN*e。", "同一 VPN 可映射不同 PFN。", "不一定，还要权限匹配。", "OS，xv6 kalloc。", "物理内存。"],
        "K-OS04-010": ["单级页表大且稀疏浪费。", "各级索引+偏移。", "下一级页表页 PFN。", "无 TLB 时=级数。", "不一定，密集时可能更多。", "缓存翻译，减少查表。"],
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
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W04b-408-OS04", "formulas": FORMULAS})
    build_examples()
    build_terms()
    build_mis()
    build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 30)


if __name__ == "__main__":
    main()
