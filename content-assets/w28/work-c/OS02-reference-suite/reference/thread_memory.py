"""K-OS02-005 线程地址空间、内核线程上界与完美并行上界。"""
from __future__ import annotations


def thread_address_space(n: int, stack_bytes: int, guard_bytes: int, shared_bytes: int) -> int:
    """F-OS02-005：Mth = n*(stack+guard) + shared。"""
    if n < 0 or stack_bytes <= 0 or guard_bytes < 0 or shared_bytes < 0:
        raise ValueError("线程/内存参数非法")
    return n * (stack_bytes + guard_bytes) + shared_bytes


def thread_capacity(kernel_bytes: int, per_thread_bytes: int) -> int:
    """F-OS02-005b：nmax = floor(Kt/u)。"""
    if kernel_bytes < 0 or per_thread_bytes <= 0:
        raise ValueError("内核内存/单线程开销非法")
    return kernel_bytes // per_thread_bytes


def speedup_bound(n: int, p: int) -> int:
    """F-OS02-005c：S <= min(n, p)。"""
    if n < 0 or p <= 0:
        raise ValueError("线程数/核数非法")
    return min(n, p)
