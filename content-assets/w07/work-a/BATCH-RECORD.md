# W07-A 批次记录

- 批次编号：W07
- 生产者：Doubao-Work-A
- 基准提交：`fadc5e9e504c934e28766619c6814dbe8cbb5435`
- 分支：`content/w07-a-ds07-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w07.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ds07.md`、`ds07-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ds07-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w07.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 17：DS07 17；范围内 16、范围外 1。
- 2027 叶子条目 12；全部 `EXACT`；大纲关联 16。
- 来源 21；来源验证 21；来源映射 29 行。
- 真题来源 3；真题映射 9（全部 DIRECT）；真题覆盖 17 行。
- 术语 30；公式线索 4；taxonomy 17 行；缺口 12 行。
- 五态来源：EXCERPT_VERIFIED 17、BIBLIO_VERIFIED 4、LOCATED 0、RIGHTS_CLEARED 0。

## 已完成任务

- 确定 W07 范围：DS07 排序 17 个候选、12 个 2027 叶子条目。
- 逐条读取 2027 七（一）至七（十二）与 2013 六、排序，完成 12 条对应关系与“比较/应用”合并对比。
- 建立 21 个来源：2027 转载件/书目页、2013 存档、13 个 OpenDSA 排序模块、1 个 GitHub 败者树实现、三卷真题、真题目录页。
- 核对稳定性/直接插入/起泡/选择/希尔/快速/堆/归并/基数/外部排序/置换选择。
- 目检 2025 Q10–Q11、2024 Q8–Q11、2019 Q7/Q10–Q11，登记 9 道 DIRECT。
- 生成全部 CSV/JSONL/Markdown/JSON 与 validator。

## 未完成任务

- Work B 正文、排序算法步骤、复杂度推导、例题、题库未完成。
- Work C 动画/实验/视频/题库未开始。
- 败者树无直接正文；折半插入无直接正文。
- k 路归并虚段公式、希尔平均复杂度证明未取得。
- 严蔚敏第 8 章排序未取得。

## 待审核事项

1. 败者树的构造、调整与“冠军”含义。
2. 折半插入的查找/移动过程与稳定性。
3. 希尔增量序列选择与平均复杂度证明。
4. k 路归并虚段/最佳归并公式（2019 Q11）。
5. 2025 Q11 按趟序列识别算法的完整表格。
6. 21 个来源的权利状态；OpenDSA 许可条款；GitHub 仓库 LICENSE。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS07 正文 | PENDING | 算法/公式无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 严蔚敏第 8 章 | 未取得 | 折半插入/外部排序/败者树中文口径不足 |
| 官方真题答案 | 未取得 | 全部 NOT_OFFICIAL_VERIFIED |
| 败者树来源 | 仅有 GitHub README | 只能 PARTIAL |

## GitHub 提交 SHA

- 内容提交：`495bdbb8a9366d2c7553ea3e80ca90116efd6605`
- 记录提交：`5da20013d8a6a1ec05984301749b3beb0a0f5cf0`

## 下一批任务

**W08**：CO01 计算机组成原理概述（03A CO01 候选；2027 一、计算机系统概述）。启动前读取 Work B/C 最新提交与交接资料。
