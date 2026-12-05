# 交付 Work B：OS04–OS06 正文生产说明

> Work A / W02 / `content-assets/w02/work-a`｜只给来源与边界，不写正文
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、先读什么

1. `README.md` — 本批范围与统计。
2. `knowledge-catalog.csv` — 47 点主表；先看 `source_status` 与 `scope_match`。
3. `os04-source-map.csv` / `os05-source-map.csv` / `os06-source-map.csv` — 逐点来源与定位。
4. `syllabus-item-map.csv` — 2027 条目与候选的对应；4 个 NO_CANDIDATE 不要硬写。
5. `missing-evidence.csv` — 26 条缺口；HIGH 12 条先看。
6. `formula-source-clues.csv` — 公式线索，不是公式资产。
7. `source-registry.csv` 的 `source_state_5` — Work B W01 要求的五态：LOCATED / BIBLIO_VERIFIED / EXCERPT_VERIFIED / RIGHTS_CLEARED / WITHDRAWN。本批 25 条 EXCERPT_VERIFIED、4 条 BIBLIO_VERIFIED、1 条 LOCATED，**0 条 RIGHTS_CLEARED**。

## 二、你方当前进度

- Work B W02 分支 HEAD `785fef2`，W02a 只覆盖 OS02 K-001..005；W02b/c 未生产。本批 OS04–OS06 研究不要求你方 W02b/c 立即消费。
- 等你方推进到 OS04 时，再用本批 `os04-source-map.csv`；OS04 的 6 个 TOC_ONLY/PARTIAL 点先看缺口台账。

## 三、可以立即写的点

- OS04：001、002、003、008、009、010、011、012、014、015、016、017、018、020、022、023。
- OS05：003、005、006、007、009、010、011、012、013、014、016。
- OS06：001、002。
这些点有 OSTEP/xv6/man/VFS 直接正文或强实现例证；但仍需标 `DRAFT_INTERNAL / NOT_REVIEWED`，不能称已审。

## 四、必须标 PARTIAL 的点

- OS04：004（连续分配）、007（碎片）、013（段页式）、021（工作集）。
- OS05：001（文件逻辑结构）、002（顺序直接索引访问）、004（FCB）、008（三种文件分配）、015（格式化）。
  - 001/002 只有文件抽象/访问方式相邻正文，顺序/索引逻辑结构仍缺教材正文；不得写成“完整逻辑结构已核”。
- OS06：003（设备独立性）、004（缓冲）、008（磁盘缓存）。
写正文时逐段标“教材正文未取得/仅有相邻来源”，不得把 OSTEP 的通用语境写成 408 教材原话。

## 五、只有目录、暂不要写正文的点

- OS04-005 首次适应、OS04-006 最佳适应、OS04-019 CLOCK。
- OS06-005 单/双/循环缓冲、OS06-006 SPOOLing、OS06-007 设备分配。
这 6 点只有汤小丹目录页；Work B 可写“待补证提纲”，但不得写算法步骤、公式、数值例子。

## 六、2027 与 LEGACY 边界

- 磁盘调度/格式化/SSD（OS05-014/015/016）标 `LEGACY_EXAM_ONLY`。可以写入“历史真题拓展”，不要写入“2027 考纲要求”。
- 2027 新增但 03A 无候选的 4 条：文件操作、目录操作、设备基础、I/O 应用接口。Work B 不要自造 ID；等目录治理批准。
- 2027 把“程序链接与装入”放在 OS01；不要在 OS04 重复写。

## 七、章节拆分建议

- OS04 23 点建议拆 3 个子批次：OS04A 001–007（地址/分区）、OS04B 008–013（分页/分段）、OS04C 014–023（虚拟内存）。
- OS05 16 点建议拆 2 个：OS05A 001–010（文件/目录/分配/空间）、OS05B 011–016（VFS/挂载/磁盘LEGACY）。
- OS06 8 点建议 1 个批次；但 005–007 先标待补。

## 八、硬约束

1. 不得把 2027 转载件写成官方原件。
2. 不得把汤小丹目录页当正文证据。
3. 不得把 OSTEP/xv6/Linux 实现写成所有 OS 通用规则；逐处标“实现例证”。
4. 不得把例题/真题混写；真题映射见 `exam-question-mapping.csv`，全部 NOT_OFFICIAL_VERIFIED。
5. 公式必须逐条绑来源；`formula-source-clues.csv` 中 `CLUE_ONLY` 不能直接升级为可运行公式。
6. 输出目录用 `content-assets/w0X/work-b/...`，不覆盖本批文件。
