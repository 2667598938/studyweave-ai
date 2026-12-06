# W17-A 批次记录

- 批次编号：W17
- 生产者：StudyWeave Work A
- 基准提交：`0bdac70e88168ded1cf0066620fa996ea8c9838d`
- 分支：`content/w17-a-net04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w17.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-net04.md`、`net04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `net04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w17.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 19；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 19。
- 来源 9；来源映射 19 行。
- 真题来源 3；真题映射 2；真题覆盖 19 行。
- 术语 19；公式线索 2；taxonomy 19 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 9、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 NET04 19 个候选、8 个 2027 叶子条目。
- 建立 9 个来源：2027/2013、GitHub 第4章、RFC1122、三卷真题、目录页。
- 核对 IPv4/CIDR/ARP/DHCP/ICMP/NAT/IPv6/路由。
- 目检 2025 Q36/Q37，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、移动IP、AS、路由器组成未完成。
- 教材正文、2027 正式原件未取得；GitHub 仅旁证。

## 待审核事项

1. 移动IP是否补候选。
2. B01/B02/B05/B08 子点补全。
3. GitHub 笔记引用范围。
4. 2024/2019 NET04 题是否遗漏。
5. 9 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B NET04 正文 | PENDING | 移动IP/AS 无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 教材正文 | 未取得 | 路由协议细节不足 |
| 官方真题答案 | 未取得 | 2 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`ed23b007f3ecef743c40c8f9ab607ac8d49c6f5a`
- 记录提交：`d2351fd6e2bc28fb4536cc51ff3981454ccc376f`

## 下一批任务

**W18**：NET05 传输层（03A NET05 候选；2027 五、传输层）。启动前读取 Work B/C 最新提交与交接资料。
