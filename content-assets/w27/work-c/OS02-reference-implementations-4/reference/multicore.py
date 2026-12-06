"""K-OS02-015 多处理器调度与 Amdahl。"""
from __future__ import annotations


def amdahl(serial_fraction: float, cores: int) -> float:
    """F-OS02-015：S(N)=1/(s+(1-s)/N)。"""
    if not (0 <= serial_fraction <= 1) or cores <= 0:
        raise ValueError("串行比例/核数非法")
    return 1.0 / (serial_fraction + (1 - serial_fraction) / cores)


def amdahl_limit(serial_fraction: float) -> float:
    """F-OS02-015：N->inf 时 S->1/s。"""
    if not (0 < serial_fraction <= 1):
        raise ValueError("串行比例必须在 (0,1]")
    return 1.0 / serial_fraction


def makespan_lower_bound(tasks: list[float], cores: int) -> float:
    """F-OS02-015b：max(max p_i, sum p_i/m)。"""
    if not tasks or any(p <= 0 for p in tasks) or cores <= 0:
        raise ValueError("任务/核数非法")
    return max(max(tasks), sum(tasks) / cores)


def lpt_ratio_bound(cores: int) -> float:
    """F-OS02-015c：4/3 - 1/(3m)。"""
    if cores <= 0:
        raise ValueError("核数必须为正")
    return 4/3 - 1/(3*cores)
