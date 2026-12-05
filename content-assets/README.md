# 内容资产生产区

本目录存放 StudyWeave 七科知识资产的**离线生产批次**，与 `main` 上的产品研究/工程规范分离。内容分支上的资产默认状态为 `DRAFT`，不因进入仓库而升级为已审核或可导入。

## 目录约定

```text
content-assets/
  batch-01-408-os/
    BATCH-01-REPORT.md          # 批次交付报告：数量、质量、清单、下一批
    OS02/                       # 一个完整章节包
      README.md
      manifest.json             # 逐文件 SHA256 与状态
      SHA256SUMS.txt
      scope/ knowledge/ lessons/ formula/ graph/
      questions/ media/ experiments/ sources/ import/ quality/ tools/
```

批次号按 `B<两位序号>-<考试代码>-<内容域>`，章节包按 03A 的章节 ID（如 `OS02`、`DS01`）。新批次不覆盖旧批次；修订在同一包内提升 `revision`，并在 manifest 记录。

## 边界

- 不合入 `main`；合并需要 Owner 额外授权。
- 不存放教材原文、扫描页、付费题库导出或未授权第三方材料。
- 不存放用户数据、生产凭据或真实经营数据。
- 每个包必须能通过 `tools/validate_pack.py`，且质量报告如实记录 PASS/PARTIAL/FAIL，不得自行宣布验收通过。

## 当前批次

- `batch-01-408-os`：408 操作系统 `OS02 进程、线程与调度`，15 个知识点，试生产，`FORMAT_VALID`，未验收。
