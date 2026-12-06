"""K-OS02-006 上下文切换开销与时间片。"""
from __future__ import annotations
import math


def utilization(quantum: float, switch_cost: float) -> float:
    """F-OS02-006：U = q/(q+c)。"""
    if quantum <= 0 or switch_cost < 0:
        raise ValueError("q 必须为正，c 不能为负")
    return quantum / (quantum + switch_cost)


def overhead_ratio(quantum: float, switch_cost: float) -> float:
    """F-OS02-006：eta = c/(q+c) = 1-U。"""
    return 1.0 - utilization(quantum, switch_cost)


def switch_frequency(quantum: float, switch_cost: float) -> float:
    """F-OS02-006b：f = 1/(q+c)。"""
    if quantum <= 0 or switch_cost < 0:
        raise ValueError("q 必须为正，c 不能为负")
    return 1.0 / (quantum + switch_cost)


def min_quantum(switch_cost: float, max_overhead: float) -> int:
    """F-OS02-006c：qmin = ceil(c(1-alpha)/alpha)。"""
    if switch_cost <= 0 or not (0 < max_overhead < 1):
        raise ValueError("c 必须为正，alpha 必须在 (0,1)")
    return math.ceil(switch_cost * (1 - max_overhead) / max_overhead)
