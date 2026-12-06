"""K-OS02-014 调度指标与 Little 定律。"""
from __future__ import annotations


def turnaround(completion: float, arrival: float) -> float:
    """F-OS02-014：T=C-A。"""
    if completion < arrival:
        raise ValueError("完成不能早于到达")
    return completion - arrival


def waiting(turnaround_time: float, burst: float) -> float:
    """F-OS02-014：W=T-p（无阻塞）。"""
    if burst <= 0 or turnaround_time < burst:
        raise ValueError("运行时间非法")
    return turnaround_time - burst


def response(first_start: float, arrival: float) -> float:
    """F-OS02-014：R=S_i0-A。"""
    if first_start < arrival:
        raise ValueError("首次开始不能早于到达")
    return first_start - arrival


def weighted_turnaround(turnaround_time: float, burst: float) -> float:
    """F-OS02-014：T_w=T/p。"""
    if burst <= 0:
        raise ValueError("运行时间必须为正")
    return turnaround_time / burst


def little_law(arrival_rate: float, avg_time_in_system: float) -> float:
    """F-OS02-014b：L=lambda*W。"""
    if arrival_rate < 0 or avg_time_in_system < 0:
        raise ValueError("参数不能为负")
    return arrival_rate * avg_time_in_system


def smith_order(bursts: list[float], weights: list[float]) -> list[int]:
    """F-OS02-014c：按 p_i/w_i 升序。"""
    if len(bursts) != len(weights) or not bursts or any(p <= 0 for p in bursts) or any(w <= 0 for w in weights):
        raise ValueError("p/w 数组非法")
    return sorted(range(len(bursts)), key=lambda i: bursts[i] / weights[i])
