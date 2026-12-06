"""K-OS02-008 先来先服务。"""
from __future__ import annotations


def fcfs_simultaneous(bursts: list[float]) -> dict:
    """同时到达 FCFS：W_k=前缀和，C_k=前缀和。"""
    if not bursts or any(p <= 0 for p in bursts):
        raise ValueError("运行时间必须为正")
    waits, completions = [], []
    t = 0.0
    for p in bursts:
        waits.append(t)
        t += p
        completions.append(t)
    return {"waits": waits, "completions": completions,
            "avg_wait": sum(waits) / len(waits),
            "avg_turnaround": sum(completions) / len(completions)}


def fcfs_staggered(arrivals: list[float], bursts: list[float]) -> dict:
    """错峰到达 FCFS：S_k=max(A_k,C_{k-1})。"""
    if len(arrivals) != len(bursts) or not bursts:
        raise ValueError("到达/运行数组长度必须一致且非空")
    if any(a < 0 for a in arrivals) or any(p <= 0 for p in bursts):
        raise ValueError("到达时间不能为负，运行时间必须为正")
    starts, completions, waits = [], [], []
    prev_c = 0.0
    for a, p in zip(arrivals, bursts):
        s = max(a, prev_c)
        c = s + p
        starts.append(s); completions.append(c); waits.append(c - a - p)
        prev_c = c
    return {"starts": starts, "completions": completions, "waits": waits,
            "avg_wait": sum(waits) / len(waits)}


def head_wait_lower_bound(head_burst: float) -> float:
    """F-OS02-008c：后续作业等待不小于队首长作业运行时间。"""
    if head_burst <= 0:
        raise ValueError("队首长运行时间必须为正")
    return head_burst
