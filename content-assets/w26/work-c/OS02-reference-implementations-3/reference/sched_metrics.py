"""K-OS02-007 调度指标与内存约束。"""
from __future__ import annotations


def utilization(busy_time: float, window: float) -> float:
    """F-OS02-007：U = B/T * 100%。"""
    if window <= 0 or busy_time < 0 or busy_time > window:
        raise ValueError("窗口必须为正，忙碌时间必须在 [0,T]")
    return busy_time / window * 100.0


def throughput(completed: int, window: float) -> float:
    """F-OS02-007：X = N/T。"""
    if window <= 0 or completed < 0:
        raise ValueError("窗口必须为正，完成数不能为负")
    return completed / window


def effective_utilization(busy_time: float, switch_time: float, window: float) -> float:
    """F-OS02-007b：Ueff = (B-Cs)/T。"""
    if window <= 0 or busy_time < 0 or switch_time < 0 or switch_time > busy_time:
        raise ValueError("参数非法")
    return (busy_time - switch_time) / window * 100.0


def memory_increment(capacity: int, current: int) -> int:
    """F-OS02-007c：DeltaN <= M-N。"""
    if capacity < 0 or current < 0:
        raise ValueError("容量/当前数不能为负")
    return max(0, capacity - current)
