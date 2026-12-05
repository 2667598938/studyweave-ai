# W13d · DS07 排序全章索引

**批次**：W13d；**范围**：K-DS07-001..017（012 OUT_OF_SCOPE）；**分支**：`content/w13d-c-ds07-chapter-index`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`MERGED_INDEX_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 三包

| 包 | 范围 | 知识点 | 文件 | manifest 字节 | 校验 | 提交 |
|---|---|---|---|---|---|---|
| W13a | 001–006 | 6 | 73 | 189,076 | 20/20 | `435d773` |
| W13b | 007–011 | 5 | 66 | 156,246 | 19/19 | `c589bbc` |
| W13c | 013–017 | 5 | 66 | 156,552 | 19/19 | `04b9317` |
| 合计 | 001–017（012 排除） | 16 | 205 | 501,874 | — | — |

## 索引

- `chapter-index.csv`：17 条目录登记，逐点定位到包/分支/提交；012 明确 `OUT_OF_SCOPE`。
- `inventory/chapter-coverage.csv`：16 个在生产知识点 × 资产类型覆盖。
- `pack-coverage.csv`：三包数量/字节/校验。
- `cross-pack-links.csv`：2 条包边界（006→007、011→013）。
- `graph/`：16 节点、15 条顺序先修边；012 不进入图谱。

## 边界

- 不复制任何 W13a/b/c 资产；只做章节级索引。
- 所有资产仍为 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。
- 012 计数排序扩展不计入完成数。
- W13a 的 6 个 GitHub 外部开源调研仅作交互/结构参考，代码不复制，MIT/ISC 复用需保留版权。
- 不修改 main；不覆盖其他 Work。
