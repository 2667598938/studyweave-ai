# W04a · OS05 001–008 教学资源预设计质量报告

**批次**：W04a（OS05 前半 8 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 参考**：`44fcc41f701a3b0a195280efd63e5641346814f0` / `content-assets/w02/work-a/os05-source-map.csv`
**分支**：`content/w04a-c-os05a-teaching-assets`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W04a 完成了 OS05 001–008 的**教学资源预设计**：
8 份动画分镜 + 8 份时间轴、8 份实验指导书 + 32 个参考用例 + 41 条验证要求、8 份视频脚本 + 16 份字幕、32 道原创题 + 32 条答案 + 32 条 rubric + 32 条提示、8 组测评关系、9 节点/52 边/1 条待办、8 组三级提示 + 16 条错因诊断、15 条导入映射。

**这不是“OS05 已完成”**：Work B 的 OS05 正文/公式尚未推送；W04b 未做；所有资产标 `DRAFT_PREDESIGN` / `WORK_B_PENDING`。

## 2 范围与复用

| 项 | 值 |
|---|---|
| 本轮知识点 | 8 / 16（001–008） |
| 后续 | W04b 009–016 |
| Work A 来源 | `W02A-SM-0055..0076` OS05 来源图 + `knowledge-catalog.csv` |
| Work B 正文 | **PENDING**，无 B01–B11 块 |
| 教材正文 | 6 点 SECTION_TOC_ONLY；OSTEP/Linux/xv6 作实现例证 |
| 图谱外部节点 | K-OS04-023（mmap）作文件/内存前置引用 |

## 3 数量

| 资源 | 数量 | 状态 |
|---|---|---|
| 动画分镜/时间轴 | 8/8 | DESIGN_ONLY / NOT_RENDERED |
| 实验指导书 | 8 | GUIDE_ONLY_NOT_IMPLEMENTED |
| 参考用例 | 32 | INTERNAL_RECOMPUTE_ONLY |
| 验证要求 | 41 | NOT_RUN |
| 视频脚本 | 8 | SCRIPT_ONLY |
| 字幕 | 16（SRT+VTT） | DESIGN_TIMING |
| 原创题 | 32 | DRAFT_NEW / NOT_REVIEWED |
| 答案/解析 | 32 | DRAFT_INTERNAL |
| rubric | 32（10 分制） | DRAFT_INTERNAL |
| 提示 | 32 | 独立/延迟锁定 |
| 测评关系 | 8×5 | 设计关系 |
| 图谱节点 | 9（8 本包 + 1 外部） | DESIGN_PREDRAFT / EXTERNAL_REFERENCE |
| 图谱边 | 52 | 12 知识 + 40 资产 |
| 合并待办 | 1 | W04a 008→W04b 009 |
| AI 提示/错因 | 8/16 | DRAFT_INTERNAL |
| 导入映射 | 15 | 多数 PROVISIONAL |

## 4 关键设计点（已内部复算）

- **K-001**：100 条×200B，第 50 条偏移=49×200=9800B；索引表 100×4=400B。
- **K-002**：块 4096B、偏移 4000、读 200B → 块 0、块内 4000、跨块 0/1 共 2 块；顺序 100×200B=20000B≈5 块。
- **K-003**：32B 目录项、4KB 块 → 128 项/块；1000 项→8 块（末块 104 项）；/home/alice/notes.txt 查 3 个目录项。
- **K-004**：4MB inode 表/128B=32768 个 FCB；目录项≠FCB；打开表项是内存运行时状态。
- **K-005**：P=1024；最大文件=48KB+4MB+4GB+4TB=4,402,345,721,856B≈4.0004TB；100KB=25 块，12 直接+13 一级，1 个一级块。
- **K-006**：nlink 3→4→3→2→1→0；nlink=0 且 open_count=1 时数据保留到 close；软链接路径 21B。
- **K-007**：754=111 101 100；owner=rwx、group=r-x、other=r--；group 写拒绝。
- **K-008**：100KB/4KB=25 块；连续 100..124；链接指针 25×4=100B；索引 1 块 4KB；1TB/4KB=2^28 项，FAT=1GB。

## 5 已知缺口

| 缺口 | 级别 | 说明 |
|---|---|---|
| Work B OS05 正文未推送 | 高 | block_id 空；需 B 到达后回填 |
| 教材 7.x/8.1 正文未取得 | 高 | 6 点 TOC_ONLY |
| FCB/inode 未学科裁决 | 高 | 不能写“FCB=inode” |
| 2027 大纲正式原件未取得 | 高 | 只能写“据转载件” |
| 公式未正式生产 | 高 | `DERIVED_PENDING` |
| 动画/实验/视频未实现 | 高 | 设计稿/参考稿，不是成品 |
| 题库未专家审核/试测 | 高 | 难度/区分度未知 |
| OS05 两包未合并 | 高 | 1 条 pending 未回填 |
| 导入不可行 | 高 | 无 blocks/scene/API |

## 6 格式校验

`quality/format-validation-w04a.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分、图谱引用、时间轴单调、分镜/指导书/脚本章节、字幕 cue、交叉引用。结果见文件；**格式通过 ≠ 学科验收**。
