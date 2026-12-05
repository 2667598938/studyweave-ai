# W03b · OS04 009–016 教学资源预设计质量报告

**批次**：W03b（OS04 中段 8 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`44fcc41f701a3b0a195280efd63e5641346814f0` / `content-assets/w02/work-a/os04-source-map.csv`
**分支**：`content/w03b-c-os04a-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W03b 完成了 OS04 009–016 的**教学资源预设计**：
8 份动画分镜 + 8 份时间轴、8 份实验指导书 + 32 个参考用例 + 42 条验证要求、8 份视频脚本 + 16 份字幕、32 道原创题 + 32 条答案 + 32 条 rubric + 32 条提示、8 组测评关系、10 节点/53 边/7 条待解析、8 组三级提示 + 16 条错因诊断、15 条导入映射。

**这不是“OS04 已完成”**：Work B 的 OS04 正文/公式尚未推送；本轮所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`，不能当已对齐正文的成品。

## 2 范围与复用

| 项 | 值 |
|---|---|
| 本轮知识点 | 8 / 23（009–016） |
| 未生产 | 001–008（W03a 已完成）、017–023（W03c 未开始） |
| Work A 来源 | `W02A-SM-0020..0035` OS04 来源图 + `os04-06-research-outline.md` |
| Work B 正文 | **PENDING**，无 B01–B11 块 |
| 已有 OS04 资产 | W03a 的 001–008 只读引用；本包不覆盖 |
| 图谱外部节点 | K-OS04-003、K-OS04-008（W03a 已生产，仅前置引用） |

## 3 数量

| 资源 | 数量 | 状态 |
|---|---|---|
| 动画分镜/时间轴 | 8/8 | DESIGN_ONLY / NOT_RENDERED |
| 实验指导书 | 8 | GUIDE_ONLY_NOT_IMPLEMENTED |
| 参考用例 | 32 | INTERNAL_RECOMPUTE_ONLY |
| 验证要求 | 42 | NOT_RUN |
| 视频脚本 | 8 | SCRIPT_ONLY |
| 字幕 | 16（SRT+VTT） | DESIGN_TIMING |
| 原创题 | 32 | DRAFT_NEW / NOT_REVIEWED |
| 答案/解析 | 32 | DRAFT_INTERNAL |
| rubric | 32（10 分制） | DRAFT_INTERNAL |
| 提示 | 32 | 独立/延迟锁定 |
| 测评关系 | 8×5 | 设计关系 |
| 图谱节点 | 10（8 本包 + 2 外部） | DESIGN_PREDRAFT / EXTERNAL_REFERENCE |
| 图谱边 | 53 | 13 知识 + 40 资产 |
| 待解析关系 | 7 | W03c 017–023 |
| AI 提示/错因 | 8/16 | DRAFT_INTERNAL |
| 导入映射 | 15 | 多数 PROVISIONAL |

## 4 关键设计点（已内部复算）

- **K-009**：PTBR=0x8000、VPN=1、PTE 4B → PTE@0x8004；PFN=5、offset=0x234 → PA=0x5234。
- **K-010**：VA=0x00403A4C 按 10|10|12 → PDX=1、PTX=3、offset=0xA4C；两级页表目录+一个二级表=8 KiB，单级 4 MiB。
- **K-011**：α=0.9、t_TLB=1ns、t_m=100ns → EAT=0.9×101+0.1×201=111ns；α=0.8 → 121ns。
- **K-012**：段表[2] base=0x4000、limit=0x1000，offset=0x0200 → PA=0x4200；offset=0x1200 越界。
- **K-013**：段表→页表基址 0xA000、页号 3、PFN=6、offset=0xA4C → PA=0x6A4C。
- **K-014**：p=0.001、t_m=100ns、t_fault=10ms=10,000,000ns → EAT=10,099.9ns≈10.1µs。
- **K-015**：脏页先写回→换入→更新 PTE/TLB→返回同一 PC 重执；干净页省写回。
- **K-016**：3 页框、串 1,2,3,4,1,2,5,1,2,3,4,5 → OPT 7 次、FIFO 9 次；4 页框 OPT 6 次。

## 5 已知缺口

| 缺口 | 级别 | 说明 |
|---|---|---|
| Work B OS04 正文未推送 | 高 | block_id 空；需 B 到达后回填 |
| 2027 大纲正式原件未取得 | 高 | 只能写“据转载件” |
| 汤小丹正文未取得 | 高 | 段页式只有目录/相邻正文 |
| 公式未正式生产 | 高 | 只有 `F-OS04-*`，`DERIVED_PENDING` |
| 动画/实验/视频未实现 | 高 | 设计稿/参考稿，不是成品 |
| 题库未专家审核/试测 | 高 | 难度/区分度未知 |
| 图谱 7 条跨包未解析 | 中 | W03c 017–023 |
| 导入不可行 | 高 | 无 blocks/scene/API |

## 6 格式校验

`quality/format-validation-w03b.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分、图谱引用、时间轴单调、分镜/指导书/脚本章节、字幕 cue、交叉引用。结果见文件；**格式通过 ≠ 学科验收**。
