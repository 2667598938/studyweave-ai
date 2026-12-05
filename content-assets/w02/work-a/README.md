# W02 · Work A · OS04–OS06 资料研究与标准化

> StudyWeave 内容生产中心 · 连续批量 W02 · 2026-12-05
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、本批范围与批次依据

W01-A 已完成 OS01–OS03 的来源、考纲、真题与目录研究。W02-A 按 03A 章节顺序继续 **OS04 内存管理（23 点）、OS05 文件系统（16 点）、OS06 I/O管理（8 点）**，共 47 个候选知识点。
仓库内未找到 W01–W55 的逐批映射表；本批边界依据“W01-A 已覆盖 OS01–OS03 + 03A 章节连续顺序 + Work B/C W01 产出位置”确定，理由与可替换性见 `SCOPE-DECISION.md`。
## 二、交付文件

合计 28 个文件（27 个顶层交付 + 1 个校验脚本）。

| 文件 | 内容 | 数量 |
| --- | --- | --- |
| `README.md` | 本批总说明 | 1 |
| `SCOPE-DECISION.md` | W02 范围确定依据与可替换性 | 1 |
| `BATCH-RECORD.md` | 批次编号、基准、交付、未完成、待审、依赖、SHA | 1 |
| `source-registry.csv` | 30 条来源登记（政策/教材/OSTEP/xv6/man/kernel/真题） | 30 |
| `source-verification.jsonl` | 逐 URL 核验：状态、字节、SHA256、证据 | 52 |
| `rights-register.csv` | 许可、允许/禁止用途、AI训练、再分发 | 30 |
| `syllabus-item-map.csv` | 2027 OS04–OS06 条目 → 03A 候选 | 32 |
| `knowledge-catalog.csv` | 47 个候选知识点主表 | 47 |
| `os04-source-map.csv` | OS04 逐点来源映射 | 54 |
| `os05-source-map.csv` | OS05 逐点来源映射 | 41 |
| `os06-source-map.csv` | OS06 逐点来源映射 | 17 |
| `exam-source-register.csv` | 2019/2024/2025 三份试卷登记 | 3 |
| `exam-question-mapping.csv` | OS04–OS06 相关题逐题映射 | 25 |
| `exam-coverage.csv` | 47 点真题覆盖统计 | 47 |
| `taxonomy-crosswalk.csv` | 47 点 → Workbench taxonomy 原子 | 47 |
| `terminology.csv` | 中英术语、别名、定义、来源 | 67 |
| `formula-source-clues.csv` | 18 条公式线索（非公式资产） | 18 |
| `syllabus-diff-os04-06.md` | 2013 vs 2027 结构差异 | 1 |
| `os04-06-research-outline.md` | 三章资料深度、教学顺序、风险 | 1 |
| `catalog-issues.md` | ISS-W02-01..14 + 统计口径 | 1 |
| `missing-evidence.csv` | 26 条缺口台账 | 26 |
| `HANDOFF-TO-WORK-B.md` | 交 Work B 的正文生产说明 | 1 |
| `HANDOFF-TO-WORK-C.md` | 交 Work C 的教学资产说明 | 1 |
| `QUALITY-REPORT.md` | 机器校验、抽样、限制 | 1 |
| `coverage-report.json` | 结构化统计与关键结论 | 1 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希 | 见文件 |
| `tools/validate_w02.py` | 离线格式/主键/覆盖/SHA 校验脚本 | 1 |

## 三、关键统计

| 项 | 结果 |
| --- | --- |
| 2027 OS04–OS06 条目 | 32（OS04 11、OS05 14、OS06 7） |
| 03A 候选 | 47（OS04 23、OS05 16、OS06 8） |
| 条目→候选 | EXACT 22、PARTIAL 6、NO_CANDIDATE 4 |
| 候选→条目 | EXACT 19、PARTIAL 25、OUT_OF_SCOPE 3 |
| 来源深度 | PRIMARY 29、PARTIAL 12、TOC_ONLY 6 |
| 来源映射行 | 112（PRIMARY_TEXT 36、TOC 43、ADJACENT 18、IMPLEMENTATION 15） |
| 真题映射 | 25（DIRECT 19、SUPPORTING 6、LEGACY_OUT_OF_2027 3） |
| 术语 | 67 |
| taxonomy 原子缺口 | 11（PROPOSED-OS04/05/06-Axx） |
| 缺口台账 | 26（HIGH 12、MEDIUM 10、LOW 4） |

## 四、关键结论

1. **2027 与 2013 结构变化明显**：程序链接与装入移到 OS01；内存管理新增地址变换/内存共享/分配回收/页框分配/内存映射文件；文件管理删除磁盘组织与管理，新增 VFS/挂载/文件操作；I/O 管理新增设备接口/端口、应用接口、阻塞/非阻塞。
2. **03A 有 4 个 2027 条目无候选**：文件操作、目录操作、设备基础（分类/接口/端口）、I/O 应用程序接口。另有多条只有一个粗候选，需拆分。
3. **磁盘调度/格式化/SSD 三个候选与 2027 正文冲突**：2027 四、文件管理未列“磁盘组织与管理”，但 2024 Q32、2025 Q32、2019 Q20 仍考。统一标 `LEGACY_EXAM_ONLY`，不删除。
4. **来源深度不均**：29 点有直接正文，12 点只有相邻正文+目录，6 点只有教材目录。6 个 TOC_ONLY 是首次/最佳适应、CLOCK、单/双/循环缓冲、SPOOLing、设备分配。
5. **OS04 算法族来源最强**：OPT/FIFO/LRU/Belady 有 OSTEP Ch22 直接正文；CLOCK 只有目录，需补教材。
6. **OS05 实现类来源较强**：inode、硬/软链接、空闲空间、布局、VFS、挂载、打开文件表、磁盘调度、SSD 均有直接正文；三种文件物理结构只有目录。
7. **OS06 概念类来源最弱**：I/O 控制方式与驱动有直接正文；单/双/循环缓冲、SPOOLing、设备分配只有目录。
8. **真题只作教学映射**：25 题全部 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案；2025 卷 p.10 有“小红书”水印。
9. **本批不生产正文/公式/题库/动画**：Work B 负责正文与公式，Work C 负责教学资产；本批只做来源、考纲、真题、目录与标准化。

## 五、状态口径

| 标记 | 含义 |
| --- | --- |
| `SOURCE_MAPPED_PRIMARY` | 有直接正文支持，可作 Work B 主来源 |
| `SOURCE_MAPPED_PARTIAL` | 只有相邻正文/目录组合，Work B 必须标 PARTIAL |
| `TOC_ONLY_GAP` | 只有教材目录页，正文未取得 |
| `NOT_STARTED` | 正文未生产（Work B 职责） |
| `NOT_REVIEWED` | 未经学科审稿 |
| `NOT_IMPORTABLE` | 缺契约/外键/API，不能导入 |
| `LEGACY_EXAM_ONLY` | 2027 正文未列，但历史真题考过 |

## 六、复现与校验

```bash
cd content-assets/w02/work-a
python3 tools/validate_w02.py
```

校验脚本检查 CSV/JSONL 可解析、ID 唯一、47 点全表覆盖、SHA256 清单。格式通过不等于内容正确。

## 七、不得成立的说法

1. 不能说 2027 正式大纲原件已取得。
2. 不能说汤小丹正文已核实；只有出版社目录页。
3. 不能把 6 个 TOC_ONLY 点写成 SOURCE_VERIFIED。
4. 不能把磁盘调度/格式化/SSD写成 2027 明确考点。
5. 不能把本批 `PROPOSED-*` 当作正式 ID。
6. 不能把 25 道真题映射当作官方答案。
