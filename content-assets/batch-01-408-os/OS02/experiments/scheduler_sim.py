# -*- coding: utf-8 -*-
"""StudyWeave OS02 教学实验参考实现：单处理器确定性调度模拟器。

用途：为 K-OS02-008..014 的知识点提供可复算的参考轨迹。
边界：单 CPU、单核、整数时间片、无 I/O、无随机、无优先级反转、无多处理器。
所有算法在文档中声明了打破平局的规则；换规则会改变结果，因此结果只在声明规则下有效。
本文件不是生产代码，也不进入平台运行时。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Callable, Iterable


@dataclass(frozen=True)
class Proc:
    pid: str
    arrival: int
    burst: int
    priority: int = 0  # 数值越小优先级越高

    def __post_init__(self):
        if self.arrival < 0 or self.burst <= 0:
            raise ValueError(f"非法进程参数: {self}")


@dataclass
class Metrics:
    pid: str
    arrival: int
    burst: int
    start: int
    completion: int

    @property
    def turnaround(self) -> int:
        return self.completion - self.arrival

    @property
    def waiting(self) -> int:
        return self.turnaround - self.burst

    @property
    def response(self) -> int:
        return self.start - self.arrival

    @property
    def weighted_turnaround(self) -> float:
        return self.turnaround / self.burst


Segment = tuple[int, int, str, str]  # (start, end, pid, level)


def _validate(procs: Iterable[Proc]) -> list[Proc]:
    lst = list(procs)
    if not lst:
        raise ValueError("进程集合为空")
    pids = [p.pid for p in lst]
    if len(set(pids)) != len(pids):
        raise ValueError("pid 重复")
    return sorted(lst, key=lambda p: (p.arrival, p.pid))


def _merge(segments: list[Segment]) -> list[Segment]:
    out: list[Segment] = []
    for s in segments:
        if out and out[-1][2] == s[2] and out[-1][3] == s[3] and out[-1][1] == s[0]:
            out[-1] = (out[-1][0], s[1], s[2], s[3])
        else:
            out.append(s)
    return out


def _metrics(procs: list[Proc], segments: list[Segment]) -> list[Metrics]:
    first: dict[str, int] = {}
    last: dict[str, int] = {}
    for s, e, pid, _lvl in segments:
        first.setdefault(pid, s)
        last[pid] = e
    return [
        Metrics(p.pid, p.arrival, p.burst, first[p.pid], last[p.pid]) for p in procs
    ]


def _summary(procs: list[Proc], segments: list[Segment]) -> dict:
    m = _metrics(procs, segments)
    return {
        "segments": [list(s) for s in segments],
        "metrics": [
            {
                "pid": x.pid,
                "arrival": x.arrival,
                "burst": x.burst,
                "start": x.start,
                "completion": x.completion,
                "turnaround": x.turnaround,
                "waiting": x.waiting,
                "response": x.response,
                "weighted_turnaround": round(x.weighted_turnaround, 4),
            }
            for x in m
        ],
        "avg_turnaround": round(sum(x.turnaround for x in m) / len(m), 4),
        "avg_waiting": round(sum(x.waiting for x in m) / len(m), 4),
        "avg_response": round(sum(x.response for x in m) / len(m), 4),
        "avg_weighted_turnaround": round(
            sum(x.weighted_turnaround for x in m) / len(m), 4
        ),
        "cpu_busy": sum(e - s for s, e, _p, _l in segments),
        "makespan": max(e for _s, e, _p, _l in segments),
    }


def fcfs(procs: Iterable[Proc]) -> dict:
    """非抢占，按到达时间；同时到达按 pid 字典序。"""
    ps = _validate(procs)
    t = 0
    segs: list[Segment] = []
    for p in ps:
        t = max(t, p.arrival)
        segs.append((t, t + p.burst, p.pid, "RUN"))
        t += p.burst
    return _summary(ps, _merge(segs))


def _pick_shortest(ready: list[Proc], remaining: dict[str, int]) -> Proc:
    return min(ready, key=lambda p: (remaining[p.pid], p.arrival, p.pid))


def sjf_nonpreemptive(procs: Iterable[Proc]) -> dict:
    """非抢占短作业优先；仅在 CPU 空闲时选择剩余时间最短者。"""
    ps = _validate(procs)
    remaining = {p.pid: p.burst for p in ps}
    done: set[str] = set()
    ready: list[Proc] = []
    t = 0
    idx = 0
    segs: list[Segment] = []
    while len(done) < len(ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            ready.append(ps[idx])
            idx += 1
        if not ready:
            t = ps[idx].arrival
            continue
        p = _pick_shortest(ready, remaining)
        ready.remove(p)
        segs.append((t, t + p.burst, p.pid, "RUN"))
        t += p.burst
        done.add(p.pid)
    return _summary(ps, _merge(segs))


def srtf(procs: Iterable[Proc]) -> dict:
    """抢占式最短剩余时间优先；每 1 个时间单位重新决策。"""
    ps = _validate(procs)
    remaining = {p.pid: p.burst for p in ps}
    ready: list[Proc] = []
    idx = 0
    t = 0
    segs: list[Segment] = []
    while any(remaining[p.pid] > 0 for p in ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            ready.append(ps[idx])
            idx += 1
        live = [p for p in ready if remaining[p.pid] > 0]
        if not live:
            t = ps[idx].arrival
            continue
        p = _pick_shortest(live, remaining)
        segs.append((t, t + 1, p.pid, "RUN"))
        remaining[p.pid] -= 1
        t += 1
    return _summary(ps, _merge(segs))


def hrrn(procs: Iterable[Proc]) -> dict:
    """非抢占高响应比优先；仅在 CPU 空闲时按 R=(W+S)/S 选择，R 大者优先。"""
    ps = _validate(procs)
    ready: list[Proc] = []
    idx = 0
    t = 0
    segs: list[Segment] = []
    completed: list[Proc] = []
    while len(completed) < len(ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            ready.append(ps[idx])
            idx += 1
        if not ready:
            t = ps[idx].arrival
            continue
        ratios = {p.pid: (t - p.arrival + p.burst) / p.burst for p in ready}
        p = max(ready, key=lambda q: (ratios[q.pid], -q.arrival, q.pid))
        ready.remove(p)
        segs.append((t, t + p.burst, p.pid, "RUN"))
        t += p.burst
        completed.append(p)
    return _summary(ps, _merge(segs))


def priority_nonpreemptive(procs: Iterable[Proc]) -> dict:
    ps = _validate(procs)
    ready: list[Proc] = []
    idx = 0
    t = 0
    segs: list[Segment] = []
    done = 0
    while done < len(ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            ready.append(ps[idx])
            idx += 1
        if not ready:
            t = ps[idx].arrival
            continue
        p = min(ready, key=lambda q: (q.priority, q.arrival, q.pid))
        ready.remove(p)
        segs.append((t, t + p.burst, p.pid, "RUN"))
        t += p.burst
        done += 1
    return _summary(ps, _merge(segs))


def priority_preemptive(procs: Iterable[Proc]) -> dict:
    """抢占式优先级：每单位时间重新决策，高优先级（数值小）抢占。"""
    ps = _validate(procs)
    remaining = {p.pid: p.burst for p in ps}
    ready: list[Proc] = []
    idx = 0
    t = 0
    segs: list[Segment] = []
    while any(remaining[p.pid] > 0 for p in ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            ready.append(ps[idx])
            idx += 1
        live = [p for p in ready if remaining[p.pid] > 0]
        if not live:
            t = ps[idx].arrival
            continue
        p = min(live, key=lambda q: (q.priority, q.arrival, q.pid))
        segs.append((t, t + 1, p.pid, "RUN"))
        remaining[p.pid] -= 1
        t += 1
    return _summary(ps, _merge(segs))


def round_robin(procs: Iterable[Proc], quantum: int) -> dict:
    """时间片轮转。

    约定 1：时间片用完的进程排到队尾，且同一时刻新到达的进程先入队、被抢占者后入队。
    约定 2：时间片内提前完成则立即调度；CPU 空闲时若队列非空不可能发生。
    约定 3：q 大于等于最大运行时间时退化为 FCFS（同到达次序）。
    """
    if quantum <= 0:
        raise ValueError("时间片必须为正整数")
    ps = _validate(procs)
    remaining = {p.pid: p.burst for p in ps}
    queue: list[Proc] = []
    idx = 0
    t = 0
    segs: list[Segment] = []
    while any(remaining[p.pid] > 0 for p in ps) or queue:
        # 同一时刻的到达先入队
        while idx < len(ps) and ps[idx].arrival <= t:
            queue.append(ps[idx])
            idx += 1
        if not queue:
            t = ps[idx].arrival
            continue
        p = queue.pop(0)
        run = min(quantum, remaining[p.pid])
        segs.append((t, t + run, p.pid, "RUN"))
        t += run
        remaining[p.pid] -= run
        if remaining[p.pid] == 0:
            continue
        # 切片到期：新到达者先入队，再把 p 放到队尾
        while idx < len(ps) and ps[idx].arrival <= t:
            queue.append(ps[idx])
            idx += 1
        queue.append(p)
    return _summary(ps, _merge(segs))


def mlfq(
    procs: Iterable[Proc],
    quanta: tuple[int, ...] = (1, 2, 4),
    boost_period: int = 8,
) -> dict:
    """三级反馈队列（规则显式声明，仅用于教学演示）。

    规则 1：新进程进入 Q0。
    规则 2：Q0 优先于 Q1，Q1 优先于 Q2。
    规则 3：同队列内按到达次序（FIFO）。
    规则 4：用完整个时间片则降一级（最低级不再降）；未用完即让出者保持原级。
    规则 5：每 boost_period 个时间单位把所有未完成进程提升到 Q0。
    注意：真实 MLFQ 的优先级提升、时间片与配额策略因系统而异，本实现不是标准实现。
    """
    ps = _validate(procs)
    remaining = {p.pid: p.burst for p in ps}
    level = {p.pid: 0 for p in ps}
    queues: list[list[Proc]] = [[] for _ in quanta]
    idx = 0
    t = 0
    segs: list[Segment] = []
    while any(remaining[p.pid] > 0 for p in ps):
        while idx < len(ps) and ps[idx].arrival <= t:
            queues[0].append(ps[idx])
            idx += 1
        live_levels = [i for i in range(len(quanta)) if queues[i]]
        if not live_levels:
            t = ps[idx].arrival
            continue
        lv = live_levels[0]
        p = queues[lv].pop(0)
        q = quanta[lv]
        run = min(q, remaining[p.pid])
        segs.append((t, t + run, p.pid, f"Q{lv}"))
        t += run
        remaining[p.pid] -= run
        # 提升点
        if boost_period > 0 and t % boost_period == 0:
            for i in range(1, len(quanta)):
                while queues[i]:
                    qp = queues[i].pop(0)
                    level[qp.pid] = 0
                    queues[0].append(qp)
        if remaining[p.pid] == 0:
            continue
        if run == q and lv < len(quanta) - 1:
            level[p.pid] = lv + 1
            queues[lv + 1].append(p)
        else:
            queues[lv].append(p)
    return _summary(ps, _merge(segs))


ALGOS: dict[str, Callable[..., dict]] = {
    "FCFS": fcfs,
    "SJF": sjf_nonpreemptive,
    "SRTF": srtf,
    "HRRN": hrrn,
    "PRIO_NP": priority_nonpreemptive,
    "PRIO_P": priority_preemptive,
    "RR1": lambda p: round_robin(p, 1),
    "RR2": lambda p: round_robin(p, 2),
    "RR4": lambda p: round_robin(p, 4),
    "MLFQ": mlfq,
}


DATASETS: dict[str, list[Proc]] = {
    # D1：同时到达，用于比较 FCFS 与 SJF 的平均等待时间
    "D1": [
        Proc("P1", 0, 8),
        Proc("P2", 0, 4),
        Proc("P3", 0, 2),
        Proc("P4", 0, 1),
    ],
    # D2：错峰到达，用于比较 FCFS/SJF/SRTF/HRRN/RR
    "D2": [
        Proc("P1", 0, 7),
        Proc("P2", 2, 4),
        Proc("P3", 4, 1),
        Proc("P4", 5, 4),
    ],
    # D3：优先级比较（数值越小越优先）
    "D3": [
        Proc("P1", 0, 4, 3),
        Proc("P2", 0, 3, 1),
        Proc("P3", 0, 2, 2),
    ],
    # D4：HRRN 与 SJF 在同一决策点的分歧
    "D4": [
        Proc("P1", 0, 5),
        Proc("P2", 1, 4),
        Proc("P3", 5, 1),
    ],
    # D5：多级反馈队列演示
    "D5": [
        Proc("P1", 0, 5),
        Proc("P2", 2, 3),
        Proc("P3", 6, 2),
    ],
}


def run_all() -> dict:
    out: dict[str, dict] = {}
    matrix = {
        "D1": ["FCFS", "SJF", "RR1", "RR2", "RR4"],
        "D2": ["FCFS", "SJF", "SRTF", "HRRN", "RR1", "RR2"],
        "D3": ["PRIO_NP", "PRIO_P", "FCFS"],
        "D4": ["SJF", "HRRN"],
        "D5": ["MLFQ"],
    }
    for ds, algos in matrix.items():
        out[ds] = {"processes": [p.__dict__ for p in DATASETS[ds]], "runs": {}}
        for name in algos:
            out[ds]["runs"][name] = ALGOS[name](DATASETS[ds])
    return out


if __name__ == "__main__":
    print(json.dumps(run_all(), ensure_ascii=False, indent=2))
