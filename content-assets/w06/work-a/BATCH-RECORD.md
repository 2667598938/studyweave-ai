# W06-A 批次记录

- 批次编号：W06
- 生产者：Doubao-Work-A
- 基准提交：`145547805d07152278b9d1fb42c02dfacfb2a893`
- 分支：`content/w06-a-ds06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w06.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ds06.md`、`ds06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ds06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w06.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 21：DS06 21。
- 2027 叶子条目 11；全部 `EXACT`；大纲关联 22（005 复用）。
- 来源 22；来源验证 22；来源映射 29 行。
- 真题来源 3；真题映射 9（全部 DIRECT）；真题覆盖 21 行。
- 术语 30；公式线索 4；taxonomy 21 行；缺口 12 行。
- 五态来源：EXCERPT_VERIFIED 18、BIBLIO_VERIFIED 4、LOCATED 0、RIGHTS_CLEARED 0。

## 已完成任务

- 确定 W06 范围：DS06 查找，21 个候选、11 个 2027 叶子条目。
- 逐条读取 2027 六（一）至六（九）与 2013 四（四）/五、查找，完成 BST/AVL 迁移、分块/红黑/串匹配新增对比。
- 建立 22 个来源：2027 转载件/书目页、2013 存档、14 个 OpenDSA 查找/树/哈希模块、UBC KMP 讲义、三卷真题、真题目录页。
- 核读 OpenDSA §178/179/180/93/94/197/152/127/128/130/131/132/134 与 UBC KMP pp.1–3。
- 目检 2025 Q7–Q9、2024 Q5–Q7、2019 Q4/Q8–Q9，登记 9 道 DIRECT。
- 生成全部 CSV/JSONL/Markdown/JSON 与 validator。

## 未完成任务

- Work B 正文、算法步骤、公式推导、例题、术语定稿未完成。
- Work C 动画/实验/视频/题库未开始。
- 红黑树、分块查找无直接正文。
- B 树阶/关键字数、KMP next/nextval 中文口径未核。
- 严蔚敏第 7 章查找未取得。

## 待审核事项

1. 红黑树性质、插入变色/旋转、黑高。
2. 分块查找索引表结构、ASL 公式。
3. AVL 平衡因子与 LL/RR/LR/RL 命名。
4. KMP next 与 nextval 的中文教材口径。
5. 2025 Q8 的 4 阶 B 树计数公式。
6. 22 个来源的权利状态；OpenDSA 许可条款。
7. 9 道真题的题面转录与答案。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS06 正文 | PENDING | 算法/公式无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 严蔚敏第 7 章 | 未取得 | 红黑树/B 树阶/KMP 中文口径不足 |
| 官方真题答案 | 未取得 | 全部 NOT_OFFICIAL_VERIFIED |
| 红黑树/分块查找来源 | 未取得 | 只能 TOC_ONLY |

## GitHub 提交 SHA

- 内容提交：`e5c3bce1bc8ecc03b7e04e6b328681bb6a13e048`
- 记录提交：`e616755a98dcfc3b67e880f4ea4894e89cc9dd52`

## 下一批任务

**W07**：DS07 排序（预计 16 个 03A 候选点；2027 七（一）至七（十二））。启动前读取 Work B/C 最新提交与交接资料。
