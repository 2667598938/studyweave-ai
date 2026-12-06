# W48-A 批次记录

- 批次编号：W48
- 生产者：StudyWeave Work A
- 基准提交：`9dc3c444c26a86a86f70fb1c7ce1bd5573fd2cc1`
- 分支：`content/w48-a-ct04-05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w48.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ct04+ct05.md`、`ct04+ct05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ct04+ct05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w48.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 23；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 23。
- 来源 9；来源映射 23 行。
- 真题来源 3；真题映射 3；真题覆盖 23 行。
- 术语 23；公式线索 6；taxonomy 23 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 1。

## 已完成任务

- 确定 CT04 10 + CT05 13 共 23 个候选，拆 6 组。
- 建立 8 类来源：03A目录、SWJTU GitHub ch4/ch5、清华社目录、NJU GitLab 笔记、Åström 开放教材站点、3份公开课程期末卷。
- 核对幅值/相角条件、实轴/渐近线/分离/起止角/虚轴、广义根轨迹、频率特性/Bode/Nyquist、裕度/闭环。
- 登记无官方考纲、无统考真题、起止角/广义/绕点/闭环缺口。
- 目检三份课程卷，登记 3 道 DIRECT/ENRICHMENT_ONLY。

## 未完成任务

- Work B 根轨迹/频域正文、起止角、广义根轨迹、绕点、闭环频响未完成。
- 2027 控制类官方考纲与统考真题未取得。

## 待审核事项

1. 控制类官方考纲。
2. 统考真题。
3. 起止角推导。
4. 零度/参数根轨迹。
5. 绕点方向图示。
6. 闭环频响/带宽。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CT04/CT05 正文 | PENDING | 考纲/真题不足 |
| 2027 控制类考纲 | 未取得 | 科目待确认 |
| 统考真题 | 未取得 | 仅课程卷 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`6766a5b08c3dccbf30f6686937d6e30b59864c0b`
- 记录提交：`ffab598a3b890281ba20351a0c36a958db40ff58`

## 下一批任务

**W49**：CT06+CT07 系统校正与非线性。启动前读取 Work B/C 最新提交与交接资料。
