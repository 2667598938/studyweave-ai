# W09d · DS03 全章合并索引包

**Work C / 内容生产中心**
**批次**：W09d（DS03 001–017 合并索引）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w09d-c-ds03-consolidation`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**状态**：`MERGED_INDEX_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 性质

本包只做**跨三个内容包的索引与一致性检查**，不复制、不改写、不覆盖 W09a/W09b/W09c 的任何资产。合并索引不等于学科验收，也不改变原包 `DRAFT` / `WORK_B_PENDING` / `NOT_REVIEWED` 状态。

## 2 合并范围

| 包 | 分支 | HEAD | 资产提交 | 范围 | manifest | 校验 |
|---|---|---|---|---|---|---|
| W09a | `content/w09a-c-ds03a-teaching-assets` | `4a58885` | `55732a5` | K-DS03-001..006 | 70 / 274,280 B | 96/96 |
| W09b | `content/w09b-c-ds03b-teaching-assets` | `1cf1c13` | `658a011` | K-DS03-007..012 | 70 / 277,844 B | 96/96 |
| W09c | `content/w09c-c-ds03c-teaching-assets` | `ad0c3c4` | `55e2031` | K-DS03-013..017 | 64 / 240,197 B | 93/93 |

合计：**17 个知识点、111 条边、34 项缺口、2 条跨包依赖**。

## 3 目录

```
DS03-all/
├── README.md
├── HANDOFF-TO-CODEX.md
├── index/
│   ├── package-index.csv      # 3 包实际 manifest/HEAD
│   └── knowledge-index.csv    # 17 知识点与来源包
├── graph/
│   ├── merged-nodes.csv       # 17 节点
│   └── merged-edges.csv       # 111 边（109 原边 + 2 跨包）
├── inventory/
│   ├── cross-package-dependencies.csv  # 2 条，全部 MERGED_RESOLVED
│   └── consolidated-gap-register.csv   # 34 项，按源包保留、未去重
├── quality/
│   ├── consolidation-validation.json   # 12/12
│   └── quality-report.md
├── BATCH-RECORD.json
├── manifest.json
└── SHA256SUMS.txt
```

## 4 关键口径

- 节点：17 个唯一；001–017 连续；版本仍为 `K-DS03-xxx@R1`。
- 边：109 条原包边 + 2 条跨包前置（006→007、012→013）；边 ID 加包命名空间避免重号。
- 缺口：12（W09a）+12（W09b）+10（W09c）=34；只汇总，不语义去重。
- 跨包依赖：2 条全部 `MERGED_RESOLVED`；不等于专家验收。
- 原包资产未复制；本包文件数 13（含 manifest/SHA/记录）。

## 5 不能声称

- 不能称“DS03 教材内容已完成/已验收”：全部仍是 `WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`。
- 不能称“媒体已渲染/实验已运行/视频已生成/题库已审核”。
- 不能把 `MERGED_RESOLVED` 当作学科确认。
