# HANDOFF · W27 / OS02 011–015

## 1 读什么

1. `reference/priority_sched.py`：011 的老化/继承。
2. `reference/rr_sched.py`：012 的三个函数。
3. `reference/mlfq_sched.py`：013 的 B/Q/配额。
4. `reference/metrics.py`：014 的四指标/Little/Smith。
5. `reference/multicore.py`：015 的 Amdahl/makespan/LPT。

## 2 验收

- 测试全绿。
- 12/0/100 →1200；12,350,100→9；min(5,2)=2。
- q=(1,2,4),k=2→7；R=20,n=5→q=4。
- s=.2,N=4→2.5，上限 5；[3,3,2,2],m=2→5；m=3 LPT 11/9。

## 3 不要做

不把 15/15 当验收；不跳过代码与公式评审；不改 main。
