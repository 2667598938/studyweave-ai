"""K-OS02-010 高响应比优先。"""
from __future__ import annotations


def response_ratio(wait: float, service: float) -> float:
    """F-OS02-010：R=(W+S)/S=1+W/S。"""
    if wait < 0 or service <= 0:
        raise ValueError("等待不能为负，服务时间必须为正")
    return 1 + wait / service


def response_ratio_at(t: float, arrival: float, service: float) -> float:
    """F-OS02-010b：R_i(t)=1+(t-A_i)/S_i。"""
    if service <= 0 or t < arrival:
        raise ValueError("服务时间必须为正，t 不能早于到达")
    return response_ratio(t - arrival, service)


def select_max_ratio(candidates: list[dict], t: float) -> str:
    """选当前响应比最大的已到达进程；并列取先到达者。"""
    ready = [p for p in candidates if p["arrival"] <= t]
    if not ready:
        raise ValueError("没有已到达进程")
    best = max(ready, key=lambda p: (response_ratio_at(t, p["arrival"], p["service"]), -p["arrival"], p["id"]))
    return best["id"]


def max_wait_bound(total_service: float, service: float) -> float:
    """F-OS02-010c：W_i <= P-S_i。"""
    if total_service <= 0 or service <= 0 or service > total_service:
        raise ValueError("总工作量/服务时间非法")
    return total_service - service
