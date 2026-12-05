# -*- coding: utf-8 -*-
"""W02c 辅助知识资产：公式、例题、术语、易错、卡片。

覆盖 K-OS02-011…015（优先级、RR、MLFQ、指标、多处理器）。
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
        "unit_note": "符号单位见 variables；比例类为无量纲。",
        "source_refs": refs or ["ORIGINAL_DERIVATION"],
        "origin_type": origin,
        "check": {"method": "代数推导 + 数值复算", "status": "SELF_CHECKED", "independent_review": "NOT_ASSIGNED"},
        "related_examples": examples,
        "layer": "E",
    }


FORMULAS = [
    formula("F-OS02-011", "K-OS02-011", "线性老化的等待上界", r"W_i\le (p_i-p_{\min})\Delta t",
            [("p_i", "进程初始优先级（数值越小越高）", "级"), ("p_min", "最高优先级数值（本包为 0）", "级"), ("Δt", "每提升一级所需等待时间", "时间单位"), ("W_i", "等待上界", "时间单位")],
            "线性提升；抢占式；无持续更高优先级到达；p_i≥p_min；提升不越过最高级。",
            "每 Δt 数值减 1；从 p_i 到 p_min 需 p_i−p_min 次；故最长等待为差值乘以 Δt。",
            ["E-OS02-011-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-011b", "K-OS02-011", "时刻 t 的有效优先级", r"p_i^{\mathrm{eff}}(t)=\max\left(p_{\min},\ p_i-\left\lfloor\frac{t-A_i}{\Delta t}\right\rfloor\right)",
            [("p_i", "初始优先级", "级"), ("A_i", "到达时刻", "时间单位"), ("t", "当前时刻", "时间单位"), ("Δt", "提升步长", "时间单位"), ("p_eff", "有效优先级", "级")],
            "等待期间未阻塞；阻塞是否计入老化按题面；Δ>0。",
            "已等待 t−A_i；每 Δt 提升一级，提升级数为 floor((t−A_i)/Δt)；原值减级数且不低于 p_min。",
            ["E-OS02-011-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-011c", "K-OS02-011", "优先级继承的临时提升", r"p_L'=\min(p_L,p_H)",
            [("p_L", "L 的原优先级", "级"), ("p_H", "H 的优先级", "级"), ("p_L'", "L 持有锁期间的临时优先级", "级")],
            "单层继承；数值越小越高；L 持有 H 所需锁；释放后恢复 p_L。",
            "继承目标是让 L 不低于 H（数值不大于 H），故取 min；若 L 原本更高则不变。",
            ["E-OS02-011-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-012", "K-OS02-012", "RR 响应时间上界", r"W_{\mathrm{resp}}\le nq",
            [("n", "就绪进程数上界", "个"), ("q", "时间片", "时间单位"), ("W_resp", "响应上界", "时间单位")],
            "单 CPU；无更高优先级抢占；无阻塞；当前运行者剩余不超过 q。",
            "最坏情形：前面 n−1 个各至多 q，当前剩余至多 q，合计 nq。",
            ["E-OS02-012-04"], refs=["SRC-002#Ch.7-7.7"]),
    formula("F-OS02-012b", "K-OS02-012", "RR 退化为 FCFS 的条件", r"q\ge\max_i p_i\ \Longrightarrow\ \text{RR 顺序}=\text{FCFS}",
            [("q", "时间片", "时间单位"), ("p_i", "进程运行时间", "时间单位")],
            "单 CPU；无阻塞；无优先级变体；同时到达按入队序。",
            "若 q 不小于最长作业，每个进程首次获得 CPU 即完成，不会回队尾；顺序等于到达顺序。",
            ["E-OS02-012-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-012c", "K-OS02-012", "给定响应目标的时间片上界", r"q\le\frac{R_{\max}}{n}",
            [("R_max", "允许的最大响应时间", "时间单位"), ("n", "队列长度上界", "个"), ("q", "时间片", "时间单位")],
            "最坏情形估算；未计切换开销与阻塞；n≥1。",
            "由 nq≤R_max 解出 q；实际还需为切换开销留余量。",
            ["E-OS02-012-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-013", "K-OS02-013", "提升周期的单次等待上界", r"W_{\mathrm{boost}}\le B",
            [("B", "提升周期", "时间单位"), ("W_boost", "最低队列单次连续等待上界", "时间单位")],
            "提升全局生效；进程未被阻塞；B>0；B=∞ 时无此界。",
            "提升点位于 B,2B,…；任意时刻进入最低队列，到下一提升点不超过 B。",
            ["E-OS02-013-02"], refs=["SRC-002#Ch.8-8.3"]),
    formula("F-OS02-013b", "K-OS02-013", "降到第 k 级前的累计时间片", r"Q_k=\sum_{i=0}^{k}q_i",
            [("q_i", "第 i 级时间片", "时间单位"), ("k", "目标队列级", "级"), ("Q_k", "累计服务上界", "时间单位")],
            "每级只降一次；无提升；无阻塞；从 Q0 开始。",
            "从 Q0 到 Qk 依次用完 q0…qk；每级只降一次，故为求和。",
            ["E-OS02-013-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-013c", "K-OS02-013", "配额降级条件", r"u_i(t)\ge Q_i^{\mathrm{quota}}\ \Longrightarrow\ \text{降级}",
            [("u_i(t)", "当前队列累计使用时间", "时间单位"), ("Q_i_quota", "当前队列配额", "时间单位")],
            "配额规则启用；主动让出不重置计数；降级后计数清零。",
            "配额限制该队列累计使用；达到即降级，与本次是否用完时间片无关。",
            ["E-OS02-013-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-014", "K-OS02-014", "调度四指标定义", r"T_i=C_i-A_i,\quad W_i=T_i-p_i,\quad R_i=S_{i0}-A_i,\quad T_{wi}=\frac{T_i}{p_i}",
            [("A_i", "到达时间", "时间单位"), ("S_i0", "首次开始时间", "时间单位"), ("C_i", "完成时间", "时间单位"), ("p_i", "运行时间", "时间单位"), ("T_i", "周转", "时间单位"), ("W_i", "等待", "时间单位"), ("R_i", "响应", "时间单位"), ("T_wi", "带权周转", "无量纲")],
            "单机；无阻塞时 W=T−p；有阻塞需分就绪等待/阻塞等待；p_i>0。",
            "周转为完成减到达；等待为周转减运行；响应为首次开始减到达；带权周转为周转除以运行。",
            ["E-OS02-014-01"], refs=["SRC-001#3.1", "SRC-002#Ch.7"]),
    formula("F-OS02-014b", "K-OS02-014", "Little 定律", r"L=\lambda W",
            [("L", "系统内平均作业数", "个"), ("λ", "平均到达率", "个/时间单位"), ("W", "平均停留时间", "时间单位")],
            "稳态；长窗口；到达与离开平衡；λ、W 同窗口统计。",
            "每秒到达 λ 个、每个平均停留 W 秒，则平均在系统内 λW 个；量纲自洽。",
            ["E-OS02-014-04"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-014c", "K-OS02-014", "加权周转的 Smith 顺序", r"\frac{p_i}{w_i}\ \text{升序}\ \Longrightarrow\ \sum_i w_iC_i\ \text{最小}",
            [("p_i", "运行时间", "时间单位"), ("w_i", "权重，>0", "无量纲"), ("C_i", "完成时间", "时间单位")],
            "单机；非抢占；同时到达；无阻塞；w_i>0。",
            "相邻逆序交换使加权完成和下降；反复交换到 p/w 升序即最优。",
            ["E-OS02-014-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-015", "K-OS02-015", "Amdahl 加速比与上限", r"S(N)=\frac{1}{s+\frac{1-s}{N}},\qquad \lim_{N\to\infty}S(N)=\frac1s",
            [("s", "串行比例，0≤s≤1", "无量纲"), ("N", "核数", "个"), ("S(N)", "加速比", "无量纲")],
            "固定问题规模；理想并行；无通信/同步开销；同构核。",
            "总时间=sT1+(1−s)T1/N；加速比=T1/总时间；N→∞ 时并行项趋 0，上限 1/s。",
            ["E-OS02-015-01"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-015b", "K-OS02-015", "同构核 makespan 下界", r"C_{\max}\ge\max\left(\max_i p_i,\ \frac{\sum_i p_i}{m}\right)",
            [("p_i", "任务处理时间", "时间单位"), ("m", "核数", "个"), ("C_max", "makespan", "时间单位")],
            "同构核；任务不可拆分；每核一次一个任务；非抢占。",
            "最长任务不可拆分，至少 max p；总工作量由 m 核分担，至少 sum p/m；取大。",
            ["E-OS02-015-02", "E-OS02-015-03"], refs=["ORIGINAL_DERIVATION"]),
    formula("F-OS02-015c", "K-OS02-015", "LPT 的 Graham 界", r"\frac{C_{\max}^{\mathrm{LPT}}}{C_{\max}^{\mathrm{OPT}}}\le\frac43-\frac{1}{3m}",
            [("C_LPT", "LPT 的 makespan", "时间单位"), ("C_OPT", "最优 makespan", "时间单位"), ("m", "核数", "个")],
            "同构核；任务不可拆分；非抢占；界为最坏比。",
            "关键核上最后任务不超过平均；交换论证给出最坏比 4/3−1/(3m)。",
            ["E-OS02-015-04"], refs=["ORIGINAL_DERIVATION"]),
]

jwrite("formula/formulas.json", {
    "schema": "sw.os02.formulas.v1",
    "chapter_id": "OS02",
    "chapter_title": "进程、线程与调度（W02c 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "check_policy": "SELF_CHECK_ONLY_NOT_INDEPENDENT_REVIEW",
    "scope_note": "仅覆盖 K-OS02-011…015；001…005 见 W02a，006…010 见 W02b，编号延续，不重定义。",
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
    example("E-OS02-011-01", "K-OS02-011", "优先级同时到达", "calculation", "E", "基础",
            "P1(0,4,prio3)、P2(0,3,prio1)、P3(0,2,prio2)，数值小者高，非抢占。求顺序与平均等待。",
            "顺序 P2,P3,P1；平均等待 8/3≈2.667。",
            ["优先级 P2(1)>P3(2)>P1(3)。", "段 P2[0,3),P3[3,5),P1[5,9)。", "等待 0,3,5；平均 8/3≈2.667。"],
            ["F-OS02-011"], ["M-OS02-011-01"]),
    example("E-OS02-011-02", "K-OS02-011", "抢占与非抢占的响应差异", "calculation", "E", "进阶",
            "P1(0,4,prio3)、P2(2,2,prio1)。比较非抢占与抢占的平均等待与 P2 响应。",
            "两种平均等待都是 1；P2 响应非抢占 2、抢占 0。",
            ["非抢占 P1[0,4),P2[4,6)：等待 0,2，平均 1；P2 响应 2。",
             "抢占 P2[2,4),P1[4,6)：等待 2,0，平均 1；P2 响应 0。",
             "抢占改善高优先级响应，但增加一次切换并推迟 P1。"],
            ["F-OS02-011"], ["M-OS02-011-02"]),
    example("E-OS02-011-03", "K-OS02-011", "老化上界", "calculation", "E", "基础",
            "优先级 0–15，当前 12，每 100 ms 提升一级。求最长等待；若每 50 ms 呢？",
            "1200 ms；600 ms。",
            ["W≤(12−0)×100=1200 ms。", "Δ=50 时 W≤12×50=600 ms。", "提升越快，上界越小，但优先级语义被更快稀释。"],
            ["F-OS02-011", "F-OS02-011b"], ["M-OS02-011-03"]),
    example("E-OS02-011-04", "K-OS02-011", "优先级反转与继承", "analysis", "E", "进阶",
            "L 持锁，M 抢占 L，H 等锁。画出等待链；继承后谁不能抢占？",
            "链 H→L（锁），L 被 M 抢占，H 间接等 M；继承后 L 临时到 H，M 不能抢占 L。",
            ["H 需要 L 持有的锁，进入阻塞。", "M 优先级高于 L，抢占 L，L 无法释放锁。", "继承把 L 提到 H；M 低于 L，不能抢占；L 释放后恢复。"],
            ["F-OS02-011c"], ["M-OS02-011-04"]),
    example("E-OS02-012-01", "K-OS02-012", "RR q=2 推演", "calculation", "E", "进阶",
            "P1(0,7)、P2(2,4)、P3(4,1)、P4(5,4)，RR q=2，新到达先入队。求平均等待。",
            "平均等待 5.0。",
            ["段 P1[0,2),P2[2,4),P1[4,6),P3[6,7),P2[7,9),P4[9,11),P1[11,13),P4[13,15),P1[15,16)。",
             "完成 16,9,7,15；等待 9,3,2,6。", "平均 20/4=5.0。"],
            ["F-OS02-012"], ["M-OS02-012-01"]),
    example("E-OS02-012-02", "K-OS02-012", "q=7 与 q=8 的非单调", "calculation", "E", "进阶",
            "p=(8,4,2,1) 同时到达，比较 q=7 与 q=8 的平均等待。",
            "q=7 为 9.5；q=8 为 8.5，q 更大反而更好。",
            ["q=8 等价 FCFS，等待 0,8,12,14，平均 8.5。", "q=7：P1 分 7+1；段 P1[0,7),P2[7,11),P3[11,13),P4[13,14),P1[14,15)。",
             "等待 7,7,11,13，平均 9.5。"],
            ["F-OS02-012b"], ["M-OS02-012-02"]),
    example("E-OS02-012-03", "K-OS02-012", "退化判断", "analysis", "E", "基础",
            "p=(8,4,2,1)，q=9。RR 的执行顺序是什么？",
            "P1,P2,P3,P4，等价 FCFS。",
            ["q=9≥max p=8。", "每个进程首次获得 CPU 即完成。", "顺序等于到达顺序（同时到达按输入序）。"],
            ["F-OS02-012b"], ["M-OS02-012-03"]),
    example("E-OS02-012-04", "K-OS02-012", "响应目标反解时间片", "calculation", "E", "基础",
            "响应不超过 40 ms，队列最多 8 个进程，求 q 上界。",
            "q≤5 ms。",
            ["W_resp≤nq≤40。", "n=8 得 q≤5。", "若切换开销 1 ms，应按 n(q+c) 重新估算。"],
            ["F-OS02-012", "F-OS02-012c"], ["M-OS02-012-04"]),
    example("E-OS02-013-01", "K-OS02-013", "MLFQ D5 推演", "calculation", "E", "进阶",
            "三级 MLFQ，q=(1,2,4)，B=8；P1(0,5)、P2(2,3)、P3(6,2)。求完成与平均等待。",
            "完成 10/6/8；平均等待 2.0。",
            ["段 P1[0,1) Q0，P1[1,3) Q1，P2[3,4) Q0，P2[4,6) Q1，P3[6,7) Q0，P3[7,8) Q1。",
             "t=8 提升，P1[8,9) Q0、P1[9,10) Q1。", "C=(10,6,8)；W=(5,1,0)，平均 2.0。"],
            ["F-OS02-013", "F-OS02-013b"], ["M-OS02-013-01"]),
    example("E-OS02-013-02", "K-OS02-013", "取消提升的后果", "analysis", "E", "基础",
            "上例 B=∞，P1 会怎样？",
            "P1 降到低优先级后不再被提升，完成时间晚于 10，可能长期饥饿。",
            ["无提升时 P1 在 Q1 用完 2 后降到 Q2。", "P2 在 Q0 优先，P1 继续被推后。", "B 控制长作业饥饿风险；B 越小响应越好，但短优先被削弱。"],
            ["F-OS02-013"], ["M-OS02-013-02"]),
    example("E-OS02-013-03", "K-OS02-013", "配额修复钻空子", "analysis", "E", "进阶",
            "长作业每次用 0.5 个时间片就主动 I/O 让出，q0=1。只有 R5 会怎样？加配额 2 呢？",
            "只有 R5 会一直留在 Q0；加配额后累计 2 即降级。",
            ["R5 只看本次是否用完，0.5<1 故保持。", "反复让出可无限占用 Q0。", "配额按累计使用，达到 2 降级，修复钻空子。"],
            ["F-OS02-013c"], ["M-OS02-013-03"]),
    example("E-OS02-013-04", "K-OS02-013", "MLQ 与 MLFQ 判断", "classification", "E", "基础",
            "交互与批处理进程固定分属两个队列，运行中不迁移。这是 MLQ 还是 MLFQ？",
            "MLQ。",
            ["归属固定，无降级/提升。", "MLFQ 会按行为迁移。", "MLQ 的关键是静态归属；MLFQ 的关键是动态反馈。"],
            [], ["M-OS02-013-04"]),
    example("E-OS02-014-01", "K-OS02-014", "FCFS 四指标", "calculation", "E", "基础",
            "p=(8,4,2,1) 同时到达，FCFS。求平均 T/W/R/T_w。",
            "12.25 / 8.5 / 8.5 / 6.5。",
            ["C=(8,12,14,15)；T=(8,12,14,15)，平均 12.25。", "W=(0,8,12,14)，平均 8.5；R 同 W。",
             "T_w=(1,3,7,15)，平均 6.5。"],
            ["F-OS02-014"], ["M-OS02-014-01"]),
    example("E-OS02-014-02", "K-OS02-014", "SJF 对照", "calculation", "E", "基础",
            "上例改 SJF，求平均 T/W。",
            "平均 T=6.5；平均 W=2.75。",
            ["顺序 P4,P3,P2,P1；C=(15,7,3,1)。", "T=(15,7,3,1)，平均 6.5。", "W=(7,3,1,0)，平均 2.75。"],
            ["F-OS02-014"], ["M-OS02-014-02"]),
    example("E-OS02-014-03", "K-OS02-014", "加权周转的 Smith 顺序", "calculation", "E", "进阶",
            "同时到达 P1(p=3,w=1)、P2(p=2,w=2)、P3(p=1,w=3)，目标 ΣwC。求顺序与加权和。",
            "P3,P2,P1；加权和 15。",
            ["p/w=(3,1,1/3)，升序 P3,P2,P1。", "C=(6,3,1)。", "加权和 1×6+2×3+3×1=15；对照原序 31。"],
            ["F-OS02-014c"], ["M-OS02-014-03"]),
    example("E-OS02-014-04", "K-OS02-014", "Little 定律", "calculation", "E", "基础",
            "到达率 2 个/秒，平均停留 5 秒。求平均系统内作业数；若停留降到 2 秒呢？",
            "10 个；4 个。",
            ["L=λW=2×5=10。", "W=2 时 L=2×2=4。", "要降低并发需提高处理率或缩短停留。"],
            ["F-OS02-014b"], ["M-OS02-014-04"]),
    example("E-OS02-015-01", "K-OS02-015", "Amdahl 加速比", "calculation", "E", "基础",
            "s=0.2，求 N=4,8,16 的加速比与上限。",
            "2.5、3.333、4.0；上限 5。",
            ["S(4)=1/(0.2+0.8/4)=2.5。", "S(8)=1/(0.2+0.1)=3.333。", "S(16)=1/(0.2+0.05)=4.0；上限 1/0.2=5。"],
            ["F-OS02-015"], ["M-OS02-015-01"]),
    example("E-OS02-015-02", "K-OS02-015", "下界可达", "calculation", "E", "基础",
            "p=(4,3,2,1)，m=2。求下界并给出达到下界的分配。",
            "下界 5；{4,1}/{3,2}。",
            ["总 10，平均 5；最长 4。", "下界 max(4,5)=5。", "分配 {4,1} 与 {3,2} 各 5，达到。"],
            ["F-OS02-015b"], ["M-OS02-015-02"]),
    example("E-OS02-015-03", "K-OS02-015", "下界不可达", "analysis", "E", "进阶",
            "p=(5,5,3,1)，m=2。下界是多少？最优分配？",
            "下界 7，但最优 8。",
            ["总 14，平均 7；最长 5；下界 7。", "5+3=8、5+1=6，无法两核都 ≤7。", "最优 {5,3}/{5,1} → 8；下界只是下界。"],
            ["F-OS02-015b"], ["M-OS02-015-03"]),
    example("E-OS02-015-04", "K-OS02-015", "LPT 界", "calculation", "E", "进阶",
            "对 p=(5,5,3,1)、m=2 执行 LPT，求 makespan 并验证界。",
            "makespan 8；比值 8/7≈1.143≤7/6≈1.167。",
            ["LPT：5→A，5→B，3→A(8)，1→B(6)。", "makespan=8。", "界 4/3−1/6=7/6；8/7≈1.143 满足。"],
            ["F-OS02-015c"], ["M-OS02-015-04"]),
]

jwrite("examples/examples.json", {
    "schema": "sw.os02.examples.v1",
    "chapter_id": "OS02",
    "chapter_title": "进程、线程与调度（W02c 子集）",
    "version": "R2",
    "updated_at": DATE,
    "status": "DRAFT",
    "source_policy": "ALL_EXAMPLES_ARE_ORIGINAL_NOT_PAST_EXAM_QUESTIONS",
    "scope_note": "仅 K-OS02-011…015，共 20 题；真题映射另行登记，不混入本题集。",
    "items": EXAMPLES,
})

# ---------------------------------------------------------------- terms
TERMS = [
    ("T-OS02-094", "优先级", "priority", "", "K-OS02-011", "调度器为进程/线程维护的排序键，数值方向由系统约定。", "不等于重要性；本包数值越小越高。", "p=1 高于 p=3。", "SRC-001#3.3;SRC-002#Ch.7"),
    ("T-OS02-095", "静态优先级", "static priority", "", "K-OS02-011", "创建时确定、运行期间不随等待变化的优先级。", "实现简单但低优先级可能饥饿。", "实时任务固定优先级。", "SRC-001#3.3"),
    ("T-OS02-096", "动态优先级", "dynamic priority", "", "K-OS02-011", "随等待时间、I/O 行为或系统负载调整的优先级。", "老化是常见形式，但不是唯一形式。", "等待越久数值越小。", "SRC-001#3.3;SRC-002#Ch.7"),
    ("T-OS02-097", "老化", "aging", "ageing", "K-OS02-011", "随等待时间逐步提升进程优先级、防止饥饿的机制。", "提升优先级不等于提高数值；本包数值递减。", "每 100 ms 升一级。", "SRC-001#3.3"),
    ("T-OS02-098", "优先级反转", "priority inversion", "", "K-OS02-011", "高优先级 H 等待低优先级 L 持有的资源，而中优先级 M 可抢占 L，使 H 被间接阻塞。", "不一定是死锁；不一定成环。", "L 持锁、M 抢占。", "SRC-002#Ch.10"),
    ("T-OS02-099", "优先级继承", "priority inheritance", "", "K-OS02-011", "L 持有 H 所需锁时临时提升 L 到 H 的优先级，释放后恢复。", "临时提升；不是永久变高。", "p_L'=min(p_L,p_H)。", "SRC-002#Ch.10"),
    ("T-OS02-100", "优先级天花板", "priority ceiling", "", "K-OS02-011", "为临界区预设天花板优先级，持有者临时提升到该上限。", "比继承保守，可能过度提升。", "临界区统一提升。", "ORIGINAL_DERIVATION"),
    ("T-OS02-101", "优先级队列", "priority queue", "", "K-OS02-011", "按优先级组织就绪进程的队列，常配合位图实现 O(1) 选择。", "同优先级仍需 tie-break。", "多级队列+位图。", "ORIGINAL_DERIVATION"),
    ("T-OS02-102", "时间片轮转", "Round Robin", "RR", "K-OS02-012", "就绪进程按 FIFO 排队、队首运行一个时间片后回队尾的抢占式算法。", "抢占点在片到期，不在新到达。", "q=2 的 RR。", "SRC-001#3.3;SRC-002#Ch.7"),
    ("T-OS02-103", "时间片", "time quantum / time slice", "q", "K-OS02-012", "一次分派允许进程连续占用 CPU 的最长时间。", "不等于切换周期；周期=q+c。", "q=4 ms。", "SRC-001#3.3;SRC-002#Ch.7"),
    ("T-OS02-104", "抢占点", "preemption point", "", "K-OS02-012", "调度器允许剥夺当前进程 CPU 的时刻；RR 为时间片到期。", "新到达只入队，不是 RR 抢占点。", "片到期。", "ORIGINAL_DERIVATION"),
    ("T-OS02-105", "就绪队列", "ready queue", "", "K-OS02-012", "已具备运行条件、等待 CPU 的进程集合。", "不含阻塞进程；阻塞者唤醒后入队。", "FIFO 轮转。", "SRC-001#3.1"),
    ("T-OS02-106", "响应时间", "response time", "R", "K-OS02-012", "从进程到达到首次获得 CPU 的时间，R=S0−A。", "不等于等待；抢占式下通常更小。", "RR 的响应上界 nq。", "SRC-002#Ch.7"),
    ("T-OS02-107", "退化", "degeneration", "", "K-OS02-012", "RR 在 q≥max p 时顺序等于 FCFS 的现象。", "退化不是实现错误，是参数极端。", "q=9、max p=8。", "ORIGINAL_DERIVATION"),
    ("T-OS02-108", "队列约定", "queue convention", "", "K-OS02-012", "同一时刻新到达与到期者的入队次序规则。", "不约定则答案不唯一。", "新到达先入队。", "ORIGINAL_DERIVATION"),
    ("T-OS02-109", "切换周期", "switch cycle", "", "K-OS02-012", "相邻两次切换之间的时间，等于 q+c。", "不等于时间片 q。", "q=5,c=1 → 6。", "SRC-001#2.3"),
    ("T-OS02-110", "多级队列", "multi-level queue", "MLQ", "K-OS02-013", "按类型把进程固定分配到多个队列、队列间按固定优先级/比例调度的结构。", "进程不因行为迁移；与 MLFQ 不同。", "系统/交互/批处理三队列。", "SRC-001#3.3"),
    ("T-OS02-111", "多级反馈队列", "multi-level feedback queue", "MLFQ", "K-OS02-013", "按运行行为在多个优先级队列间动态迁移的调度结构。", "没有唯一标准实现；必须题面给规则。", "新进程 Q0，用完降级。", "SRC-002#Ch.8"),
    ("T-OS02-112", "降级", "demotion", "", "K-OS02-013", "进程用完当前队列时间片仍未完成，被移到下一级队列。", "与“提升”方向相反；不是删除。", "Q0→Q1。", "SRC-002#Ch.8"),
    ("T-OS02-113", "提升", "priority boost", "boost", "K-OS02-013", "周期性把所有未完成进程移回最高优先级队列，防止饥饿。", "不是永久最高；提升后仍可降级。", "每 B 时间提升。", "SRC-002#Ch.8"),
    ("T-OS02-114", "保持级别", "keep level", "", "K-OS02-013", "进程在片内主动让出 CPU 时仍留在当前队列的规则。", "可能被长作业钻空子；需配额修复。", "I/O 让出保持 Q0。", "SRC-002#Ch.8"),
    ("T-OS02-115", "配额计费", "quota accounting", "", "K-OS02-013", "记录进程在当前队列累计使用时间，超过配额即降级。", "与“本次是否用完时间片”不同。", "累计 2 即降级。", "ORIGINAL_DERIVATION"),
    ("T-OS02-116", "规则集", "rule set", "", "K-OS02-013", "MLFQ 的队列数、时间片、提升周期、配额与同刻次序等规则集合。", "没有规则集无法推演。", "本包 R1–R6。", "ORIGINAL_DERIVATION"),
    ("T-OS02-117", "反馈", "feedback", "", "K-OS02-013", "用进程历史行为调整其队列级别/优先级的控制思想。", "反馈不是预测；可能滞后。", "用完片降级。", "SRC-002#Ch.8"),
    ("T-OS02-118", "周转时间", "turnaround time", "T", "K-OS02-014", "从进程到达到完成的总时间，T=C−A。", "含等待与运行；不等于完成时刻。", "T=12。", "SRC-001#3.1;SRC-002#Ch.7"),
    ("T-OS02-119", "等待时间", "waiting time", "W", "K-OS02-014", "进程在就绪队列中等待 CPU 的总时间，W=T−p。", "有阻塞时需分就绪/阻塞等待。", "W=8。", "SRC-001#3.1;SRC-002#Ch.7"),
    ("T-OS02-120", "响应时间（指标）", "response time", "R", "K-OS02-014", "从到达到首次开始的时间，R=S0−A。", "与等待不同；抢占式下通常 R≤W。", "R=0。", "SRC-002#Ch.7"),
    ("T-OS02-121", "带权周转", "weighted turnaround", "T_w", "K-OS02-014", "周转时间与运行时间之比，T_w=T/p。", "无量纲；对短作业更敏感。", "T_w=1.5。", "SRC-001#3.1"),
    ("T-OS02-122", "平均等待时间", "average waiting time", "Wbar", "K-OS02-014", "所有进程等待时间的算术平均。", "分母是进程数；不是完成数。", "D1 FCFS 8.5。", "SRC-001#3.1"),
    ("T-OS02-123", "Little 定律", "Little's law", "", "K-OS02-014", "稳态下系统内平均作业数等于到达率乘以平均停留时间，L=λW。", "需稳态/长窗口；瞬态不适用。", "λ=2,W=5 → L=10。", "ORIGINAL_DERIVATION"),
    ("T-OS02-124", "加权周转目标", "weighted turnaround objective", "", "K-OS02-014", "最小化 Σw_iC_i 或 ΣT_i/S_i 的调度目标。", "与平均周转不同；权重改变最优顺序。", "Smith 规则。", "ORIGINAL_DERIVATION"),
    ("T-OS02-125", "吞吐量", "throughput", "X", "K-OS02-014", "单位时间内完成的作业/进程数。", "与平均周转不同；可冲突。", "X=N/T。", "SRC-001#3.1"),
    ("T-OS02-126", "全局队列", "global queue", "", "K-OS02-015", "所有核共享一个就绪队列，空闲核从队首取任务。", "负载均衡好、锁竞争与亲和性差。", "多核共享 runqueue。", "SRC-002#Ch.10"),
    ("T-OS02-127", "每核队列", "per-core queue", "", "K-OS02-015", "每个核维护自己的就绪队列，任务初始分配到某核。", "亲和性好、需周期负载均衡。", "per-CPU runqueue。", "SRC-002#Ch.10"),
    ("T-OS02-128", "软亲和", "soft affinity", "", "K-OS02-015", "尽量把任务留在上次运行的核，但不强制。", "与硬亲和不同；仍可迁移。", "优先原核。", "SRC-002#Ch.10"),
    ("T-OS02-129", "硬亲和", "hard affinity", "", "K-OS02-015", "用亲和掩码限定任务只能在某些核上运行。", "局部性强但可能负载不均。", "taskset 绑核。", "SRC-002#Ch.10"),
    ("T-OS02-130", "成组调度", "gang scheduling", "", "K-OS02-015", "把需要协同的一组任务同时分派到多个核，避免部分运行导致同步空转。", "可能降低核利用率。", "MPI 组同时调度。", "SRC-002#Ch.10"),
    ("T-OS02-131", "加速比", "speedup", "S", "K-OS02-015", "单核时间与 N 核时间之比，S=T1/TN。", "受串行比例限制；非线性。", "Amdahl。", "ORIGINAL_DERIVATION"),
    ("T-OS02-132", "makespan", "makespan", "", "K-OS02-015", "一组任务从开始到全部完成的时间。", "不等于平均周转；是最后完成时刻。", "四任务两核 5。", "ORIGINAL_DERIVATION"),
    ("T-OS02-133", "最长处理时间优先", "Longest Processing Time first", "LPT", "K-OS02-015", "按任务时间降序贪心放到最早空闲核的列表调度启发式。", "不是最优；最坏比 4/3−1/(3m)。", "5,5,3,1 → 8。", "ORIGINAL_DERIVATION"),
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
    card("FC-OS02-011-01", "K-OS02-011", "本包优先级数值方向？", "数值越小优先级越高；题面相反则按题面重算。", ["优先级", "高频"]),
    card("FC-OS02-011-02", "K-OS02-011", "抢占与非抢占优先级的分界？", "新到达是否比较优先级并立即切换；非抢占只在终止/阻塞时选。", ["抢占", "辨析"]),
    card("FC-OS02-011-03", "K-OS02-011", "线性老化的等待上界？", "W≤(p_i−p_min)Δt；本包 p_min=0。", ["老化", "公式"]),
    card("FC-OS02-011-04", "K-OS02-011", "优先级反转的三条件？", "共享锁、可抢占、M 的优先级介于 H 与 L 之间。", ["反转", "高频"]),
    card("FC-OS02-011-05", "K-OS02-011", "继承是永久提升吗？", "不是；L 释放锁后恢复原优先级。", ["继承", "易错"]),
    card("FC-OS02-011-06", "K-OS02-011", "同优先级为什么必须 tie-break？", "否则执行顺序与平均等待不唯一。", ["tie-break", "易错"]),
    card("FC-OS02-012-01", "K-OS02-012", "RR 的抢占点在哪里？", "时间片到期；新到达只入队。", ["RR", "高频"]),
    card("FC-OS02-012-02", "K-OS02-012", "RR 响应上界？", "W_resp≤nq；非紧界。", ["响应", "公式"]),
    card("FC-OS02-012-03", "K-OS02-012", "RR 何时退化为 FCFS？", "q≥max p_i 时顺序等于 FCFS。", ["退化", "定理"]),
    card("FC-OS02-012-04", "K-OS02-012", "q 越大平均等待越小吗？", "不是；平均等待对 q 非单调，D1 q=7 比 q=8 差。", ["非单调", "易错"]),
    card("FC-OS02-012-05", "K-OS02-012", "q→0 的代价？", "切换频繁，U=q/(q+c)→0，有效工作趋近 0。", ["时间片", "极限"]),
    card("FC-OS02-012-06", "K-OS02-012", "同一时刻新到达与到期如何入队？", "本包约定新到达先入队、到期者后入队；题面相反则重算。", ["队列约定", "易错"]),
    card("FC-OS02-013-01", "K-OS02-013", "MLQ 与 MLFQ 的核心区别？", "MLQ 固定归属；MLFQ 按行为动态迁移。", ["MLQ", "MLFQ", "高频"]),
    card("FC-OS02-013-02", "K-OS02-013", "本包 MLFQ 的 6 条规则？", "高队列优先、同队列 FIFO、新进程 Q0、用完降级、让出保持、周期提升。", ["规则", "记忆"]),
    card("FC-OS02-013-03", "K-OS02-013", "提升周期 B 给出什么上界？", "最低队列单次连续等待≤B；不是完成时间上界。", ["提升", "公式"]),
    card("FC-OS02-013-04", "K-OS02-013", "配额如何修复钻空子？", "按当前队列累计使用量降级，而不是看本次是否用完。", ["配额", "机制"]),
    card("FC-OS02-013-05", "K-OS02-013", "MLFQ 有标准实现吗？", "没有；队列数、q、B、配额因系统而异，题面必须给规则。", ["实现", "易错"]),
    card("FC-OS02-013-06", "K-OS02-013", "提升后还会降级吗？", "会；提升只回 Q0，用完片仍按 R4 降级。", ["提升", "易错"]),
    card("FC-OS02-014-01", "K-OS02-014", "四指标定义？", "T=C−A；W=T−p；R=S0−A；T_w=T/p。", ["指标", "高频"]),
    card("FC-OS02-014-02", "K-OS02-014", "平均周转与平均等待的关系？", "固定作业集下 Tbar=Wbar+pbar。", ["平均", "公式"]),
    card("FC-OS02-014-03", "K-OS02-014", "带权周转为什么对短作业敏感？", "分母 p 小，同样延迟被放大。", ["带权", "辨析"]),
    card("FC-OS02-014-04", "K-OS02-014", "Smith 规则的条件？", "同时到达、非抢占、单机、目标 ΣwC；按 p/w 升序。", ["Smith", "条件"]),
    card("FC-OS02-014-05", "K-OS02-014", "Little 定律？", "L=λW；需稳态/长窗口。", ["Little", "公式"]),
    card("FC-OS02-014-06", "K-OS02-014", "响应与等待何时相等？", "非抢占、无阻塞的简单模型；抢占式通常 R≤W。", ["响应", "易错"]),
    card("FC-OS02-015-01", "K-OS02-015", "全局队列与每核队列的权衡？", "全局均衡好但锁竞争/亲和差；每核亲和好但需均衡。", ["多核", "高频"]),
    card("FC-OS02-015-02", "K-OS02-015", "软亲和与硬亲和？", "软是尽量留原核；硬是掩码限定只能某些核。", ["亲和", "辨析"]),
    card("FC-OS02-015-03", "K-OS02-015", "Amdahl 公式与上限？", "S=1/(s+(1−s)/N)；上限 1/s。", ["Amdahl", "公式"]),
    card("FC-OS02-015-04", "K-OS02-015", "makespan 下界？", "max(max p_i, Σp_i/m)；不一定可达。", ["下界", "公式"]),
    card("FC-OS02-015-05", "K-OS02-015", "LPT 的最坏比？", "4/3−1/(3m)；是最坏比，不是平均比。", ["LPT", "定理"]),
    card("FC-OS02-015-06", "K-OS02-015", "成组调度解决什么问题？", "协同任务部分运行导致同步空转；代价是整组等待。", ["成组", "机制"]),
]

p = ROOT / "review/flashcards.jsonl"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CARDS) + "\n", encoding="utf-8")

print("formulas", len(FORMULAS), "examples", len(EXAMPLES), "terms", len(TERMS), "misconceptions", len(MIS), "cards", len(CARDS))
