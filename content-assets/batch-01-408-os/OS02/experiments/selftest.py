# -*- coding: utf-8 -*-
"""OS02 参考实现自检：断言全部来自正文或 answers.json 的已知结果。

运行：python selftest.py
失败时以非零退出码结束；不产生"测试通过"以外的结论。
"""

from __future__ import annotations

import math
import sys

import quant_models as qm
import scheduler_sim as s

CASES = []


def check(name: str, actual, expected, tol: float = 1e-9) -> None:
    ok = abs(actual - expected) <= tol if isinstance(expected, float) else actual == expected
    CASES.append((name, actual, expected, ok))


def main() -> int:
    d1_fcfs = s.fcfs(s.DATASETS["D1"])
    d1_sjf = s.sjf_nonpreemptive(s.DATASETS["D1"])
    d2_fcfs = s.fcfs(s.DATASETS["D2"])
    d2_srtf = s.srtf(s.DATASETS["D2"])
    d2_sjf = s.sjf_nonpreemptive(s.DATASETS["D2"])
    d2_rr2 = s.round_robin(s.DATASETS["D2"], 2)
    d3_prio = s.priority_nonpreemptive(s.DATASETS["D3"])
    d4_sjf = s.sjf_nonpreemptive(s.DATASETS["D4"])
    d4_hrrn = s.hrrn(s.DATASETS["D4"])
    d5_mlfq = s.mlfq(s.DATASETS["D5"])
    d1_rr8 = s.round_robin(s.DATASETS["D1"], 8)

    check("D1 FCFS 平均等待", d1_fcfs["avg_waiting"], 8.5)
    check("D1 FCFS 平均周转", d1_fcfs["avg_turnaround"], 12.25)
    check("D1 SJF 平均等待", d1_sjf["avg_waiting"], 2.75)
    check("D1 SJF 平均周转", d1_sjf["avg_turnaround"], 6.5)
    check("D2 FCFS 平均等待", d2_fcfs["avg_waiting"], 4.75)
    check("D2 SRTF 平均等待", d2_srtf["avg_waiting"], 3.0)
    check("D2 SJF 平均等待", d2_sjf["avg_waiting"], 4.0)
    check("D2 RR(q=2) 平均等待", d2_rr2["avg_waiting"], 5.0)
    check("D3 优先级 平均等待", d3_prio["avg_waiting"], 8 / 3, tol=1e-3)
    check("D4 SJF 平均等待", d4_sjf["avg_waiting"], 5 / 3, tol=1e-3)
    check("D4 HRRN 平均等待", d4_hrrn["avg_waiting"], 8 / 3, tol=1e-3)
    check("D5 MLFQ P1 完成", d5_mlfq["metrics"][0]["completion"], 10)
    check("D5 MLFQ P2 完成", d5_mlfq["metrics"][1]["completion"], 6)
    check("D5 MLFQ P3 完成", d5_mlfq["metrics"][2]["completion"], 8)
    check("D5 MLFQ 平均等待", d5_mlfq["avg_waiting"], 2.0)
    check("D1 RR(q=8) 等价 FCFS", [tuple(x) for x in d1_rr8["segments"]], [tuple(x) for x in d1_fcfs["segments"]])
    check("q>=max p 时响应=等待", d1_rr8["avg_response"], d1_rr8["avg_waiting"])

    check("PCB 容量 16MiB", qm.pcb_capacity(16 * qm.MiB, 1 * qm.KiB, 8 * qm.KiB)["N_max"], 1820)
    check("PCB 余量", qm.pcb_capacity(16 * qm.MiB, 1 * qm.KiB, 8 * qm.KiB)["residual_bytes"], 4 * qm.KiB)
    check("切换利用率", qm.context_overhead(10, 0.2)["utilization"], 0.980392)
    check("切换开销", qm.context_overhead(10, 0.2)["overhead_ratio"], 0.019608)
    check("最小时间片 5%", qm.context_overhead(10, 0.2)["min_q_for_alpha"]["0.05"], 3.8)
    check("Amdahl 4 核", qm.amdahl(0.2, 4)["speedup"], 2.5)
    check("Amdahl 上限", qm.amdahl(0.2, 4)["limit"], 5.0)
    check("fork 3 次", qm.fork_tree(3)["total_processes"], 8)
    check("线程内存比", qm.thread_memory(100, 4096, 8, 1024)["ratio"], 4.8148)
    check("消息复制毫秒", qm.message_copy_time(1, 10, 2)["milliseconds"], 0.195312)
    check("Little 定律", qm.little_law(3, 4)["L"], 12.0)
    check("makespan 下界 3322", qm.makespan_bound([3, 3, 2, 2], 2)["lower_bound"], 5.0)
    check("makespan 下界 5531", qm.makespan_bound([5, 5, 3, 1], 2)["lower_bound"], 7.0)

    # 负例：必须抛出异常
    negatives = 0
    for fn, args in [
        (s.round_robin, (s.DATASETS["D1"], 0)),
        (s.fcfs, ([],)),
        (s.fcfs, ([s.Proc("A", 0, 1), s.Proc("A", 0, 1)],)),
        (qm.pcb_capacity, (1024, 0, 0)),
        (qm.amdahl, (0.2, 0)),
    ]:
        try:
            fn(*args)
        except (ValueError, ZeroDivisionError):
            negatives += 1

    failed = [c for c in CASES if not c[3]]
    for name, actual, expected, ok in CASES:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: actual={actual} expected={expected}")
    print(f"[INFO] 负例捕获 {negatives}/5")
    if negatives != 5:
        print("[FAIL] 负例未全部捕获")
        return 1
    if failed:
        print(f"[FAIL] {len(failed)} 项断言失败")
        return 1
    print(f"[PASS] {len(CASES)} 项断言全部通过（仅证明参考实现与正文数值一致，不证明教学正确性）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
