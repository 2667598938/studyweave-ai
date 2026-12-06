# DS02 链式存储概念对比

## 单链表 vs 双链表 vs 循环链表

| 维度 | 单链表 | 双链表 | 循环单链表 |
|---|---|---|---|
| 结点指针 | next | prev+next | next |
| 尾结点 next | NULL | NULL/哨兵 | 指向头/首元 |
| 已知 p 后插 | O(1) | O(1) | O(1) |
| 已知 p 前插 | O(n) 找前驱 | O(1) | O(n) 找前驱 |
| 已知 p 删当前 | O(n) 找前驱 | O(1) | O(n) 找前驱 |
| 头插/头删 | O(1) | O(1) | O(1)（有 rear） |
| 尾插 | O(1)（有 tail） | O(1)（有 tail/哨兵） | O(1)（有 rear） |
| 尾删 | O(n) | O(1)（有 prev） | O(n) |
| 合并两表 | O(n) 找尾 | O(n) 找尾 | O(1)（有 rear） |
| 遍历终止 | p==NULL | p==NULL/哨兵 | 回到起点 |
| 反向遍历 | 不支持 | 支持 | 单环不支持 |

## 构造方法

| 方法 | 次序 | 关键指针 | 复杂度 |
|---|---|---|---|
| 头插 | 与输入相反 | s->next=head->next; head->next=s | O(n) |
| 尾插 | 与输入相同 | tail->next=s; tail=s | O(n) |
| 不维护 tail 的尾插 | 与输入相同 | 每次从头找尾 | O(n^2) |

## 插入/删除指针口径

| 操作 | 单链表 | 双链表 |
|---|---|---|
| 后插 | s->next=p->next; p->next=s | s->prev=p; s->next=p->next; p->next->prev=s; p->next=s |
| 前插 | 找前驱 pre; s->next=p; pre->next=s | s->prev=p->prev; s->next=p; p->prev->next=s; p->prev=s |
| 删后继 | q=p->next; p->next=q->next; free(q) | 若 q=p->next：q->prev->next=q->next; q->next->prev=q->prev |
| 删当前 | 找前驱 pre; pre->next=p->next | p->prev->next=p->next; p->next->prev=p->prev |

## 常见口径

| 说法 | 含义 | 易错 |
|---|---|---|
| 头结点 | dummy，data 不用 | 不是首元结点 |
| 首元结点 | 第一个元素结点 | 带头时是 head->next |
| 尾指针 | 指向尾结点 | 循环链表 rear->next 是头 |
| 空表（循环带头） | head->next==head | 不是 head==NULL |
