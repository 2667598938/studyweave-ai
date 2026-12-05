# W03-A 批次记录

- 批次编号：W03
- 生产者：Doubao-Work-A
- 基准提交：`44fcc41f701a3b0a195280efd63e5641346814f0`
- 分支：`content/w03-a-ds01-03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 28 个文件（27 个顶层文件 + `tools/validate_w03.py`；`manifest.json` 的 `file_count` 为 26，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ds01-03.md`、`ds01-03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 分章来源映射 | `ds01-source-map.csv`、`ds02-source-map.csv`、`ds03-source-map.csv` | 3 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w03.py` | 1 |
| 合计 | — | 28 |

## 实际数量

- 知识点 36：DS01 7、DS02 12、DS03 17。
- 2027 条目 12：DS01 2、DS02 4、DS03 6。
- 来源 11；来源验证 11；来源映射 56 行。
- 真题来源 3；真题映射 5；真题覆盖 36 行。
- 术语 51；公式线索 6；taxonomy 36 行；缺口 14 行。
- 五态来源：EXCERPT_VERIFIED 7、BIBLIO_VERIFIED 4、LOCATED 0、RIGHTS_CLEARED 0。

## 已完成任务

- 确定 W03 范围：DS01–DS03，36 个候选点。
- 逐条读取 2027 数据结构 12 个条目，并建立 03A 候选→条目映射。
- 读取 2013 数据结构对应条目，完成 DS01–DS03 差异对比。
- 建立 11 个来源记录（2027 转载件/书目页、2013 存档、严蔚敏第 2 版目录、第 5 章样张、ODS、三卷真题、真题目录页、OpenDSA 目录），逐条登记权利与验证状态。
- 36 点全部建立来源映射（含 2 个 `NO_DIRECT_TEXT` 缺口行）。
- 36 点全部建立 taxonomy 交叉（29 exact / 4 partial / 3 missing）。
- 5 道真题登记为 VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED；未写官方答案。
- 建立 14 条缺口、14 条目录问题、Work B/C 交接单。
- 生成 manifest/SHA256 与离线 validator。

## 未完成任务

- 2027 正式大纲原件未取得；所有 2027 结论仍为 `CONFIRMED_AGAINST_REPRODUCTION`。
- 严蔚敏第 2 版正文未取得；第 1–4 章只有目录，第 5 章样张版本未匹配。
- 静态链表、有序表合并、快慢指针、栈队列互相实现、三对角矩阵公式未闭合。
- 官方真题答案/评分标准未取得。
- 3 个 taxonomy 缺口原子未获批准；`PROPOSED-DS-*` 只是建议。

## 待审核事项

- 36 点全部 `NOT_REVIEWED` / `NOT_IMPORTABLE`。
- 6 个 HIGH 缺口（GAP-001..006）需要在统一审计时优先处理。
- 第 5 章样张的版权与版本需 Work A/项目所有者确认；本批未提交样张文本，仅登记 URL 与 SHA。
- 2027 转载件“并查集机器应用”疑为“及其应用”，需正式原件校对。

## 依赖缺口

- Work B 需要：定义、正文、公式推导、例题；本批只给来源映射与缺口，不写正文。
- Work C 需要：动画/视频脚本、题库、评测；本批只给可用的知识点、真题主题、来源边界。
- 与 Work B/C 的交接见 `HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`。

## GitHub 提交 SHA

- 内容提交：`65441aea92e7d1fabf1ce193331afe05007a50a7`
- 记录提交：`c7828759d1bb5d5fd8372696b75e389cd86af751`
- 最终元数据提交：见远端分支 HEAD；本记录不重复记录自身 SHA（与 W02 口径一致）。

## 下一批任务

- W04-A 候选：DS04–DS05（树与二叉树 26 点 + 图 19 点，共 45 点）。
- 若单批过大，按 DS04 / DS05 拆子批；启动前读取 Work B/C 最新提交与交接资料，并复核本批 HIGH 缺口是否已补。
