"""K-OS02-002 五态进程状态机。

教学模型只允许六条迁移：
NEW->READY, READY->RUNNING, RUNNING->BLOCKED,
BLOCKED->READY, RUNNING->READY, RUNNING->TERMINATED。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class State(str, Enum):
    NEW = "NEW"
    READY = "READY"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    TERMINATED = "TERMINATED"


LEGAL_TRANSITIONS = frozenset({
    (State.NEW, State.READY),
    (State.READY, State.RUNNING),
    (State.RUNNING, State.BLOCKED),
    (State.BLOCKED, State.READY),
    (State.RUNNING, State.READY),
    (State.RUNNING, State.TERMINATED),
})

EVENT_TARGET = {
    "create": State.READY,
    "dispatch": State.RUNNING,
    "preempt": State.READY,
    "block": State.BLOCKED,
    "wake": State.READY,
    "exit": State.TERMINATED,
}


class IllegalTransition(ValueError):
    """非法状态迁移。"""


@dataclass
class Process:
    pid: str
    state: State = State.NEW
    history: list[tuple[State, State]] = field(default_factory=list)

    def can_transition(self, target: State) -> bool:
        return (self.state, target) in LEGAL_TRANSITIONS

    def transition(self, target: State) -> "Process":
        if self.state is State.TERMINATED:
            raise IllegalTransition(f"{self.pid}: TERMINATED 不能再迁移")
        if not self.can_transition(target):
            raise IllegalTransition(f"{self.pid}: {self.state.value}->{target.value} 非法")
        self.history.append((self.state, target))
        self.state = target
        return self

    def apply_event(self, event: str) -> "Process":
        if event not in EVENT_TARGET:
            raise ValueError(f"未知事件: {event}")
        return self.transition(EVENT_TARGET[event])


def run_timeline(events: list[tuple[int, str]], pid: str = "P1") -> list[dict]:
    """按 (时刻, 事件) 序列运行，返回每次事件后的状态快照。"""
    p = Process(pid)
    out = []
    for t, event in events:
        p.apply_event(event)
        out.append({"t": t, "event": event, "state": p.state.value})
    return out
