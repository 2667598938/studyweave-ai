# W08c Work-B：408 数据结构 DS02 线性表应用（K-DS02-009…012）

**批次**：W08c｜**章组**：DS02 线性表｜**知识点**：静态链表、有序表合并、链表逆置、快慢指针
**日期**：2026-12-06｜**状态**：DRAFT / PARTIAL / NOT_REVIEWED / NOT_IMPORTABLE
**来源口径**：ODS Ch.3 §3.4 p.62 仅讨论/练习，无快慢指针节；严蔚敏 §2.3.4 p.42 节名待核、§2.4 p.43 仅邻接、§2.3 p.34 仅邻接；教材正文未复制；Work C 资产 DESIGN_ONLY；已核真题 0 条。

## 本包内容

- 4 篇正文：`lessons/K-DS02-009.md`…`012.md`，每篇 B01–B21 共 21 块，8,394–8,890 字符。
- 结构：84 个结构化块、98 个检索分片（token 76–336）。
- 资产：15 公式、20 原创例题、40 术语、35 易错、30 卡片、15 先修边、16 跨章链接、8 来源、20 媒体需求、26 字段映射、108 编辑检查。
- 文档：README、BATCH-RECORD、HANDOFF-TO-WORK-C、概念对比、质量报告、章节总结、学习路线、待决问题、来源对照。

## 状态与限制

- 全部内容 DRAFT；来源 PARTIAL/SOURCE_GAP；审稿 NOT_REVIEWED；导入 NOT_IMPORTABLE。
- 独立学科审稿 0；已核真题 0；教材正文未取得；Work C 媒体未渲染/未实现/未验收；字段映射全部 CANDIDATE。
- 机器校验 288/288 通过，仅代表格式/编号/外键/计数/哈希，不代表教学正确性。
- 允许：内部教学草稿、结构校验、Work C 分镜参考；不允许：正式教材、真题解析、直接导入、对外宣称已审稿。

## 复现

```
python3 tools/build_assets_w08c.py
python3 tools/build_meta_w08c.py
python3 tools/build_blocks.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```

`build_manifest.py` 排除 `manifest.json`、`SHA256SUMS.txt`、`quality/format-validation.json` 自引用；校验器只做机器可判定项。

## 批次链

W08b（DS02 005–008，提交 `af65075`）→ W08c（本包，DS02 009–012）。DS02 至此 12/12 知识点均有正文草稿；下一章 DS03 栈/队列未开工。
