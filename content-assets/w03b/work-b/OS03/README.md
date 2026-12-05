# W03b Work-B：408 操作系统 OS03 同步、互斥与死锁（K-OS03-006…010）

**状态**：`DRAFT` / `PARTIAL` / `NOT_REVIEWED` / `NOT_IMPORTABLE`
**批次**：W03b｜**章组**：OS03｜**知识点**：信号量与 PV、生产者—消费者、读者—写者、哲学家进餐、管程（历史范围）
**日期**：2026-12-06

## 这是什么

这是 StudyWeave 408 操作系统知识资产 W03b 批的 Work B 交付包：5 篇 B01–B21 正文，以及公式、例题、术语、易错、卡片、关系、来源、媒体需求、字段映射、检查表、manifest 与哈希。

## 边界

- 管程 K-OS03-010 为 `HISTORICAL_SCOPE`：2013 大纲存档列“管程”，**2027 转载件未列**；不得写成 2027 必考。
- 来源只到章节级/目录级；教材原文未取得，不复制原文。
- 已核真题 0 条；真题槽位为空，第三方解析件只作目检线索。
- 全部资产为 DRAFT；0 独立学科审稿；0 Work C 媒体验收；字段映射未批准。

## 目录

- `lessons/` 5 篇正文
- `knowledge/` 知识点表、结构化块、检索分片
- `formula/` 15 条公式
- `examples/` 20 道原创例题
- `terminology/` 40 条术语
- `review/` 35 条易错、30 张卡片、章节总结、学习路线
- `comparison/` 概念对照
- `relations/` 15 条先修边、16 条跨章边
- `sources/` 8 条来源、编号对照
- `media/` 20 条媒体需求
- `import/` 26 条字段映射、未决问题
- `quality/` 108 项检查、格式校验、质量报告
- `tools/` 生成与校验脚本
- `manifest.json`、`SHA256SUMS.txt`

## 复现

```bash
python3 tools/build_assets.py
python3 tools/build_blocks.py
python3 tools/build_meta.py
python3 tools/build_manifest.py
python3 tools/validate_pack.py
```
