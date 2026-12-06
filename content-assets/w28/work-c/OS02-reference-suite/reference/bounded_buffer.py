"""K-OS02-004 有界缓冲的确定性参考模型。

不启动真实线程；用操作序列模拟发送/接收、满时阻塞与腾位后重试。
"""
from __future__ import annotations

from collections import deque


class BoundedBuffer:
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity 必须为正")
        self.capacity = capacity
        self._items: deque[str] = deque()
        self.blocked_sends = 0
        self.blocked_receives = 0

    def __len__(self) -> int:
        return len(self._items)

    def send(self, item: str, block: bool = True) -> bool:
        if len(self._items) >= self.capacity:
            self.blocked_sends += 1
            return False
        self._items.append(item)
        return True

    def receive(self, block: bool = True) -> str | None:
        if not self._items:
            self.blocked_receives += 1
            return None
        return self._items.popleft()


def simulate_sequence(capacity: int, operations: str, item_prefix: str = "M") -> dict:
    """按 S/R 字符串模拟；S 满时进入 pending，R 腾位后按 FIFO 重试。"""
    buf = BoundedBuffer(capacity)
    pending: list[str] = []
    first_blocked = None
    blocked = 0
    for idx, op in enumerate(operations, 1):
        if op == "S":
            item = f"{item_prefix}{idx}"
            if not buf.send(item):
                blocked += 1
                if first_blocked is None:
                    first_blocked = idx
                pending.append(item)
        elif op == "R":
            buf.receive()
            if pending and len(buf) < buf.capacity:
                buf.send(pending.pop(0))
        else:
            raise ValueError(f"未知操作: {op}")
    return {
        "final_count": len(buf),
        "first_blocked_send": first_blocked,
        "blocked_sends": blocked,
        "pending": len(pending),
        "capacity": capacity,
        "operations": operations,
    }
