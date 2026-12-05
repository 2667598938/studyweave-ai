# W05-A 批次记录

- 批次编号：W05
- 生产者：Doubao-Work-A
- 基准提交：`2df248cd822869c8d31557b1bef6d7b838ff5d02`
- 分支：`content/w05-a-ds05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w05.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ds05.md`、`ds05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ds05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w05.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 19：DS05 19。
- 2027 叶子条目 10；`EXACT` 9、`PARTIAL` 1（A04 含 019）。
- 来源 15；来源验证 15；来源映射 23 行。
- 真题来源 3；真题映射 4（DIRECT 3、NO_CANDIDATE 1）；真题覆盖 19 行。
- 术语 26；公式线索 4；taxonomy 19 行；缺口 11 行。
- 五态来源：EXCERPT_VERIFIED 12、BIBLIO_VERIFIED 3、LOCATED 0、RIGHTS_CLEARED 0。

## 已完成任务

- 确定 W05 范围：DS05 图，19 个候选、10 个 2027 叶子条目。
- 逐条读取 2027 五（一）至五（四）4 与 2013 四、图，完成存储条目差异对比。
- 建立 15 个来源：2027 转载件/书目页、2013 存档、OpenDSA 8 个图模块、三卷真题、真题目录页。
- 抓取并核读 OpenDSA §18.1/18.2/18.3/18.4/18.5/18.6/18.7/18.8 正文。
- 目检 2025 Q6、2024 Q4、2019 Q5–Q6，登记 4 道题（3 DIRECT + 1 NO_CANDIDATE）。
- 生成全部 CSV/JSONL/Markdown/JSON 与 validator。

## 未完成任务

- Work B 正文、算法推导、例题、术语定稿未完成。
- Work C 动画/实验/视频/题库未开始。
- 十字链表/邻接多重表、AOE/关键路径无直接正文。
- 图算法复杂度无 2027 独立条目；2019 Q6 表达式 DAG 无候选。
- 严蔚敏第 7 章图未取得。

## 待审核事项

1. 十字链表/邻接多重表的结构定义与中文教材页码。
2. AOE/关键路径的 ve/vl/e/l 计算与 2019 Q5 题面。
3. 图算法复杂度 019 是否保留为 PARTIAL，或拆入综合应用。
4. 2019 Q6 表达式 DAG 是否新建候选。
5. 15 个来源的权利状态；OpenDSA 模块许可条款。
6. 2025 Q6、2024 Q4、2019 Q5 的题面转录与答案。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS05 正文 | PENDING | 算法/公式无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 严蔚敏第 7 章 | 未取得 | 十字链表/多重表/AOE 中文口径不足 |
| 官方真题答案 | 未取得 | 全部 NOT_OFFICIAL_VERIFIED |
| 表达式 DAG 候选 | 未批准 | 2019 Q6 只能 NO_CANDIDATE |

## GitHub 提交 SHA

- 内容提交：`e95bf6a6ef5698f7e93f80700b6c7012ae06e505`
- 记录提交：`f82dc506be9175b2cf09a56bded4ac7783a869da`

## 下一批任务

**W06**：DS06 查找（21 个 03A 候选点；2027 六（一）至六（九））。启动前读取 Work B/C 最新提交与交接资料。
