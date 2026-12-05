# W02-A 范围确定与可替换性说明

> 为什么本批做 OS04–OS06；上游路线表出现时如何替换
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、已知事实

1. W01-A 已交付 OS01–OS03 的来源、考纲、真题与目录研究，远端 HEAD `607414e`。
2. 03A 章节顺序为 OS01→OS06，OS04 内存管理 23 点、OS05 文件系统 16 点、OS06 I/O管理 8 点。
3. Work B W01 产出 `content-assets/w01/work-b/OS01`（OS01 正文 10 点）；Work C W01 产出 `content-assets/w01/work-c/OS02`（OS02 教学资产 15 点）。
4. 仓库内 `docs/ROADMAP.md`、`docs/batch-metrics.csv`、`specs/03A`、`handoff/` 均未提供 W01–W55 的逐批映射表。
5. 兄弟 Work 的 W02 最新提交（2026-12-05 fetch）：Work B `content/w02-b-os02-editorial` HEAD `785fef2`，W02a 只做 OS02 K-001..005；Work C `content/w02-c-os03-teaching-assets` HEAD `7da4174`，W02a 只做 OS03 K-001..006。两条分支都把 W02 解释为各自下一章，W02b/c 尚未生产。

## 二、本批边界

W02-A = OS04–OS06 连续段，理由：
- W01-A 已覆盖 OS01–OS03；继续 03A 顺序，下一段就是 OS04–OS06。
- 三章合计 47 点，与 W01-A 39 个审计对象/33 个来源行的批量规模可比，适合一个批次。
- Work B/C 的 W02 范围已由各自分支确认：B=OS02、C=OS03；Work A 的 W02 是研究批次，不与 B/C 同章。
- 本批不把 B/C 的 W02 进度作为依赖；只把 W01 产出位置作为相邻批次参照。

## 三、可替换性

- 若上游给出 W02 的其他定义（例如只做 OS04），本目录可按章拆分：`os04-source-map.csv`、`os05-source-map.csv`、`os06-source-map.csv` 独立存在，不依赖批次编号。
- `knowledge-catalog.csv` 以 `K-OSxx-yyy` 为主键，不绑定 W02；换批只需改目录与 manifest。
- `syllabus-item-map.csv` 以 `OSxx-*` 条目为主键，可被任意批次复用。

## 四、需要上游确认

- W01–W55 是否存在正式映射表；若有，请给出文件路径或链接，本批可在 W03 前对齐。
- OS04–OS06 是否就是 W02 的 Work A 范围；若只做 OS04，W03 再补 OS05–OS06。

## 五、不做的推测

- 不推测 W03–W55 的具体章节；`BATCH-RECORD.md` 的“下一批”只写“待路线确认；若沿用连续块，候选为 DS01–DS03”。
