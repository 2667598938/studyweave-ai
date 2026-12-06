# W49-A 批次记录

- 批次编号：W49
- 生产者：StudyWeave Work A
- 基准提交：`0938579871568e8656072b367f4b4017ab29dc17`
- 分支：`content/w49-a-ct06-07-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w49.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ct06+ct07.md`、`ct06+ct07-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ct06+ct07-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w49.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 19；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 19。
- 来源 9；来源映射 19 行。
- 真题来源 3；真题映射 3；真题覆盖 19 行。
- 术语 18；公式线索 5；taxonomy 19 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 5、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CT06 9 + CT07 10 共 19 个候选，拆 6 组。
- 建立 8 类来源：03A目录、SWJTU GitHub ch6/ch7/PID、清华社目录、NJU GitLab 笔记、3份公开课程期末卷。
- 核对超前/滞后/超前滞后/反馈/PID/整定、典型非线性/相平面/描述函数。
- 登记无官方考纲、无统考真题、抗饱和/验证/继电/奇点/稳定性缺口。
- 目检三份课程卷，登记 3 道 DIRECT/ENRICHMENT_ONLY。

## 未完成任务

- Work B 校正/非线性正文、抗饱和、验证、继电/奇点、非线性稳定性未完成。
- 2027 控制类官方考纲与统考真题未取得。

## 待审核事项

1. 控制类官方考纲。
2. 统考真题。
3. 抗积分饱和。
4. 校正前后验证。
5. 继电/奇点分类。
6. 非线性稳定性判据。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CT06/CT07 正文 | PENDING | 考纲/真题不足 |
| 2027 控制类考纲 | 未取得 | 科目待确认 |
| 统考真题 | 未取得 | 仅课程卷 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`46c8905af0992072db00168694f66d47bb0add3b`
- 记录提交：`faad3c128253ba39da9dec0e26500f09338516b5`

## 下一批任务

**W50**：CT08+CT09 离散控制与现代控制。启动前读取 Work B/C 最新提交与交接资料。
