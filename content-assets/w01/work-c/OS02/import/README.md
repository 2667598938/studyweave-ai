# 导入差异与阻断

## 结论

本包 **NOT_IMPORTABLE**：没有可用的批量导入契约、场景/媒体 schema 冻结版和跨章外键解析服务。
本目录只提供“设计字段 → 未来运行字段”的映射，供 Codex 在契约冻结后实现。

## 阻断项

1. GAP-01：无 `blocks` 批量导入契约；不能把 47 个文件一次性注册为课程块。
2. GAP-03：scene/媒体没有冻结 schema；`props` 容器存在，但 layers/state/interaction 子结构未冻结。
3. GAP-07：跨章前置引用（K-OS01-010、K-OS01-003 等）无法解析为正式节点。
4. GAP-09：无批量导入 API；只能离线归档。

## 映射口径

- 旧 `media/design.md` 的 A-/E-/V- 编号只作 legacy_id，运行时用 AN-/EX-/VD-。
- 时间码一律 `DESIGN_TIMING`，不得写成实测。
- 公式仅引用 ID，不把 `RESEARCH_ONLY` 文本复制进运行时。
- 题目保留原 ID，修订用 `-R2`；不得覆盖原题。
