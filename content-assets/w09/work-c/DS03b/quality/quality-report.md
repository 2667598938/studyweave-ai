# W09b · DS03 007–012 教学资源预设计质量报告

**批次**：W09b（DS03 中段 6 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`f3d8464` / `content-assets/w03/work-a/ds03-source-map.csv`
**分支**：`content/w09b-c-ds03b-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W09b 完成了 DS03 007–012 的**教学资源预设计**：
6 份动画分镜 + 6 份时间轴、6 份实验指导书 + 24 个参考用例 + 36 条验证要求、6 份视频脚本 + 12 份字幕、24 道原创题 + 24 条答案 + 24 条 rubric + 24 条提示、6 组测评关系、6 节点/38 边/0 pending、6 组三级提示 + 12 条错因诊断、15 条导入映射。

**这不是“DS03 已完成”**：只覆盖 007–012；Work B 的 DS03 正文/公式尚未推送；教材 §3.3/§3.4.2/§3.4.3 多处只有目录；所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`。

## 2 教学覆盖

| 知识点 | 动画 | 实验 | 视频 | 题 | 测评 |
|---|---|---|---|---|---|
| K-DS03-007 递归调用栈 | AN-DS03-007 | EX-DS03-007 | VD-DS03-007 | 4 | 4 |
| K-DS03-008 顺序队列 | AN-DS03-008 | EX-DS03-008 | VD-DS03-008 | 4 | 4 |
| K-DS03-009 循环队列 | AN-DS03-009 | EX-DS03-009 | VD-DS03-009 | 4 | 4 |
| K-DS03-010 链队列 | AN-DS03-010 | EX-DS03-010 | VD-DS03-010 | 4 | 4 |
| K-DS03-011 双端队列 | AN-DS03-011 | EX-DS03-011 | VD-DS03-011 | 4 | 4 |
| K-DS03-012 互相实现 | AN-DS03-012 | EX-DS03-012 | VD-DS03-012 | 4 | 4 |
| 合计 | 6 | 6 / 24 用例 / 36 VR | 6 / 12 字幕 | 24 | 24 |

## 3 数值与口径

- 递归：fact(5)=120、深度 5、O(n)/O(n)；朴素 Fib O(2^n)。
- 顺序队列：front=1、rear=6、cap=6 → 5 个元素，假溢出；正常操作 O(1)。
- 循环队列：空 front==rear；满 (rear+1)%cap==front；cap=8 最多 7；元素数 (rear−front+cap)%cap。
- 链队列：删唯一结点 q==tail 时 tail=head；空队 head->next=null 且 tail==head。
- 双端队列：addFront front−1、addBack rear+1、removeFront front+1、removeBack rear−1，全取模。
- 两栈队列均摊 O(1)；两队列栈 pop O(n)。

## 4 结构校验

`quality/format-validation-w09b.json` 覆盖：必需文件存在、60 行台账、12 缺口、6 动画/实验/视频、24 题、6×4 测评、6 节点/38 边/0 pending、JSONL 唯一、rubric 总分=10、时间轴单调、17/20/14 章节齐全、8 cue 字幕、交叉引用。

## 5 已知限制

1. Work B DS03 正文/公式未推送，block_id 全空。
2. 教材 §3.3/§3.4.2/§3.4.3 多数只有目录；递归/队列/双端队列为 HIGH 缺口。
3. 24 题未专家审核、未试测；递归/队列/互实现只做内部复算。
4. 6 动画未渲染、6 实验未实现、6 视频未拍摄。
5. 6 节点/38 边为教学整理，未经学科确认。
6. 只覆盖 DS03 中段；001–006 在 W09a，013–017 未生产。

## 6 不能声称

- 不能称“DS03 已完成/已验收/可导入”。
- 不能称“教材原文/官方大纲/官方真题”。
- 不能称“动画已渲染/实验已运行/视频已生成/题库已审核”。
- 不能把“两栈队列均摊 O(1)”扩展成“所有操作都 O(1)”。
