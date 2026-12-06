"""K-OS02-013 多级反馈队列。"""
from __future__ import annotations


def boost_wait_bound(boost_period: float) -> float:
    """F-OS02-013：W_boost <= B。"""
    if boost_period <= 0:
        raise ValueError("B 必须为正")
    return boost_period


def cumulative_quantum(quanta: list[float], k: int) -> float:
    """F-OS02-013b：Q_k = sum(q_0..q_k)。"""
    if not quanta or k < 0 or k >= len(quanta) or any(q <= 0 for q in quanta):
        raise ValueError("时间片数组/级号非法")
    return sum(quanta[:k+1])


def should_demote(used: float, quota: float) -> bool:
    """F-OS02-013c：u_i(t) >= quota 时降级。"""
    if used < 0 or quota <= 0:
        raise ValueError("已用/配额非法")
    return used >= quota
