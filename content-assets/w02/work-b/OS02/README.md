# W02a · Work B · 408 操作系统 OS02 进程、线程与调度（K-OS02-001…005）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W02（OS02）章级批次的第一个子批次，只覆盖 5 个知识点：PCB、状态转换、创建与终止、进程通信、线程模型。W02b（006…010）与 W02c（011…015）另行生产，编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS02-001 | 进程控制块（PCB） | `lessons/K-OS02-001.md` |
| K-OS02-002 | 进程状态转换 | `lessons/K-OS02-002.md` |
| K-OS02-003 | 进程创建与终止 | `lessons/K-OS02-003.md` |
| K-OS02-004 | 进程通信（含信号） | `lessons/K-OS02-004.md` |
| K-OS02-005 | 线程与线程实现模型 | `lessons/K-OS02-005.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（一）1–5”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。

## 二、包里有什么

| 目录/文件 | 内容 | 数量 |
| --- | --- | --- |
| `knowledge/knowledge-points.csv` | 知识点主表 | 5 行 |
| `lessons/` | B01–B21 完整正文 | 5 篇，53,965 字符 |
| `knowledge/structured-blocks.jsonl` | 结构化块（候选） | 105 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片（派生） | 143 条 |
| `formula/formulas.json` | 公式、变量、条件、来源字段 | 15 条 |
| `examples/examples.json` | 原创例题 | 22 条 |
| `terminology/terms.csv` | 术语词典 | 53 条 |
| `comparison/concept-comparisons.md` | 概念对照与辨析 | 1 份 |
| `review/misconceptions.csv` | 易错清单 | 35 条 |
| `review/flashcards.jsonl` | 主动回忆卡片 | 30 张 |
| `review/chapter-summary.md` | 章节复习提纲 | 1 份 |
| `review/study-route.md` | 分级学习路线 | 1 份 |
| `relations/prerequisites.csv` | 章内先修边 | 10 条 |
| `relations/cross-chapter-links.csv` | 跨章关联边 | 14 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | 20 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级检查 | 108 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告（含未运行项） | 1 份 |
| `import/field-mapping.csv` | 候选字段映射（未批准） | 26 条 |
| `import/open-issues.md` | GAP、R1–R11 处理与遗留 | 1 份 |
| `HANDOFF-TO-WORK-C.md` | 交 Work C 的媒体/题库说明 | 1 份 |
| `BATCH-RECORD.md` | 批次记录（批次号、基准、交付、缺口、提交） | 1 份 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希与状态 | 见文件 |

## 三、状态口径（不得改写）

| 项 | 结果 | 说明 |
| --- | --- | --- |
| 正文草稿 | 5/5 | B01–B21 齐全，未审 |
| 来源核验 | 0 完整 / 5 部分 | 出版社目录页、章节名、公开链接已核；原件与授权未取得 |
| 内容审核 | 0 | 无独立学科审稿；AI 自检不计审稿 |
| 真题 | 0 | 5 个槽位 `UNVERIFIED_PENDING`；无原卷不填 |
| 导入 | 0 | `blocks`/`chunks`/公式/例题均无获批契约 |
| 媒体 | 0 验收 | Work C 设计稿未验收，Work B 只给需求 |

## 四、与原包的关系

- 基准提交 `8e2c287b5f8030af5877b30715879ce5009125f7`；原包 `content-assets/batch-01-408-os/OS02` 保持不动，作为 B01 基线。
- 本包在 `content-assets/w02/work-b/OS02` 新建，不覆盖、不删除原包任何文件。
- Work A 的 R1–R11 修订在本包执行：OSTEP 线程章节改为 Ch.26/27；2.3 页码改 p.42；公式补 `source_refs/origin_type`；来源表状态统一“目录已核，正文未核”。详见 `import/open-issues.md`。
- 公式编号延续原包 `F-OS02-001…015b`；本子批新增的容量/占比/PID 辅助公式用 `F-OS02-001b/001c`、`F-OS02-002b/002c`、`F-OS02-003b/003c`、`F-OS02-004b/004c`、`F-OS02-005b/005c`，不重排既有编号。

## 五、如何校验

```bash
python3 tools/build_blocks.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```

`validate_pack.py` 只做机器可判定项：编码、可解析性、编号唯一、外键存在、计数一致、哈希可复算。它不判断教学正确性、不判断版权合规、不替代独立审稿。

## 六、明确不做

- 不生产 Work A 的来源研究、考纲/真题、知识目录；
- 不生产 Work C 的动画、实验、视频、原创题库、知识图谱、教学评测；
- 不改 main，不改其他 Work 目录，不删除历史成果；
- 不把原创例题称真题，不把 AI 自检称独立审稿，不把转载件称官方原件。
