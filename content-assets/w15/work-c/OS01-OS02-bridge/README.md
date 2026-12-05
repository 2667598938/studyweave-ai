# W15 · OS01→OS02 跨章衔接索引

**批次**：W15；**范围**：OS01 10 点 + OS02 15 点；**分支**：`content/w15-c-os01-os02-bridge`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`INDEX_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 两章

| 章 | 来源包 | 知识点 | 文件 | manifest 字节 | 状态 |
|---|---|---|---|---|---|
| OS01 | W14c（`4fafa69`） | 10 | 15 | 14,195 | `MERGED_INDEX_ONLY / NOT_REVIEWED` |
| OS02 | W01c（`31af845`） | 15 | 124 | 906,069 | `CONTENT_INTERNAL_REVIEW / NOT_SUBJECT_ACCEPTED` |

## 索引

- `chapter-index.csv`：25 点逐点定位。
- `cross-chapter-links.csv`：17 条 OS01→OS02 跨章边。
- `graph/`：25 节点、17 边。
- `pack-coverage.csv`：两包数量/提交/状态。

## 边界

- 不复制任何 OS01/OS02 资产；只做跨章索引。
- OS02 仍是既有 legacy 包，不是本批新产，不能标成已验收。
- 不修改 main；不覆盖其他 Work。
