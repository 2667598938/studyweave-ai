# W03a · Work B · 408 操作系统 OS03 同步、互斥与死锁（K-OS03-001…005）

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包是 W03（OS03）章级批次的第一个子批次，只覆盖 5 个知识点：临界资源与临界区、互斥访问四原则、软件实现方法、硬件实现方法、互斥锁。W03b（006…010）、W03c（011…014）、W03d（015…017）尚未生产；编号与公式标签延续，不重定义。

## 一、范围

| 编号 | 知识点 | 正文 |
| --- | --- | --- |
| K-OS03-001 | 临界资源与临界区 | `lessons/K-OS03-001.md` |
| K-OS03-002 | 互斥访问四原则 | `lessons/K-OS03-002.md` |
| K-OS03-003 | 软件实现方法 | `lessons/K-OS03-003.md` |
| K-OS03-004 | 硬件实现方法 | `lessons/K-OS03-004.md` |
| K-OS03-005 | 互斥锁 | `lessons/K-OS03-005.md` |

范围依据 2027 大纲转载件 `SRC-003` 的“二、（三）1–3”；官方原件未取得，`syllabus_status=PROVISIONAL_AGAINST_REPRODUCTION`。管程 K-OS03-010 为 `HISTORICAL_SCOPE`（2027 转载件未列），不在本批。

## 二、包里有什么

| 目录/文件 | 内容 | 数量 |
| --- | --- | --- |
| `knowledge/knowledge-points.csv` | 知识点主表 | 5 行 |
| `lessons/` | B01–B21 完整正文 | 5 篇，42,155 字符 |
| `knowledge/structured-blocks.jsonl` | 结构化块（候选） | 105 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片（派生） | 128 条 |
| `formula/formulas.json` | 公式、变量、条件、来源字段 | 15 条 |
| `examples/examples.json` | 原创例题 | 20 条 |
| `terminology/terms.csv` | 术语词典 | 40 条 |
| `comparison/concept-comparisons.md` | 概念对照与辨析 | 1 份 |
| `review/misconceptions.csv` | 易错清单 | 35 条 |
| `review/flashcards.jsonl` | 主动回忆卡片 | 30 张 |
| `review/chapter-summary.md` | 章节复习提纲 | 1 份 |
| `review/study-route.md` | 分级学习路线 | 1 份 |
| `relations/prerequisites.csv` | 章内先修边 | 15 条 |
| `relations/cross-chapter-links.csv` | 跨章关联边 | 16 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | 20 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级检查 | 108 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告（含未运行项） | 1 份 |
| `import/field-mapping.csv` | 候选字段映射（未批准） | 26 条 |
| `import/open-issues.md` | GAP、继承问题与遗留 | 1 份 |
| `HANDOFF-TO-WORK-C.md` | 交 Work C 的媒体/题库说明 | 1 份 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希与状态 | 见文件 |

## 三、状态口径（不得改写）

| 项 | 结果 | 说明 |
| --- | --- | --- |
| 正文草稿 | 5/5 | B01–B21 齐全，未审 |
| 来源核验 | 0 完整 / 5 部分 | 出版社目录页、章节名、公开链接已核；原件与授权未取得 |
| 内容审核 | 0 | 无独立学科审稿；AI 自检不计审稿 |
| 真题 | 0 | 5 个槽位 `UNVERIFIED_PENDING`；无原卷不填 |
| 导入 | 0 | `blocks`/`chunks`/公式/例题均无获批契约 |
| 媒体 | 0 验收 | Work C 设计稿未确认，Work B 只给需求 |

## 四、与 W02、原包的关系

- 基准提交 `5b5951e9bf0af9ecd4b22cd9b51b19e1f34b7ec1`（W02c 记录提交）；原包 `content-assets/batch-01-408-os/OS02` 保持不动。
- 本包在 `content-assets/w03a/work-b/OS03` 新建，不覆盖、不删除 W01/W02 或原包任何文件。
- Work A 的 OS03 来源图与 17 个稳定 ID 只读引用；管程 K-OS03-010 必须标 `HISTORICAL_SCOPE`，本批不涉及。
- 公式编号从 `F-OS03-001` 起；本子批用 `001/001b/001c`…`005/005b/005c`，W03b 从 006 起延续，不重排。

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
