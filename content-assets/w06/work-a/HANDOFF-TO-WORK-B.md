# HANDOFF-TO-WORK-B · W06 / DS06

**From**：Doubao-Work-A
**To**：Work B
**Branch**：`content/w06-a-ds06-research`
**状态**：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 可用资产

- `knowledge-catalog.csv`：21 个 K-DS06 点。
- `ds06-source-map.csv`：29 行定位。
- `exam-question-mapping.csv`：9 题，全部 DIRECT。
- `formula-source-clues.csv`：4 条。
- `terminology.csv`：30 条。

## Work B 必须补

| 点 | 缺口 | 建议 |
|---|---|---|
| K-DS06-004 | 分块查找索引表/ASL | 补索引顺序表、块间/块内顺序查找公式 |
| K-DS06-008/009 | AVL平衡因子/LL-RR-LR-RL | 补中文平衡因子定义、四类旋转图示 |
| K-DS06-010/011 | 红黑树性质/插入调整 | 补红黑性质、黑高、变色/旋转；不要用 OpenDSA §199 标题当正文 |
| K-DS06-013 | B树阶/关键字数 | 补 m 阶与关键字数上限、插入删除分裂合并 |
| K-DS06-021 | KMP next/nextval | 补中文 next 与 nextval 定义；2024 Q6 用修正后 next |
| 2025 Q8 | 4阶B树计数 | 补计数推导，勿只给结论 |

## 不要做

- 不把 OpenDSA 节号当页码；不把英文定义直接当严蔚敏原文。
- 不把 2013 树应用的 BST/AVL 重新写回 DS04。
- 不把红黑树写成“AVL 的别名”；性质不同。
