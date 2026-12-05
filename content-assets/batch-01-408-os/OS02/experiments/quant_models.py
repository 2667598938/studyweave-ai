# -*- coding: utf-8 -*-
"""StudyWeave OS02 量化模型：仅做确定性算术，不连接真实系统。

每个模型都在正文中有对应公式编号；本文件用于复算，不作为实测数据。
"""

from __future__ import annotations

import json

KiB = 1024
MiB = 1024 * 1024


def pcb_capacity(K_bytes: int, pcb_bytes: int, kstack_bytes: int) -> dict:
    per = pcb_bytes + kstack_bytes
    if per <= 0:
        raise ValueError("单进程开销必须为正")
    n = K_bytes // per
    return {
        "K_bytes": K_bytes,
        "per_process_bytes": per,
        "N_max": n,
        "residual_bytes": K_bytes - n * per,
    }


def context_overhead(q_ms: float, c_ms: float) -> dict:
    if q_ms <= 0 or c_ms < 0:
        raise ValueError("q 必须为正、c 必须非负")
    u = q_ms / (q_ms + c_ms)
    eta = c_ms / (q_ms + c_ms)
    return {
        "q_ms": q_ms,
        "c_ms": c_ms,
        "utilization": round(u, 6),
        "overhead_ratio": round(eta, 6),
        "min_q_for_alpha": {
            str(a): round(c_ms * (1 - a) / a, 6) for a in (0.01, 0.02, 0.05, 0.10)
        },
    }


def amdahl(s: float, n: int) -> dict:
    if not (0 <= s <= 1) or n < 1:
        raise ValueError("s 必须在 [0,1]、n 必须 >=1")
    speedup = 1 / (s + (1 - s) / n)
    return {"s": s, "n": n, "speedup": round(speedup, 6), "limit": None if s == 0 else round(1 / s, 6)}


def fork_tree(n: int) -> dict:
    if n < 0:
        raise ValueError("fork 次数不能为负")
    return {"fork_calls": n, "total_processes": 2**n, "descendants": 2**n - 1}


def thread_memory(n: int, img_kib: int, pt_kib: int, stack_kib: int) -> dict:
    if n < 1:
        raise ValueError("线程数必须 >=1")
    proc_per_thread = n * (img_kib + pt_kib + stack_kib)
    threads = img_kib + pt_kib + n * stack_kib
    return {
        "N": n,
        "process_per_thread_KiB": proc_per_thread,
        "threads_in_one_process_KiB": threads,
        "ratio": round(proc_per_thread / threads, 4),
    }


def message_copy_time(total_mib: float, bandwidth_gibs: float, copies: int = 2) -> dict:
    if total_mib <= 0 or bandwidth_gibs <= 0:
        raise ValueError("数据量与带宽必须为正")
    seconds = copies * total_mib / (bandwidth_gibs * 1024)
    return {
        "total_MiB": total_mib,
        "bandwidth_GiB_s": bandwidth_gibs,
        "copies": copies,
        "seconds": round(seconds, 9),
        "milliseconds": round(seconds * 1000, 6),
    }


def little_law(rate_per_s: float, residence_s: float) -> dict:
    if rate_per_s <= 0 or residence_s <= 0:
        raise ValueError("到达率与停留时间必须为正")
    return {"lambda_per_s": rate_per_s, "W_s": residence_s, "L": round(rate_per_s * residence_s, 6)}


def makespan_bound(tasks: list[int], m: int) -> dict:
    if m < 1 or any(t <= 0 for t in tasks):
        raise ValueError("核数必须 >=1、任务时间必须为正")
    total = sum(tasks)
    return {
        "tasks": tasks,
        "m": m,
        "max_task": max(tasks),
        "average_load": round(total / m, 6),
        "lower_bound": max(max(tasks), total / m),
        "total": total,
    }


def main() -> dict:
    return {
        "pcb_capacity_16MiB": pcb_capacity(16 * MiB, 1 * KiB, 8 * KiB),
        "context_q10_c0_2": context_overhead(10, 0.2),
        "context_q1_c0_2": context_overhead(1, 0.2),
        "amdahl_s0_2": [amdahl(0.2, n) for n in (1, 2, 4, 8, 16, 1000)],
        "fork_tree_n3": fork_tree(3),
        "thread_memory_100": thread_memory(100, 4096, 8, 1024),
        "message_1MiB": message_copy_time(1, 10, 2),
        "little_law": little_law(3, 4),
        "makespan_3322_m2": makespan_bound([3, 3, 2, 2], 2),
        "makespan_5531_m2": makespan_bound([5, 5, 3, 1], 2),
    }


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=2))
