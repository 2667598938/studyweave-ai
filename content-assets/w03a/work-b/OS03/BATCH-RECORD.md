# W03a 批次记录

## 一、批次标识

| 项 | 值 |
| --- | --- |
| 批次编号 | W03a |
| 上级章批 | W03（OS03 同步、互斥与死锁） |
| 生产者 | Work B（AI 内容生产） |
| 生产模式 | W01–W55 连续批量生产；不逐批等待独立审计/人工确认 |
| 基准提交 | `5b5951e9bf0af9ecd4b22cd9b51b19e1f34b7ec1`（W02c 记录提交） |
| 工作分支 | `content/w03a-b-os03-editorial` |
| 交付目录 | `content-assets/w03a/work-b/OS03` |
| 父目录状态 | `main` 未修改；W01/W02 包未修改；原 OS02 包未修改 |

## 二、范围与知识点

| 序号 | 知识点 | 标题 | 正文 |
| --- | --- | --- | --- |
| 1 | K-OS03-001 | 临界资源与临界区 | `lessons/K-OS03-001.md` |
| 2 | K-OS03-002 | 互斥访问四原则 | `lessons/K-OS03-002.md` |
| 3 | K-OS03-003 | 软件实现方法 | `lessons/K-OS03-003.md` |
| 4 | K-OS03-004 | 硬件实现方法 | `lessons/K-OS03-004.md` |
| 5 | K-OS03-005 | 互斥锁 | `lessons/K-OS03-005.md` |

W03b（006–010）、W03c（011–014）、W03d（015–017）未生产。W03 共 17 个稳定 ID；本批只取前 5 个，属推断拆批，待最终路线表核对。

## 三、交付文件与实际数量

| 文件/目录 | 内容 | 实际数量 |
| --- | --- | --- |
| `lessons/K-OS03-001…005.md` | B01–B21 完整正文 | 5 篇，42,155 字符 |
| `knowledge/knowledge-points.csv` | 知识点主表 | 5 行 |
| `knowledge/structured-blocks.jsonl` | 结构化块 | 105 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片 | 128 条 |
| `formula/formulas.json` | 公式（含变量/条件/来源） | 15 条 |
| `examples/examples.json` | 原创例题 | 20 条 |
| `terminology/terms.csv` | 术语 | 40 条 |
| `review/misconceptions.csv` | 易错点 | 35 条 |
| `review/flashcards.jsonl` | 卡片 | 30 张 |
| `comparison/concept-comparisons.md` | 概念对照 | 1 份 |
| `review/chapter-summary.md` | 章节总结 | 1 份 |
| `review/study-route.md` | 学习路线 | 1 份 |
| `relations/prerequisites.csv` | 先修边 | 15 条 |
| `relations/cross-chapter-links.csv` | 跨章边 | 16 条 |
| `sources/source-references.csv` | 来源登记 | 5 条 |
| `media/teaching-requirements.csv` | 媒体需求 | 20 条 |
| `import/field-mapping.csv` | 候选字段映射 | 26 条 |
| `quality/editorial-checklist.csv` | 逐点 20 维 + 8 项包级 | 108 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告 | 1 份 |
| `import/open-issues.md` | 缺口台账 | 1 份 |
| `HANDOFF-TO-WORK-C.md` | Work C 交接 | 1 份 |
| `manifest.json` / `SHA256SUMS.txt` | 哈希清单 | 见文件 |

公式编号：`F-OS03-001/001b/001c`、`002/002b/002c`、`003/003b/003c`、`004/004b/004c`、`005/005b/005c`。W03b 从 006 起，禁止重号。

## 四、已完成

- [x] 读取 Work A 的 OS03 来源图、研究提纲、交接说明。
- [x] 建立独立工作树/分支/目录。
- [x] 写出 K-OS03-001…005 五篇 B01–B21 正文。
- [x] 生成 15 公式、20 例题、40 术语、35 易错、30 卡片。
- [x] 生成 105 结构化块、128 检索分片。
- [x] 生成知识点表、15 先修边、16 跨章边、5 来源、20 媒体需求、26 字段映射、108 检查项。
- [x] 写概念对照、章节总结、学习路线、Work C 交接、open-issues、质量报告。
- [x] 修正来源编号不统一、K-004 标题错字、K-005 字符量偏低。
- [x] 机器校验：315 项，通过 315，错误 0，`FORMAT_VALID`。
- [x] 来源 ID 对照表（`sources/source-id-crosswalk.md`）。
- [x] 提交、推送、回读核验：内容提交 `eea6f08`，记录提交 `6382dd7`，远程 36/36 blob 一致。

## 五、未完成/待审核

| 项 | 状态 | 说明 |
| --- | --- | --- |
| 独立学科审稿 | 未做 | 0 人；AI 自检不计审稿 |
| 教材正文核对 | 未做 | 只有出版社目录页，页码为章节级 |
| 公式逐条复算 | 已自检 | 未独立复核 |
| 例题试测 | 未做 | 20 题均为原创，未做难度校准 |
| 真题映射 | 0 条 | 5 个槽位全空 |
| Work C 媒体验收 | 0 条 | 仅需求交接 |
| 导入映射批准 | 未做 | 26 条均 CANDIDATE |

## 六、依赖与缺口

- 依赖 Work A：OS03 稳定 ID、来源图、2027 转载件范围。已读取，未改写。
- 依赖 Work C：媒体/题库实际生产与验收。未完成。
- 依赖最终审计：55 批后的统一审计、集中整改、正式导入。未开始。
- 本批不阻塞后续：已知缺口登记到 `import/open-issues.md`，继续 W03b。

## 七、Git 记录

| 项 | 值 |
| --- | --- |
| 内容提交 SHA | `eea6f08cabc1d13c4a2c95da9c7e50fbd964c3aa` |
| 记录提交 SHA | `6382dd78458fc3e5466496ac13fa31dead9aeacd` |
| 远程分支 HEAD | `6382dd78458fc3e5466496ac13fa31dead9aeacd`（回读时） |
| 回读核验 | 通过：本地/远程 36 个条目逐条 blob 一致 |
| 文件 blob 一致数 | 36/36 |

## 八、下一批

W03b：K-OS03-006…010（信号量与 PV、生产者—消费者、读者—写者、哲学家进餐、管程）。

前置核对：
1. 公式编号从 `F-OS03-006` 起。
2. 术语编号从 `T-OS03-041` 起。
3. 管程 K-OS03-010 标 `HISTORICAL_SCOPE`，2027 转载件未列，不写成必考。
4. 条件变量 K-OS03-011 属 W03c；W03b 若提及只做前向引用，不提前定义。
5. 媒体需求编号从 `MR-OS03-006-*` 起，避免与 W03a 重号。
