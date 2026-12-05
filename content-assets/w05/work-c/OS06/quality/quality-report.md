# W05 · OS06 001–008 教学资源预设计质量报告

**批次**：W05（OS06 全章 8 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`44fcc41f701a3b0a195280efd63e5641346814f0` / `content-assets/w02/work-a/os06-source-map.csv`
**分支**：`content/w05-c-os06-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W05 完成了 OS06 001–008 的**教学资源预设计**：
8 份动画分镜 + 8 份时间轴、8 份实验指导书 + 32 个参考用例 + 45 条验证要求、8 份视频脚本 + 16 份字幕、32 道原创题 + 32 条答案 + 32 条 rubric + 32 条提示、8 组测评关系、9 节点/52 边/0 pending、8 组三级提示 + 16 条错因诊断、15 条导入映射。

**这不是“OS06 已完成”**：Work B 的 OS06 正文/公式尚未推送；缓冲/SPOOLing/设备分配存在 HIGH 缺口；所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`。

## 2 范围与来源

| 项 | 值 |
|---|---|
| 本轮知识点 | 8 / 8（OS06 全章） |
| Work A 来源 | `W02A-SM-0096..0112` OS06 来源图 + `knowledge-catalog.csv` |
| Work B 正文 | **PENDING**，无 B01–B11 块 |
| 教材正文缺口 | 6.5 设备独立/设备分配、6.6 SPOOLing、6.7 三种缓冲 |
| 图谱外部节点 | K-OS05-016（W04b SSD）作前置引用 |

## 3 数量

| 资源 | 数量 | 状态 |
|---|---|---|
| 动画分镜/时间轴 | 8/8 | DESIGN_ONLY / NOT_RENDERED |
| 实验指导书 | 8 | GUIDE_ONLY_NOT_IMPLEMENTED |
| 参考用例 | 32 | INTERNAL_RECOMPUTE_ONLY |
| 验证要求 | 44 | NOT_RUN |
| 视频脚本 | 8 | SCRIPT_ONLY |
| 字幕 | 16（SRT+VTT） | DESIGN_TIMING |
| 原创题 | 32 | DRAFT_NEW / NOT_REVIEWED |
| 答案/解析 | 32 | DRAFT_INTERNAL |
| rubric | 32（10 分制） | DRAFT_INTERNAL |
| 提示 | 32 | 独立/延迟锁定 |
| 测评关系 | 8×5 | 设计关系 |
| 图谱节点 | 9（8 本包 + 1 外部） | DESIGN_PREDRAFT / EXTERNAL_REFERENCE |
| 图谱边 | 52 | 12 知识 + 40 资产 |
| 合并待办 | 0 | OS06 单包 |
| AI 提示/错因 | 8/16 | DRAFT_INTERNAL |
| 导入映射 | 15 | 多数 PROVISIONAL |

## 4 关键设计点（已内部复算）

- **K-001**：1KB/4B=256 次中断；1KB DMA=1 次完成中断；1MB/4B=262144 次。
- **K-002**：syscall→VFS/设备层→driver ops→controller；字符/块/网络语义不同。
- **K-003**：逻辑名→逻辑设备表→物理设备；多逻辑名可共享一台物理设备。
- **K-004**：缓冲平滑速度/粒度；可能多一次复制；单缓冲公式仅 CLUE_ONLY。
- **K-005**：N=8 保留一个空槽最多 7 个；head==tail 为空；双缓冲需平衡才重叠。
- **K-006**：3 个作业、1 台打印机→守护进程串行，虚拟共享不等于物理并行。
- **K-007**：设备/控制器/通道逐层分配；任一层忙则等待；分配不当可死锁。
- **K-008**：h=0.9、Tc=0.1ms、Td=1ms→0.19ms，约 5.26 倍加速（示例）。

## 5 已知缺口

| 缺口 | 级别 | 说明 |
|---|---|---|
| Work B OS06 正文未推送 | 高 | block_id 空；需 B 到达后回填 |
| 教材 6.5–6.7 正文未取得 | 高 | SPOOLing/设备分配/三种缓冲只能示意 |
| 缓冲时序公式 | 高 | CLUE_ONLY，未验收 |
| 中断/缓存公式 | 高 | DERIVED，需 Work B 对齐 |
| 动画/实验/视频未实现 | 高 | 设计稿/参考稿，不是成品 |
| 题库未专家审核/试测 | 高 | 难度/区分度未知 |
| 设备分配/SPOOLing 实现 | 高 | 表字段/进程模型未核实 |
| 导入不可行 | 高 | 无 blocks/scene/API |

## 6 格式校验

`quality/format-validation-w05.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分、图谱引用、时间轴单调、分镜/指导书/脚本章节、字幕 cue、交叉引用。结果见文件；**格式通过 ≠ 学科验收**。
