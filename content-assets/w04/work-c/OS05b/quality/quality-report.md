# W04b · OS05 009–016 教学资源预设计质量报告

**批次**：W04b（OS05 后半 8 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`44fcc41f701a3b0a195280efd63e5641346814f0` / `content-assets/w02/work-a/os05-source-map.csv`
**分支**：`content/w04b-c-os05b-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W04b 完成了 OS05 009–016 的**教学资源预设计**：
8 份动画分镜 + 8 份时间轴、8 份实验指导书 + 32 个参考用例 + 42 条验证要求、8 份视频脚本 + 16 份字幕、32 道原创题 + 32 条答案 + 32 条 rubric + 32 条提示、8 组测评关系、9 节点/52 边/0 pending、8 组三级提示 + 16 条错因诊断、15 条导入映射。

**这不是“OS05 已完成”**：Work B 的 OS05 正文/公式尚未推送；W04a/W04b 未合并；所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`。

## 2 范围与复用

| 项 | 值 |
|---|---|
| 本轮知识点 | 8 / 16（009–016） |
| 上一子批次 | W04a 001–008 |
| Work A 来源 | `W02A-SM-0077..0096` OS05 来源图 + `knowledge-catalog.csv` |
| Work B 正文 | **PENDING**，无 B01–B11 块 |
| 大纲状态 | 014/015/016 为 LEGACY_EXAM_ONLY |
| 图谱外部节点 | K-OS05-008（W04a 分配）作前置引用 |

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
| 图谱节点 | 9（8 本包 + 1 外部） | DESIGN_PREDRAFT / EXTERNAL_REFERENCE |
| 图谱边 | 52 | 12 知识 + 40 资产 |
| 合并待办 | 0 | OS05 在本包收尾 |
| AI 提示/错因 | 8/16 | DRAFT_INTERNAL |
| 导入映射 | 15 | 多数 PROVISIONAL |

## 4 关键设计点（已内部复算）

- **K-009**：1TB/4KB=2^28 块，位图 2^28 bit=32MB；100GB 空闲→26,214,400 块=3.125MB。
- **K-010**：32768×128B=4MB inode 表=1024 块；1GB/4KB=262144 块；位图 8 块；可用约 261111 块。
- **K-011**：VFS 四对象；dentry 命中跳过目录块；VFS 不做块分配。
- **K-012**：挂载点遮蔽原内容；/mnt/a 跨 1 个挂载点；busy 阻止卸载。
- **K-013**：fd→打开表项→inode；dup/fork 共享表项与偏移；各自 open 独立。
- **K-014**：磁头 53，FCFS 640；SSTF 236；SCAN 299；C-SCAN 322（含回程 169）。
- **K-015**：1TB/4KB=2^28 块；位图 32MB；inode 表 4MB；快速格式化只重建元数据。
- **K-016**：256GB×3000/2=384TB；WA=1 时 768TB；OP 7%；TRIM 降 WA。

## 5 已知缺口

| 缺口 | 级别 | 说明 |
|---|---|---|
| Work B OS05 正文未推送 | 高 | block_id 空；需 B 到达后回填 |
| VFS/挂载/打开表教材正文未取得 | 高 | 只能靠 OSTEP/Linux |
| 磁盘调度/格式化/SSD 大纲 | 高 | LEGACY_EXAM_ONLY |
| 公式未正式生产 | 高 | `DERIVED_PENDING` |
| 动画/实验/视频未实现 | 高 | 设计稿/参考稿，不是成品 |
| 题库未专家审核/试测 | 高 | 难度/区分度未知 |
| OS05 两包未合并 | 高 | W04a 1 条 pending 未回填 |
| 导入不可行 | 高 | 无 blocks/scene/API |

## 6 格式校验

`quality/format-validation-w04b.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分、图谱引用、时间轴单调、分镜/指导书/脚本章节、字幕 cue、交叉引用。结果见文件；**格式通过 ≠ 学科验收**。
