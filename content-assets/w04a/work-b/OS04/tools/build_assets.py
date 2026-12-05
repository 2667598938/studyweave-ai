# -*- coding: utf-8 -*-
"""W04a 辅助资产：OS04 001–005 地址、重定位、保护、连续分配、首次适应。"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-06"
KIDS = ["K-OS04-001", "K-OS04-002", "K-OS04-003", "K-OS04-004", "K-OS04-005"]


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
    formula("F-OS04-001", "K-OS04-001", "基址翻译", r"PA=base+LA,\quad 0\le LA<limit",
            [("PA", "物理地址", "字节"), ("LA", "逻辑地址", "字节"), ("base", "基址", "字节"), ("limit", "限长", "字节")],
            "连续分配；进程占 [base,base+limit)。", "逻辑地址加基址得物理地址；限长保证不越界。", ["E-OS04-001-01"]),
    formula("F-OS04-001b", "K-OS04-001", "地址空间容量", r"|AS|=2^n\ \text{字节}",
            [("n", "逻辑地址位数", "位"), ("AS", "地址空间", "字节")],
            "按字节编址；n 位地址。", "n 位可区分 2^n 个单元，每单元 1 字节。", ["E-OS04-001-02"]),
    formula("F-OS04-001c", "K-OS04-001", "页内偏移不变", r"LA=p\cdot2^d+o,\quad PA=f\cdot2^d+o",
            [("p", "页号", "整数"), ("f", "页框号", "整数"), ("o", "页内偏移", "字节"), ("d", "偏移位数", "位")],
            "页大小 2^d；页框同大小。", "翻译只换页号，低 d 位不变。", ["E-OS04-001-03"]),
    formula("F-OS04-002", "K-OS04-002", "动态重定位", r"PA=base+LA,\quad LA<limit",
            [("PA", "物理地址", "字节"), ("base", "重定位寄存器", "字节"), ("LA", "逻辑地址", "字节"), ("limit", "限长", "字节")],
            "运行时绑定；指令不改。", "每次访存加基址；换入只改基址。", ["E-OS04-002-02"]),
    formula("F-OS04-002b", "K-OS04-002", "静态重定位修正", r"A'=A+(base_{new}-base_{old})",
            [("A", "原绝对地址", "字节"), ("A'", "新绝对地址", "字节"), ("base", "装入基址", "字节")],
            "静态重定位；装入时改指令。", "新旧绝对地址差等于基址差。", ["E-OS04-002-01"]),
    formula("F-OS04-002c", "K-OS04-002", "重定位表项", r"|T_{reloc}|=\text{需修正的地址引用数}",
            [("T_reloc", "重定位表", "表"), ("地址引用", "指令/数据中的地址字段", "项")],
            "只标地址引用，不标普通常量。", "普通常量改了就破坏语义。", ["E-OS04-002-04"]),
    formula("F-OS04-003", "K-OS04-003", "限长检查", r"0\le LA<limit\Rightarrow 合法;\quad LA\ge limit\Rightarrow 越界",
            [("LA", "逻辑地址", "字节"), ("limit", "进程长度", "字节")],
            "连续分配；limit 为长度。", "越界地址不生成物理地址。", ["E-OS04-003-01"]),
    formula("F-OS04-003b", "K-OS04-003", "访问合取条件", r"Access=valid\land perm(op)\land priv(mode)",
            [("valid", "地址/页合法", "布尔"), ("perm", "操作权限", "布尔"), ("priv", "特权级允许", "布尔")],
            "每次访存；三者全真。", "缺一即异常；分别对应越界/权限/特权。", ["E-OS04-003-02"]),
    formula("F-OS04-003c", "K-OS04-003", "页保护位", r"Allow=P\land RW\land US\land NX",
            [("P", "有效位", "布尔"), ("RW", "读写匹配", "布尔"), ("US", "用户/内核匹配", "布尔"), ("NX", "执行允许", "布尔")],
            "页式保护；每页一份权限。", "四位合取；任一不满足即保护异常。", ["E-OS04-003-03"]),
    formula("F-OS04-004", "K-OS04-004", "分区利用率", r"U=\frac{\sum need_i}{\sum partition_j}\times100\%",
            [("need", "进程需求", "KB"), ("partition", "分区大小", "KB")],
            "固定分区；分区内剩余不可用。", "需求总和除以分区总和；差值即内部碎片。", ["E-OS04-004-01"]),
    formula("F-OS04-004b", "K-OS04-004", "外部碎片总量", r"F_{ext}=\sum_k free_k-\max_k free_k",
            [("free_k", "第 k 个空闲区长度", "KB"), ("F_ext", "无法利用的空闲量", "KB")],
            "动态分区；空闲区分散。", "总量减去最大块，表示被碎片占住的部分。", ["E-OS04-004-04"]),
    formula("F-OS04-004c", "K-OS04-004", "紧凑移动量", r"C_{move}=\sum_i size_i\cdot d_i",
            [("size_i", "进程大小", "KB"), ("d_i", "移动距离", "KB")],
            "动态重定位；可移动。", "拷贝量与进程大小和距离成正比。", ["E-OS04-004-05"]),
    formula("F-OS04-005", "K-OS04-005", "首次适应选择", r"h^*=\min\{h\in H\mid h.len\ge need\}\ \text{按地址第一个}",
            [("H", "空闲区集合", "集合"), ("h.len", "空闲区长度", "KB"), ("need", "请求", "KB")],
            "空闲表按地址升序；从低地址扫描。", "第一个足够即选中，不要求最小。", ["E-OS04-005-01"]),
    formula("F-OS04-005b", "K-OS04-005", "剩余区", r"h_{new}=[h.start+need,\ h.len-need],\quad h.len-need\ge threshold",
            [("h.start", "空闲区起始", "地址"), ("need", "请求", "KB"), ("threshold", "分裂阈值", "KB")],
            "剩余达到阈值才分裂。", "否则整块分配，剩余成为内部碎片。", ["E-OS04-005-02"]),
    formula("F-OS04-005c", "K-OS04-005", "查找次数", r"C_{scan}=k,\quad 1\le k\le|H|",
            [("k", "扫描的第几个空闲区", "整数"), ("H", "空闲区集合", "集合")],
            "按地址顺序查找。", "最坏扫完所有；最好第一个命中。", ["E-OS04-005-03"]),
]

EXAMPLES = [
    ("E-OS04-001-01", "K-OS04-001", "基址", "base=1000,limit=500,LA=300，求 PA；LA=600 呢？", "PA=1300；LA=600 越界，不生成物理地址。", "EASY"),
    ("E-OS04-001-02", "K-OS04-001", "容量", "32 位逻辑地址、按字节编址，地址空间多大？4 KiB 页偏移几位？", "4 GiB；偏移 12 位。", "EASY"),
    ("E-OS04-001-03", "K-OS04-001", "拆分", "页大小 4 KiB，LA=0x12345，页号与偏移？", "页号 0x12，偏移 0x345。", "MEDIUM"),
    ("E-OS04-001-04", "K-OS04-001", "切换", "进程切换为什么必须换 base/limit？", "否则新进程逻辑地址落入旧进程物理区，隔离失效。", "MEDIUM"),
    ("E-OS04-002-01", "K-OS04-002", "静态", "装入 base=1000，指令地址 200；静态重定位后是多少？", "1200，装入时改写指令。", "EASY"),
    ("E-OS04-002-02", "K-OS04-002", "动态", "同上动态重定位，运行时 PA 是多少？", "1200，指令仍为 200。", "EASY"),
    ("E-OS04-002-03", "K-OS04-002", "换入", "从 base=1000 换到 5000，静态/动态各做什么？", "静态改所有绝对地址或重装；动态只改基址寄存器。", "MEDIUM"),
    ("E-OS04-002-04", "K-OS04-002", "重定位表", "重定位表为什么只标地址引用？", "普通常量改了会破坏语义，只有地址需随基址调整。", "MEDIUM"),
    ("E-OS04-003-01", "K-OS04-003", "越界", "base=1000,limit=500,LA=600 属于什么异常？", "越界，地址超出进程范围。", "EASY"),
    ("E-OS04-003-02", "K-OS04-003", "权限", "P=1,R/W=0,U/S=1,NX=0，用户写会怎样？", "保护异常：只读页不允许写。", "MEDIUM"),
    ("E-OS04-003-03", "K-OS04-003", "缺页", "P=0 一定是越界吗？", "不一定；页号合法但未装入是缺页，可调入。", "MEDIUM"),
    ("E-OS04-003-04", "K-OS04-003", "COW", "fork 后子进程写共享只读页会怎样？", "保护异常；内核复制新页并改可写，返回重试。", "HARD"),
    ("E-OS04-004-01", "K-OS04-004", "碎片", "固定分区 200/300/500，需求 180/250/480，内部碎片多少？", "20+50+20=90 KB。", "EASY"),
    ("E-OS04-004-02", "K-OS04-004", "首次", "空闲 [100,50],[200,30],[300,80]，需 70，首次适应选哪块？", "[300,80]，剩 [370,10]（若达阈值）。", "MEDIUM"),
    ("E-OS04-004-03", "K-OS04-004", "最佳", "同上，最佳适应选哪块？", "仍 [300,80]（唯一足够），剩 10。", "MEDIUM"),
    ("E-OS04-004-04", "K-OS04-004", "外部碎片", "总空闲 200 KB、最大块 60 KB，需 100 KB 能否分配？", "不能；需紧凑/换出/等大块。", "HARD"),
    ("E-OS04-005-01", "K-OS04-005", "首次", "空闲 [0,100],[200,50],[300,80]，需 60，首次适应选哪块？", "[0,100]，剩 [60,40]。", "EASY"),
    ("E-OS04-005-02", "K-OS04-005", "阈值", "同上需 90，剩余 10，如何处理？", "[0,100] 分配 90；10 小于阈值则整块分配，无剩余。", "MEDIUM"),
    ("E-OS04-005-03", "K-OS04-005", "回收", "释放 [200,50]，与前后合并吗？", "前 [0,100] 结束 100、后 [300,80] 起始 300，均不相邻，不合并。", "MEDIUM"),
    ("E-OS04-005-04", "K-OS04-005", "比较", "空闲 [0,30],[100,100],[200,60]，需 40，首次/最佳各选谁？", "首次选 [100,100]；最佳选 [200,60]。", "HARD"),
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
    jwrite("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": "W04a-408-OS04", "items": items})

TERMS = [
    ("T-OS04-001", "逻辑地址", "Logical address", "K-OS04-001", "程序指令/数据中使用的相对地址。"),
    ("T-OS04-002", "物理地址", "Physical address", "K-OS04-001", "内存芯片上的实际单元编号。"),
    ("T-OS04-003", "地址空间", "Address space", "K-OS04-001", "进程可合法访问的地址集合。"),
    ("T-OS04-004", "MMU", "Memory Management Unit", "K-OS04-001", "每次访存完成地址翻译/保护的硬件。"),
    ("T-OS04-005", "基址寄存器", "Base register", "K-OS04-001", "保存进程起始物理地址。"),
    ("T-OS04-006", "限长寄存器", "Limit register", "K-OS04-001", "保存进程长度，用于越界检查。"),
    ("T-OS04-007", "地址绑定", "Address binding", "K-OS04-001", "符号地址确定为可寻址地址的时机。"),
    ("T-OS04-008", "地址翻译", "Address translation", "K-OS04-001", "逻辑地址到物理地址的映射。"),
    ("T-OS04-009", "重定位", "Relocation", "K-OS04-002", "调整程序地址引用到实际位置。"),
    ("T-OS04-010", "静态重定位", "Static relocation", "K-OS04-002", "装入时改写指令地址，装入后不可移动。"),
    ("T-OS04-011", "动态重定位", "Dynamic relocation", "K-OS04-002", "运行时加基址，指令不改，可移动。"),
    ("T-OS04-012", "重定位表", "Relocation table", "K-OS04-002", "标记需修正的地址引用。"),
    ("T-OS04-013", "可重定位代码", "Relocatable code", "K-OS04-002", "地址引用相对化、可在不同位置执行的代码。"),
    ("T-OS04-014", "位置无关代码", "Position-independent code", "K-OS04-002", "不依赖绝对地址的代码，常用于共享库。"),
    ("T-OS04-015", "装入器", "Loader", "K-OS04-002", "把可执行文件装入内存并处理重定位。"),
    ("T-OS04-016", "交换", "Swapping", "K-OS04-002", "进程换出/换入，动态重定位只改基址。"),
    ("T-OS04-017", "内存保护", "Memory protection", "K-OS04-003", "限制进程访问范围与操作权限。"),
    ("T-OS04-018", "越界", "Out of bounds", "K-OS04-003", "逻辑地址超出进程限长/段长。"),
    ("T-OS04-019", "保护异常", "Protection fault", "K-OS04-003", "地址合法但操作权限不足。"),
    ("T-OS04-020", "缺页", "Page fault", "K-OS04-003", "页合法但未装入，可调入后重试。"),
    ("T-OS04-021", "有效位", "Valid/Present bit", "K-OS04-003", "页表项标记页是否合法/已装入。"),
    ("T-OS04-022", "NX 位", "No-eXecute bit", "K-OS04-003", "标记页不可执行，防数据当指令。"),
    ("T-OS04-023", "COW", "Copy-on-Write", "K-OS04-003", "写共享只读页时复制，利用保护异常。"),
    ("T-OS04-024", "隔离", "Isolation", "K-OS04-003", "进程地址空间互不可见。"),
    ("T-OS04-025", "连续分配", "Contiguous allocation", "K-OS04-004", "进程占一段连续物理内存。"),
    ("T-OS04-026", "固定分区", "Fixed partition", "K-OS04-004", "内存预先划分为固定大小分区。"),
    ("T-OS04-027", "动态分区", "Dynamic partition", "K-OS04-004", "按进程需求动态划分分区。"),
    ("T-OS04-028", "内部碎片", "Internal fragmentation", "K-OS04-004", "分区内多于需求的浪费。"),
    ("T-OS04-029", "外部碎片", "External fragmentation", "K-OS04-004", "空闲区分散、单个不够大的浪费。"),
    ("T-OS04-030", "紧凑", "Compaction", "K-OS04-004", "移动进程合并空闲区，需动态重定位。"),
    ("T-OS04-031", "空闲表", "Free list", "K-OS04-004", "记录空闲区起始与长度的结构。"),
    ("T-OS04-032", "分裂阈值", "Split threshold", "K-OS04-004", "剩余小于该值不再分裂。"),
    ("T-OS04-033", "首次适应", "First Fit", "K-OS04-005", "从低地址找第一个足够大的空闲区。"),
    ("T-OS04-034", "邻近适应", "Next Fit", "K-OS04-005", "从上次分配位置继续查找。"),
    ("T-OS04-035", "最佳适应", "Best Fit", "K-OS04-005", "找能满足的最小空闲区。"),
    ("T-OS04-036", "最坏适应", "Worst Fit", "K-OS04-005", "找最大的空闲区。"),
    ("T-OS04-037", "空闲链表", "Free linked list", "K-OS04-005", "按地址/大小链接空闲区，便于合并。"),
    ("T-OS04-038", "合并", "Coalescing", "K-OS04-005", "回收时与相邻空闲区合成更大块。"),
    ("T-OS04-039", "查找复杂度", "Search complexity", "K-OS04-005", "首次适应最坏 O(n)。"),
    ("T-OS04-040", "分配粒度", "Allocation granularity", "K-OS04-005", "最小可分配单位，影响阈值。"),
]

def build_terms():
    rows = [[t[0], t[1], t[2], t[3], t[4], "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"] for t in TERMS]
    cwrite("terminology/terms.csv", ["term_id", "term_zh", "term_en", "knowledge_ids", "definition_zh", "status", "origin", "note"], rows)

MIS = [
    ("M-OS04-001-01", "K-OS04-001", "逻辑地址就是物理地址", "混淆程序/硬件视角", "二者由 MMU 翻译"),
    ("M-OS04-001-02", "K-OS04-001", "翻译只在装入时做一次", "忽略运行时", "每次访存翻译"),
    ("M-OS04-001-03", "K-OS04-001", "PA=base+LA 不查 limit", "漏保护", "先判 LA<limit"),
    ("M-OS04-001-04", "K-OS04-001", "地址空间=物理内存", "混淆虚拟/物理", "地址空间可大于内存"),
    ("M-OS04-001-05", "K-OS04-001", "页内偏移也变", "忽略页大小", "只换页号"),
    ("M-OS04-001-06", "K-OS04-001", "用户可直接访物理地址", "忽略隔离", "必须经 MMU"),
    ("M-OS04-001-07", "K-OS04-001", "进程切换不用换页表基址", "忽略独立地址空间", "必须切换翻译参数"),
    ("M-OS04-002-01", "K-OS04-002", "静态重定位可随时移动", "指令已改死", "装入后地址固定"),
    ("M-OS04-002-02", "K-OS04-002", "动态重定位修改指令", "混淆两种", "指令不改，运行时加基址"),
    ("M-OS04-002-03", "K-OS04-002", "重定位只在编译时", "混淆绑定时机", "可装入/运行时"),
    ("M-OS04-002-04", "K-OS04-002", "重定位表标记所有数据", "过度修正", "只标地址引用"),
    ("M-OS04-002-05", "K-OS04-002", "动态重定位不需 limit", "漏保护", "仍需越界检查"),
    ("M-OS04-002-06", "K-OS04-002", "换出后逻辑地址改变", "混淆逻辑/物理", "逻辑地址不变"),
    ("M-OS04-002-07", "K-OS04-002", "共享库必须绝对地址", "忽略 PIC", "应位置无关"),
    ("M-OS04-003-01", "K-OS04-003", "保护由 OS 软件检查", "可绕过", "MMU 硬件每次查"),
    ("M-OS04-003-02", "K-OS04-003", "越界=缺页", "混淆范围/装入", "越界不可修复；缺页可调入"),
    ("M-OS04-003-03", "K-OS04-003", "P=0 一律越界", "忽略合法未装入", "P=0 可能是缺页"),
    ("M-OS04-003-04", "K-OS04-003", "只读页用户不可读", "混淆读/写", "只读=可读不可写"),
    ("M-OS04-003-05", "K-OS04-003", "共享内存无保护", "忽略页表权限", "各进程页表项独立"),
    ("M-OS04-003-06", "K-OS04-003", "有 MMU 就安全", "夸大保护", "还有内核漏洞/侧信道"),
    ("M-OS04-003-07", "K-OS04-003", "内核可直接用用户指针", "忽略检查", "必须 copy_from_user"),
    ("M-OS04-004-01", "K-OS04-004", "固定分区有外部碎片", "混淆内外", "固定分区主要内部碎片"),
    ("M-OS04-004-02", "K-OS04-004", "动态分区没有内部碎片", "忽略小剩余", "可能有内部碎片"),
    ("M-OS04-004-03", "K-OS04-004", "分页有外部碎片", "混淆页/段", "分页只有内部碎片"),
    ("M-OS04-004-04", "K-OS04-004", "总空闲够就能分配", "忽略连续", "需最大连续块够"),
    ("M-OS04-004-05", "K-OS04-004", "紧凑随时可做", "忽略动态重定位", "需可移动+暂停"),
    ("M-OS04-004-06", "K-OS04-004", "最佳适应剩最大块", "混淆最佳/最坏", "最佳留最小足够"),
    ("M-OS04-004-07", "K-OS04-004", "首次适应从任意处找", "忽略起点", "从低地址/上次位置"),
    ("M-OS04-005-01", "K-OS04-005", "首次适应选最小足够块", "混淆最佳适应", "选地址最低的第一个足够"),
    ("M-OS04-005-02", "K-OS04-005", "首次适应每次从上次位置", "混淆邻近适应", "每次从头/低地址"),
    ("M-OS04-005-03", "K-OS04-005", "剩余一律分裂", "忽略阈值", "太小则整块分配"),
    ("M-OS04-005-04", "K-OS04-005", "回收不合并", "忽略碎片", "必须合并相邻"),
    ("M-OS04-005-05", "K-OS04-005", "按大小排序也能直接首次", "忽略地址顺序", "需按地址升序"),
    ("M-OS04-005-06", "K-OS04-005", "首次适应保证最优", "夸大", "只保证第一个足够"),
    ("M-OS04-005-07", "K-OS04-005", "首次适应没有外部碎片", "忽略切分", "会产生外部碎片"),
]

def build_mis():
    cwrite("review/misconceptions.csv", ["misconception_id", "knowledge_id", "misconception", "reason", "correction", "status", "origin"],
           [[m[0], m[1], m[2], m[3], m[4], "DRAFT", "ORIGINAL"] for m in MIS])

def build_cards():
    prompts = {
        "K-OS04-001": ["逻辑/物理地址区别？", "MMU 何时工作？", "base/limit 各防什么？", "PA 公式？", "页内偏移变吗？", "进程切换换什么？"],
        "K-OS04-002": ["静态重定位何时改？", "动态重定位改指令吗？", "重定位表标什么？", "静态能换出吗？", "动态为何可移动？", "PIC 是什么？"],
        "K-OS04-003": ["保护靠硬件还是软件？", "越界/缺页区别？", "P=0 一定越界？", "只读页能读吗？", "COW 利用什么？", "内核能用用户指针吗？"],
        "K-OS04-004": ["固定分区什么碎片？", "动态分区什么碎片？", "总空闲够为何失败？", "紧凑条件？", "分页有外部碎片吗？", "首次/最佳区别？"],
        "K-OS04-005": ["首次适应怎么找？", "空闲表如何排序？", "剩余太小怎么办？", "回收要做什么？", "邻近适应区别？", "首次最优吗？"],
    }
    answers = {
        "K-OS04-001": ["程序视角/内存实际单元，MMU 翻译。", "每次访存。", "base 定位，limit 防越界。", "PA=base+LA，且 LA<limit。", "不变，只换页号。", "页表基址/base/limit。"],
        "K-OS04-002": ["装入时改写指令地址。", "不改，运行时加基址。", "哪些地址引用需修正。", "不能，绝对地址已固定。", "逻辑地址不变，只改基址。", "位置无关代码，不依赖绝对地址。"],
        "K-OS04-003": ["硬件 MMU 每次访存查。", "范围外 vs 范围内未装入。", "不一定，可能缺页。", "能读不能写。", "写时复制，利用保护异常。", "不能，必须检查/拷贝例程。"],
        "K-OS04-004": ["内部碎片。", "外部碎片，也可能有小内部碎片。", "最大连续块不够。", "动态重定位+暂停+拷贝。", "没有，只有内部碎片。", "首次看地址，最佳看大小。"],
        "K-OS04-005": ["按地址升序找第一个够大的。", "按地址升序。", "不分裂，整块分配。", "与前后相邻空闲区合并。", "从上次位置继续找。", "不保证最优。"],
    }
    rows, n = [], 0
    for kid in KIDS:
        for i, q in enumerate(prompts[kid]):
            n += 1
            rows.append({"card_id": f"FC-OS04-{n:03d}", "knowledge_id": kid, "front": q, "back": answers[kid][i], "tags": ["OS04", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def main():
    jwrite("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": "W04a-408-OS04", "formulas": FORMULAS})
    build_examples(); build_terms(); build_mis(); build_cards()
    print("assets", DATE, len(FORMULAS), len(EXAMPLES), len(TERMS), len(MIS), 30)

if __name__ == "__main__":
    main()
