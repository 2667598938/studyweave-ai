"""K-OS02-001 进程控制块与内核栈的内存上界。"""
from __future__ import annotations


def max_processes(resident_bytes: int, pcb_bytes: int, kernel_stack_bytes: int) -> int:
    """F-OS02-001：Nmax = floor(K / (s + k))。"""
    if resident_bytes < 0 or pcb_bytes <= 0 or kernel_stack_bytes <= 0:
        raise ValueError("内存与单进程开销必须为正")
    return resident_bytes // (pcb_bytes + kernel_stack_bytes)


def pid_capacity(bits: int, reserved: int = 0) -> int:
    """F-OS02-001b：Npid = 2^b - r。"""
    if bits <= 0 or reserved < 0 or reserved >= 2 ** bits:
        raise ValueError("位宽/保留数越界")
    return 2 ** bits - reserved


def pcb_ratio(pcb_total_bytes: int, resident_bytes: int) -> float:
    """F-OS02-001c：eta = K/M * 100%。"""
    if resident_bytes <= 0 or pcb_total_bytes < 0:
        raise ValueError("内存总量必须为正")
    return pcb_total_bytes / resident_bytes * 100.0
