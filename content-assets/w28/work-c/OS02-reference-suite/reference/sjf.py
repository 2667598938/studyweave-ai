"""K-OS02-009 短作业优先、指数平均与 SRTF。"""
from __future__ import annotations


def sjf_waiting_times(bursts: list[float]) -> dict:
    """SJF：按运行时间升序，等待为前缀和。"""
    if not bursts or any(p <= 0 for p in bursts):
        raise ValueError("运行时间必须为正")
    order = sorted(range(len(bursts)), key=lambda i: bursts[i])
    waits = []
    t = 0.0
    for i in order:
        waits.append((i, t))
        t += bursts[i]
    avg = sum(w for _, w in waits) / len(waits)
    return {"order": order, "waits": waits, "avg_wait": avg}


def exponential_average(previous: float, observed: float, alpha: float) -> float:
    """F-OS02-009b：tau_{n+1}=alpha*t_n+(1-alpha)*tau_n。"""
    if previous < 0 or observed < 0 or not (0 <= alpha <= 1):
        raise ValueError("参数越界")
    return alpha * observed + (1 - alpha) * previous


def srtf_remaining(burst: float, elapsed: float) -> float:
    """F-OS02-009c：r_i(t)=max(0, p_i-(t-S_i))。"""
    if burst <= 0 or elapsed < 0:
        raise ValueError("运行时间必须为正，已运行时间不能为负")
    return max(0.0, burst - elapsed)


def srtf_select(processes: list[dict], t: float) -> str:
    """在已到达进程中选剩余时间最小者；并列取先到达者。"""
    ready = [p for p in processes if p["arrival"] <= t and p.get("remaining", p["burst"]) > 0]
    if not ready:
        raise ValueError("没有可运行进程")
    best = min(ready, key=lambda p: (p.get("remaining", p["burst"]), p["arrival"], p["id"]))
    return best["id"]
