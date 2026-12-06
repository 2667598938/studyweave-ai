"""K-OS02-012 时间片轮转。"""
from __future__ import annotations


def response_bound(n: int, quantum: float) -> float:
    """F-OS02-012：W_resp <= nq。"""
    if n <= 0 or quantum <= 0:
        raise ValueError("进程数/时间片必须为正")
    return n * quantum


def degrades_to_fcfs(quantum: float, max_burst: float) -> bool:
    """F-OS02-012b：q >= max p_i 时 RR 顺序等于 FCFS。"""
    if quantum <= 0 or max_burst <= 0:
        raise ValueError("时间片/最长作业必须为正")
    return quantum >= max_burst


def max_quantum_for_response(response_max: float, n: int) -> float:
    """F-OS02-012c：q <= R_max / n。"""
    if response_max <= 0 or n <= 0:
        raise ValueError("响应上界/进程数必须为正")
    return response_max / n
