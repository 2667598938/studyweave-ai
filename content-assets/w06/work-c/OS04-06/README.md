# W06 · OS04–OS06 跨包合并审计包

**Work C / 内容生产中心**
**批次**：W06（OS04–OS06 收口：不是新章节生产）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w06-c-os04-06-consolidation`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**状态**：`FORMAT_OK / CONSOLIDATION_ONLY / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论先行

W06 把 W03a、W03b、W03c、W04a、W04b、W05 六个已推送教学包合并为 **OS04–OS06 统一索引**：

- 47 个知识点：OS04 23 个、OS05 16 个、OS06 8 个。
- 83 条知识点关系边；21 条跨包待解析关系全部在合并层解析，0 条遗留 pending。
- 188 道题、188 条测评关系、47 动画/实验/视频索引、94 份字幕的归属统一。
- 95 条跨包缺口记录（按源包合并，未去重语义；逐条保留来源与状态）。

**W06 不生产新正文、不渲染媒体、不运行实验、不替代最终审计。** 所有资产仍为 `DRAFT_PREDESIGN` / `WORK_B_PENDING` / `NOT_REVIEWED` / `NOT_IMPORTABLE`。

## 2 合并范围

| 批次 | 分支 | 知识点 | manifest |
|---|---|---|---|
| W03a | `content/w03a-c-os04a-teaching-assets` | 8 | 82 文件 / 364,018 B |
| W03b | `content/w03b-c-os04b-teaching-assets` | 8 | 82 文件 / 355,525 B |
| W03c | `content/w03c-c-os04c-teaching-assets` | 7 | 76 文件 / 314,149 B |
| W04a | `content/w04a-c-os05a-teaching-assets` | 8 | 82 文件 / 366,839 B |
| W04b | `content/w04b-c-os05b-teaching-assets` | 8 | 82 文件 / 353,968 B |
| W05 | `content/w05-c-os06-teaching-assets` | 8 | 82 文件 / 364,561 B |

**章节闭合**：OS04 由 W03a/b/c 三包组成；OS05 由 W04a/b 两包组成；OS06 由 W05 单包组成。合并层不复制原包资产，只引用其路径、HEAD、数量与状态。

## 3 交付物

| 文件 | 内容 |
|---|---|
| `index/package-index.csv` | 6 包的 branch/HEAD/root/数量/校验 |
| `index/knowledge-index.csv` | 47 个知识点的章节、标题、源包、媒体/题量归属 |
| `graph/merged-nodes.csv` | 47 个合并知识点节点 |
| `graph/merged-edges.csv` | 83 条知识点关系边 |
| `graph/pending-relations.csv` | 0 条未解析（仅表头） |
| `inventory/cross-package-dependencies.csv` | 21 条跨包关系解析记录 |
| `inventory/consolidated-gap-register.csv` | 95 条源包缺口记录 |
| `contracts/status-registry.csv` | 包/图谱/依赖/媒体/审核/导入状态 |
| `quality/consolidation-validation.json` | 12 项合并结构校验 |
| `quality/quality-report.md` | 合并质量结论与限制 |

## 4 合并规则

1. **不覆盖**：原六个包保持在各自分支与目录，W06 只新建合并层。
2. **只引用**：不复制正文、分镜、题库、字幕；以 `source_batch` + `source_root` + 原包 `manifest` 追溯。
3. **解析而非删除**：21 条 pending 全部转成合并边；原包 pending 文件不改，保留历史。
4. **失败保留**：源包缺口、Work B 缺失、教材目录级缺口、CLUE_ONLY 公式原样登记，不在合并层“洗白”。
5. **状态最严**：合并节点状态取 `DRAFT_PREDRAFT_WORK_B_PENDING`；导入仍 `NOT_IMPORTABLE`。

## 5 关键限制

- Work B OS04–OS06 正文/公式仍未推送，所有 block_id 为空。
- 原包媒体/实验/视频未实现；W06 只合并索引，不产生成品。
- 题库未专家审核、未试测；数值只到“内部复算”。
- OS04 的 W03c 校验 96/96，其余 99/99；格式通过不等于学科验收。
- 下一批 W07 需要新章节/新学科路线与 Work A 来源；在路线未确认前不得假定 W07 内容。

## 6 校验

`quality/consolidation-validation.json`：12/12 PASS，覆盖 6 包索引、47 知识点、无重复节点、83 边端点合法、21 条 pending 全部解析、188 题/188 测评、缺口登记、main 未改。

**合并格式通过 ≠ 学科验收、媒体验收或导入验收。**
