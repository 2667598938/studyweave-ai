# W29 · OS02 006–007 媒体试点

**批次**：W29；**范围**：K-OS02-006/007；**分支**：`content/w29-c-os02-context-media`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`MEDIA_PILOT_IMPLEMENTED / STATIC_VALIDATED / NOT_REVIEWED / NOT_IMPORTABLE`

## 页面

| 知识点 | 动画 | 实验 |
|---|---|---|
| 006 上下文切换 | `media/AN-OS02-006.html` | `media/EX-OS02-006.html` |
| 007 调度指标 | `media/AN-OS02-007.html` | `media/EX-OS02-007.html` |

`media/index.html` 为入口。

## QA

- Chromium 1440×1000 截图 4 张，位于 `quality/screenshots/`。
- `node --check` 全部通过；无外部字体/脚本/图片依赖。
- 只验证静态首屏，未验证完整点击路径。

## 边界

未评审、未试测、未导出视频，不能导入。
