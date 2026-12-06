"""K-OS02-011 优先级、老化与继承。"""
from __future__ import annotations


def aging_wait_bound(initial_priority: int, min_priority: int, delta: float) -> float:
    """F-OS02-011：W_i <= (p_i-p_min)*Delta t。"""
    if min_priority < 0 or initial_priority < min_priority or delta <= 0:
        raise ValueError("优先级/Δ 参数非法")
    return (initial_priority - min_priority) * delta


def effective_priority(initial_priority: int, waited: float, delta: float, min_priority: int = 0) -> int:
    """F-OS02-011b：p_eff = max(p_min, p_i - floor(waited/Δ))。"""
    if waited < 0 or delta <= 0 or initial_priority < min_priority:
        raise ValueError("等待/Δ/优先级非法")
    return max(min_priority, initial_priority - int(waited // delta))


def inherit_priority(low: int, high: int) -> int:
    """F-OS02-011c：p_L' = min(p_L, p_H)。"""
    return min(low, high)
