# OS04–OS06 资料研究与教学化提纲

> 47 个候选点的来源深度、教学顺序、公式线索、真题证据与版权风险
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、总览

| 章节 | 候选 | EXACT | PARTIAL | OUT | PRIMARY | PARTIAL | TOC_ONLY | 来源映射行 | 真题 DIRECT | 真题 SUPPORT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OS04 | 23 | 8 | 15 | 0 | 16 | 4 | 3 | 54 | 8 | 2 |
| OS05 | 16 | 6 | 7 | 3 | 11 | 5 | 0 | 41 | 8 | 1 |
| OS06 | 8 | 5 | 3 | 0 | 2 | 3 | 3 | 17 | 3 | 3 |

来源深度口径：PRIMARY=有直接正文；PARTIAL=相邻正文+目录；TOC_ONLY=只有教材目录。

## 二、OS04 内存管理（23 点）

### 2.1 三个教学簇

1. **地址与分区**（001–007）：逻辑/物理地址、重定位、保护、连续分配、首次/最佳适应、碎片。先建立“地址变换+保护”框架，再讲连续分配的分配/回收与碎片。
2. **分页与分段**（008–013）：基本分页、页表、多级页表、快表、分段、段页式。建议按“页表→TLB→多级页表→分段→段页式”顺序；TLB放在页表之后、多级页表之前或之后均可，但必须先讲地址拆分。
3. **虚拟内存**（014–023）：请求分页、缺页、OPT/FIFO/LRU/Clock/Belady、工作集、抖动、内存映射文件。建议先讲“请求分页+缺页流程”，再讲置换算法，最后讲性能与mmap。

### 2.2 来源强度

- **强**（可直接写正文）：001、002、003、008、009、010、011、012、014、015、016、017、018、020、022、023。
- **中**（相邻正文+目录）：004、007、013、021。
- **弱**（只有教材目录）：005、006、019。

### 2.3 公式线索

地址翻译、页号/偏移拆分、页表项数、多级页表空间、TLB EAT、缺页 EAT、缺页率、置换命中率、Belady示例、工作集、抖动判据。详见 `formula-source-clues.csv`；Work B 必须先绑来源再写公式。

### 2.4 真题证据

- 2025 Q26（LRU）、Q27（最少页框/工作集）、Q30（mmap）、Q23（页表基址/上下文切换，SUPPORTING）。
- 2024 Q25（页表基址/上下文切换，SUPPORTING）、Q27（连续分配/碎片）。
- 2019 Q28（分段共享）、Q29（LRU）、Q31（二级页表）、Q32（连续分配/碎片）。

### 2.5 逐点表

| ID | 标签 | 2027条目 | 主来源 | 深度 | 真题 | 风险 |
| --- | --- | --- | --- | --- | --- | --- |
| K-OS04-001 | 逻辑物理地址 | OS04-M01 | OSTEP Ch13;xv6 | PRIMARY | 0+0 | 低 |
| K-OS04-002 | 重定位 | OS04-M01 | OSTEP Ch15 | PRIMARY | 0+0 | 低 |
| K-OS04-003 | 内存保护 | OS04-M01 | OSTEP Ch15;OSTEP Ch16 | PRIMARY | 0+0 | 低 |
| K-OS04-004 | 连续分配 | OS04-M02 | OSTEP Ch17 | PARTIAL | 2+0 | 部分 |
| K-OS04-005 | 首次适应 | OS04-M02 | OSTEP Ch17 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS04-006 | 最佳适应 | OS04-M02 | OSTEP Ch17 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS04-007 | 碎片 | OS04-M02 | OSTEP Ch17 | PARTIAL | 2+0 | 部分 |
| K-OS04-008 | 基本分页 | OS04-M03 | OSTEP Ch18;xv6 | PRIMARY | 0+0 | 低 |
| K-OS04-009 | 页表 | OS04-M03 | OSTEP Ch18;xv6 | PRIMARY | 0+2 | 低 |
| K-OS04-010 | 多级页表 | OS04-M03 | OSTEP Ch20;xv6 | PRIMARY | 1+0 | 低 |
| K-OS04-011 | 快表 | OS04-M03 | OSTEP Ch19 | PRIMARY | 0+0 | 低 |
| K-OS04-012 | 分段 | OS04-M04 | OSTEP Ch16 | PRIMARY | 1+0 | 低 |
| K-OS04-013 | 段页式 | OS04-M05 | OSTEP Ch16;OSTEP Ch18 | PARTIAL | 0+0 | 部分 |
| K-OS04-014 | 请求分页 | OS04-V01;OS04-V02 | OSTEP Ch21 | PRIMARY | 0+0 | 低 |
| K-OS04-015 | 缺页处理 | OS04-V02 | OSTEP Ch21;xv6 | PRIMARY | 0+0 | 低 |
| K-OS04-016 | OPT | OS04-V04 | OSTEP Ch22 | PRIMARY | 0+0 | 低 |
| K-OS04-017 | FIFO | OS04-V04 | OSTEP Ch22 | PRIMARY | 0+0 | 低 |
| K-OS04-018 | LRU | OS04-V04 | OSTEP Ch22 | PRIMARY | 2+0 | 低 |
| K-OS04-019 | Clock | OS04-V04 | OSTEP Ch22 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS04-020 | Belady异常 | OS04-V04 | OSTEP Ch22 | PRIMARY | 0+0 | 低 |
| K-OS04-021 | 工作集 | OS04-V03;OS04-V06 | OSTEP Ch22 | PARTIAL | 1+0 | 部分 |
| K-OS04-022 | 抖动 | OS04-V06 | OSTEP Ch22 | PRIMARY | 0+0 | 低 |
| K-OS04-023 | 内存映射文件 | OS04-V05 | OSTEP Ch23;man-pages | PRIMARY | 1+0 | 低 |

### 2.6 版权风险

- 汤小丹目录页只可用于章节名/页码定位；正文、插图、例题不得复制。
- OSTEP 免费在线但版权保留；只链接/短引，不整章复制。
- xv6 PDF未检出许可页；只作实现例证短引。
- 教材插图不得直接复用；Work C 必须原创重绘。

## 三、OS05 文件系统（16 点）

### 3.1 三个教学簇

1. **文件与目录**（001–007）：逻辑结构、访问方式、目录、FCB、inode、硬/软链接、共享保护。先讲“文件=字节数组+元数据”，再讲目录映射，再讲链接。
2. **物理结构与空间**（008–010）：连续/链接/索引分配、空闲空间位图、文件系统布局。先讲块分配，再讲空闲管理，再讲全局布局。
3. **VFS、挂载与磁盘**（011–016）：VFS、挂载、打开文件表、磁盘调度、格式化、SSD。VFS/挂载是2027新增；磁盘调度/格式化/SSD是LEGACY。

### 3.2 来源强度

- **强**：003、005、006、007、009、010、011、012、013、014、016。
- **中**：001、002、004、008、015。
- **LEGACY**：014、015、016（2027正文未列，历史真题考）。

### 3.3 公式线索

磁盘访问时间、平均旋转延迟、传输时间、磁盘调度总寻道、空闲空间位图大小、inode最大文件大小。详见 `formula-source-clues.csv`；文件分配三法的寻址计算需教材正文补证。

### 3.4 真题证据

- 2025 Q28（VFS）、Q29（inode/目录项）、Q31（空闲空间）、Q32（格式化/SSD，LEGACY）。
- 2024 Q26（空闲空间）、Q29（open/目录检索，SUPPORTING）、Q32（CSCAN，LEGACY）。
- 2019 Q20（磁盘结构/格式化，LEGACY）、Q26（空闲空间）。

### 3.5 逐点表

| ID | 标签 | 2027条目 | 主来源 | 深度 | 真题 | 风险 |
| --- | --- | --- | --- | --- | --- | --- |
| K-OS05-001 | 文件逻辑结构 | OS05-F01;OS05-F05 | OSTEP Ch39 | PARTIAL | 0+0 | 部分 |
| K-OS05-002 | 顺序直接索引访问 | OS05-F05 | OSTEP Ch39 | PARTIAL | 0+0 | 部分 |
| K-OS05-003 | 目录结构 | OS05-D01;OS05-D02 | OSTEP Ch39;OSTEP Ch40 | PRIMARY | 0+1 | 低 |
| K-OS05-004 | 文件控制块 | OS05-F02 | OSTEP Ch40;xv6 | PARTIAL | 0+1 | 部分 |
| K-OS05-005 | inode | OS05-F02 | OSTEP Ch40;xv6 | PRIMARY | 1+0 | 低 |
| K-OS05-006 | 硬链接软链接 | OS05-D04 | OSTEP Ch39;man-pages | PRIMARY | 0+0 | 低 |
| K-OS05-007 | 文件共享保护 | OS05-F04 | OSTEP Ch39;man-pages | PRIMARY | 0+0 | 低 |
| K-OS05-008 | 连续链接索引分配 | OS05-F06 | OSTEP Ch40;xv6 | PARTIAL | 0+0 | 部分 |
| K-OS05-009 | 空闲空间位图 | OS05-S02 | OSTEP Ch40;xv6 | PRIMARY | 3+0 | 低 |
| K-OS05-010 | 文件系统层次 | OS05-S01 | OSTEP Ch40;xv6 | PRIMARY | 0+0 | 低 |
| K-OS05-011 | VFS | OS05-S03 | Linux VFS;man-pages | PRIMARY | 1+0 | 低 |
| K-OS05-012 | 挂载 | OS05-S04 | OSTEP Ch39;man-pages | PRIMARY | 0+0 | 低 |
| K-OS05-013 | 打开文件表 | OS05-S01 | OSTEP Ch39;xv6 | PRIMARY | 0+0 | 低 |
| K-OS05-014 | 磁盘调度FCFS SSTF SCAN C-SCAN | — | OSTEP Ch37 | PRIMARY | 2+0 | LEGACY |
| K-OS05-015 | 磁盘格式化 | — | OSTEP Ch37 | PARTIAL | 2+0 | LEGACY |
| K-OS05-016 | SSD磨损均衡 | — | OSTEP Ch44 | PRIMARY | 1+0 | LEGACY |

### 3.6 版权风险

- OSTEP Ch39/40 只链接/短引；不复制代码与整节。
- Linux VFS/man-pages 只作实现语义；不复制整页。
- 教材文件分配/目录/磁盘章节正文未取得，Work B 不得补写“教材原话”。

## 四、OS06 I/O管理（8 点）

### 4.1 两个教学簇

1. **控制与驱动**（001–003）：I/O控制方式、设备驱动、设备独立性。先讲轮询→中断→DMA的演进，再讲驱动抽象。
2. **缓冲与分配**（004–008）：缓冲、单/双/循环缓冲、SPOOLing、设备分配、磁盘缓存。先讲缓冲目的，再讲类型，再讲SPOOLing与分配。

### 4.2 来源强度

- **强**：001、002。
- **中**：003、004、008。
- **弱**：005、006、007（只有教材目录）。

### 4.3 公式线索

单/双缓冲时间公式只有教材目录，`W02A-FC-018` 标 HIGH 风险；Work B/C 不得直接当作已验收公式。

### 4.4 真题证据

- 2025 Q21（DMA设备组合）、Q22（外部中断，SUPPORTING）、Q46（进程地址空间+scanf，SUPPORTING）。
- 2024 Q31（键盘中断→缓冲区）。
- 2019 Q21（中断方式开销，SUPPORTING）、Q22（DMA）。

### 4.5 逐点表

| ID | 标签 | 2027条目 | 主来源 | 深度 | 真题 | 风险 |
| --- | --- | --- | --- | --- | --- | --- |
| K-OS06-001 | IO控制方式 | OS06-I02 | OSTEP Ch36;xv6 | PRIMARY | 3+2 | 低 |
| K-OS06-002 | 设备驱动 | OS06-I03 | OSTEP Ch36;xv6 | PRIMARY | 0+1 | 低 |
| K-OS06-003 | 设备独立性 | OS06-I03 | OSTEP Ch36;Linux VFS | PARTIAL | 0+0 | 部分 |
| K-OS06-004 | 缓冲 | OS06-D01 | OSTEP Ch40;man-pages | PARTIAL | 1+0 | 部分 |
| K-OS06-005 | 单缓冲双缓冲循环缓冲 | OS06-D01 | 汤小丹目录 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS06-006 | SPOOLing | OS06-D03 | 汤小丹目录 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS06-007 | 设备分配 | OS06-D02 | 汤小丹目录 | TOC_ONLY | 0+0 | TOC缺口 |
| K-OS06-008 | 磁盘缓存 | OS06-D01 | OSTEP Ch40 | PARTIAL | 0+0 | 部分 |

### 4.6 版权风险

- OSTEP Ch36 只链接/短引；xv6 Ch5 只作实现例证。
- Linux DMA 文档只作实现补充，不替代 DMA 原理。
- 单/双/循环缓冲、SPOOLing、设备分配无正文来源，Work C 只能做概念级分镜，不得给假数值轨迹。

## 五、建议教学顺序（跨章）

1. OS04 地址与分区 → 分页/分段 → 虚拟内存。
2. OS05 文件/目录 → 物理结构/空闲空间 → VFS/挂载 → 磁盘（LEGACY）。
3. OS06 控制/驱动 → 缓冲/分配。
4. 每章先讲“2027条目覆盖”，再讲“LEGACY/缺口”，避免把历史考点混入2027主线。
