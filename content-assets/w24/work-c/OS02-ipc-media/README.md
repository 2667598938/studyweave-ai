# W24 · OS02 有界缓冲媒体试点

**批次**：W24；**范围**：AN-OS02-004、EX-OS02-004；**分支**：`content/w24-c-os02-ipc-media`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`MEDIA_PILOT_IMPLEMENTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 交付

| 文件 | 内容 |
|---|---|
| `media/AN-OS02-004.html` | 3 槽动画：8 步、阻塞、腾位补入、播放/单步/改速 |
| `media/EX-OS02-004.html` | 容量 1–6 实验：发送/接收/题中序列/步骤记录 |
| `quality/media-validation.json` | 10 项校验 |
| `quality/screenshots/` | Chromium 1440×1000 截图 |

## 题中序列

`S,S,S,S,R,R,S,S`、k=3 → 最终 3 条、首次阻塞第 4 次、阻塞发送 2 次。

## 边界

自包含、无外部依赖、无网络请求；未评审、未试测、未导出视频。
