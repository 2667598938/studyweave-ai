# W09-A：CO02 数据的表示和运算资料研究与标准化

- 批次：W09
- 生产者：Doubao-Work-A
- 分支：`content/w09-a-co02-research`
- 基准提交：`b623439ead6f6ceb6b08917f8bb444ec8d9ef601`（W08-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

接续 W08，本批生产计算机组成原理 CO02：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| CO02 | 数据的表示和运算 | 21 | 9 |
| 合计 | — | **21** | **9** |

21 个候选中 18 个在 2027 范围内（16 EXACT + 2 PARTIAL），3 个 `OUT_OF_SCOPE`（大小端、边界对齐、字符编码）。2027 二（一）至二（四）共 9 个叶子条目，全部 `EXACT`。

## 交付物

- 来源与权利：`source-registry.csv`（19）、`rights-register.csv`（19）、`source-verification.jsonl`（19）
- 大纲与知识点：`syllabus-item-map.csv`（9）、`knowledge-catalog.csv`（21）
- 来源映射：`co02-source-map.csv`（38 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（6，全部 DIRECT）、`exam-coverage.csv`（21）
- 交叉与术语：`taxonomy-crosswalk.csv`（21）、`terminology.csv`（44）、`formula-source-clues.csv`（7）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-co02.md`、`co02-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（14）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w09.py`

## 关键统计

- 来源深度：PRIMARY 18、PARTIAL 0、TOC_ONLY 3、NONE 0。
- 来源映射：PRIMARY_TEXT 23、ADJACENT_TEXT 11、BIBLIO_TEXT 1、SYLLABUS_TEXT 3、TOC_ONLY 0。
- 2027 条目：EXACT 9、PARTIAL 0、NO_CANDIDATE 0。
- 候选→条目：EXACT 16、PARTIAL 2、OUT_OF_SCOPE 3。
- 真题：DIRECT 6、SUPPORTING 0、官方答案 0。
- taxonomy：ATOM_EXACT 16、ATOM_PARTIAL 3、ATOM_MISSING 2。
- 缺口：HIGH 3、MEDIUM 5、LOW 6。

## 不做什么

- 不写编码推导、补码运算步骤、加法器/乘法器/除法器电路、IEEE754 解码、例题、题库、动画/视频脚本。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”。
- 不把课程讲义当教材原文；不把 Tsinghua 出版社样本当可再分发正文。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。

## 已知最大风险

1. 2027 正式大纲原件未取得。
2. 唐朔飞第 6 章正文未取得。
3. 2027 删除 BCD/字符/校验码，03A 字符候选只能 `OUT_OF_SCOPE`。
4. 大小端/边界对齐属 2027 CO04，不在本章。
5. 移位、舍入 2027 未单列，只能 `PARTIAL`。
6. IEEE754 标准全文未取得。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
