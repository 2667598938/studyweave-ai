"""K-OS02-003 fork 计数与僵尸 PID 约束。"""
from __future__ import annotations


def process_count(forks: int) -> int:
    """F-OS02-003：Nn = 2^n。"""
    if forks < 0:
        raise ValueError("fork 次数不能为负")
    return 2 ** forks


def new_processes(forks: int) -> int:
    """F-OS02-003：Nnew = 2^n - 1。"""
    return process_count(forks) - 1


def printf_calls(n: int) -> int:
    """F-OS02-003b：Cn = 2^n - 1（每轮先 printf 再 fork）。"""
    if n < 0:
        raise ValueError("循环轮数不能为负")
    return 2 ** n - 1


def live_capacity(pid_total: int, occupied_pids: int) -> int:
    """F-OS02-003c：Nlive <= Npid - N，含僵尸占用。"""
    if pid_total < 0 or occupied_pids < 0:
        raise ValueError("PID 数不能为负")
    return max(0, pid_total - occupied_pids)
