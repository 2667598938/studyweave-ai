# W08a Work-B：408 数据结构 DS02 线性表（K-DS02-001…004）

**批次**：W08a｜**章组**：DS02 线性表｜**知识点**：线性表定义、顺序表插入、顺序表删除、顺序表查找
**日期**：2026-12-06｜**状态**：DRAFT / PARTIAL / NOT_REVIEWED / NOT_IMPORTABLE
**来源口径**：ODS Ch.1 §1.1.2 p.2、Ch.2 §2.1 p.16 为 PRIMARY_TEXT；严蔚敏 §2.1 p.22、§2.2 p.25 仅目录级；教材正文未复制；Work C 资产 DESIGN_ONLY；已核真题 0 条。

## 本包内容

- 4 篇正文：`lessons/K-DS02-001.md`…`004.md`，每篇 B01–B21 共 21 块，8,043–8,371 字符。
- 结构：84 个结构化块、99 个检索分片（token 96–304）。
- 资产：15 公式、20 原创例题、40 术语、35 易错、30 卡片、15 先修边、16 跨章链接、8 来源、20 媒体需求、26 字段映射、108 编辑检查。
- 文档：README、BATCH-RECORD、HANDOFF-TO-WORK-C、概念对比、质量报告、章节总结、学习路线、待决问题、来源对照。

## 状态与限制

- 全部内容 DRAFT；来源 PARTIAL；审稿 NOT_REVIEWED；导入 NOT_IMPORTABLE。
- 独立学科审稿 0；已核真题 0；教材正文未取得；Work C 媒体未渲染/未实现/未验收；字段映射全部 CANDIDATE。
- 机器校验 288/288 通过，仅代表格式/编号/外键/计数/哈希，不代表教学正确性。
- 允许：内部草稿、结构校验、Work C 分镜参考；不允许：正式教材、真题解析、直接导入、对外宣称已审稿。

## 复现

```
python3 tools/build_assets_w08a.py
python3 tools/build_meta_w08a.py
python3 tools/build_blocks.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```

`build_manifest.py` 排除 `manifest.json`、`SHA256SUMS.txt`、`quality/format-validation.json` 自引用；校验器只做机器可判定项。

## 批次链

W07b（DS01 005–007，提交 `440df85`）→ W08a（本包，DS02 001–004）。DS02 剩余 005–012 由 W08b（005–008）、W08c（009–012）续推，均未开工。
