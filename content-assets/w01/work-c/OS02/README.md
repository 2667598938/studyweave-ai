# StudyWeave W01 · Work C · OS02 教学资源深化包

**状态：`FORMAT_OK / CONTENT_INTERNAL_REVIEW / NOT_SUBJECT_ACCEPTED / NOT_IMPORTABLE`**

本目录是 OS02《进程与 CPU 调度》已有教学资产的**深化设计包**，不是从零重产的新课程，也不是已上线成品。
动画是分镜、实验是指导书、视频是脚本、题目是内部修订稿；没有渲染、没有运行、没有专家签字。

## 1 范围

- 只做 W01 指定范围：OS02。
- 不做 OS01 正文（Work B）、不做来源补全（Work A）、不做其他学科。
- 不修改 `main`，不覆盖 `content-assets/batch-01-408-os/OS02/`，不改其他 Work 目录。
- 原 47 个文件只读；修订在 `-R2` / 新 ID 中表达。

## 2 目录地图

| 目录/文件 | 内容 | 状态 |
|---|---|---|
| `inventory/` | 150 行资源台账、50 项缺口、47 文件版本差异 | 清点完成 |
| `animations/` | 15 份详细分镜 + 15 份时间轴 | 设计稿，未渲染 |
| `experiments/` | 15 份指导书 + 62 参考用例 + 73 验证要求 | 参考模型内部复算，未独立验收 |
| `videos/` | 15 份脚本 + 15 SRT + 15 VTT | 脚本/设计时间，未生成 |
| `questions/` | 60 题复核、修订、答案、rubric、提示、映射 | 内部修订，未专家审核 |
| `assessment/` | 前测/练习/独立/迁移/延迟复测关系 | 设计关系，未试测 |
| `graph/` | 17 节点、109 边、10 条待解析关系 | 结构完成，跨章未解析 |
| `ai-teaching/` | 15 组三级提示 + 30 条错因诊断 | 教学设计，未课堂验证 |
| `import/` | 25 条字段映射 + 4 类阻断 | 不可导入 |
| `quality/` | 质量报告、122 项格式校验、18 项技术待办 | 格式通过，学科未验收 |
| `HANDOFF-TO-CODEX.md` | 实现顺序、组件不变量、验收标准 | 交接文档 |

## 3 数量总览

| 资源 | 数量 |
|---|---|
| 原 OS02 文件读取 | 47 |
| 知识点 | 15（`K-OS02-001..015`） |
| 公式 | 18（`F-OS02-001..015b`，均 `RESEARCH_ONLY`） |
| 题库 | 60 题（44 保留、15 修订、1 重写） |
| 动画 | 15 分镜 + 15 时间轴 |
| 实验 | 15 指导书 + 62 参考用例 + 73 验证要求 |
| 视频 | 15 脚本 + 30 字幕 |
| 图谱 | 17 节点 + 109 边 + 10 待解析 |
| AI 教学 | 15 组提示 + 30 条错因 |
| 导入映射 | 25 条 |

## 4 怎么读

- **学科编辑**：先读 `quality/quality-report.md` 第 3 节旧资产缺陷、`questions/question-review.csv`、`inventory/asset-gap-register.csv`。
- **Codex/开发**：先读 `HANDOFF-TO-CODEX.md`，再看 `animations/storyboards/` 与 `experiments/guides/`。
- **课程架构**：看 `graph/` 与 `graph/pending-relations.csv`。
- **平台/导入**：看 `import/` 与 `quality/technical-verification-backlog.csv` 的 TV-11/TV-12。
- **教研**：看 `assessment/blueprint.csv` 与 `videos/scripts/`。

## 5 状态图例

| 标记 | 含义 |
|---|---|
| `DESIGN_ONLY` / `NOT_RENDERED` | 有分镜与时间轴，无组件 |
| `SCRIPT_ONLY` / `DESIGN_TIMING` | 有脚本与设计字幕，无视频 |
| `REFERENCE_IMPL_UNVERIFIED` | 有参考模型/内部复算，未独立验收 |
| `GUIDE_ONLY_NOT_IMPLEMENTED` | 只有指导书，无运行时 |
| `DRAFT_INTERNAL` / `NOT_REVIEWED` | 内容已生成，未学科审核 |
| `RESEARCH_ONLY` | 公式仅供研究/推导 |
| `NOT_IMPORTABLE` | 缺契约/外键/API |

## 6 与旧 OS02 资产的关系

- 旧资产根：`content-assets/batch-01-408-os/OS02/`，保持原样。
- 本包复用旧 15 篇正文、18 公式、60 题、17 节点/25 边、15 套设计卡与参考模型，不重新生产。
- 旧 ID（A-/E-/V-）只作 `legacy_id`；新 ID 为 AN-/EX-/VD-。
- 题目保留原 ID，修订用 `-R2`；不覆盖原题。
- 旧质量报告“42 文件”口径与磁盘 47 不一致，详见 `inventory/version-diff-summary.csv`。

## 7 已做与未做

**已做：**

- 逐文件清点与版本差异、50 项缺口登记。
- 15 份动画分镜、15 份实验指导书、15 份视频脚本、30 份字幕。
- 60 题逐题十项检查、16 题实质修订、10 分制 rubric、提示与测评关系。
- 17 节点/109 边/10 条待解析、15 组三级提示、30 条错因。
- 122 项结构校验、质量报告、技术待办、Codex 交接。

**未做（不得声称已完成）：**

- 学科专家审核、题库效度/信度/区分度。
- 动画渲染、实验运行、视频合成、字幕实测。
- 公式从 `RESEARCH_ONLY` 升级。
- 跨章关系解析、正式导入。
- 课堂试教。

## 8 复现与校验

```bash
cd content-assets/w01/work-c/OS02
python3 - <<'PY'
import json
v = json.load(open('quality/format-validation-w01.json'))
print(v['total'], v['pass'], v['fail'], v['status'])
PY
sha256sum -c SHA256SUMS.txt
```

`manifest.json` 列本目录全部交付文件（不含 `manifest.json` 自身与 `SHA256SUMS.txt`）；`SHA256SUMS.txt` 覆盖除自身外的所有文件。

## 9 交付边界

本包可以作为：

- 学科审核的输入；
- Codex 实现的设计依据；
- 教研试教的脚本与题组；
- 平台导入的字段映射参考。

本包不能作为：

- 已验收课程；
- 已渲染动画/已运行实验/已生成视频；
- 已通过专家审核的题库；
- 可直接导入的生产资产。
