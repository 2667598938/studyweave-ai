# W01 · Work B · 408 操作系统 OS01 操作系统概述

离线知识正文生产包。**状态：DRAFT｜来源 PARTIAL｜未审核｜不可导入｜未发布｜未验收。**

本包只做一件事：把 03A 目录里 OS01 的 10 个候选知识点，写成可教学、可检索、可复核的原创正文，并配齐章节级辅助资产。它不生产正式题库，不制作动画与视频，不改任何工程规范。

## 一、范围

| 编号 | 知识点 | 正文文件 |
| --- | --- | --- |
| K-OS01-001 | 操作系统功能 | `lessons/K-OS01-001.md` |
| K-OS01-002 | 批处理、分时与实时 | `lessons/K-OS01-002.md` |
| K-OS01-003 | 用户态与内核态 | `lessons/K-OS01-003.md` |
| K-OS01-004 | 中断与异常 | `lessons/K-OS01-004.md` |
| K-OS01-005 | 系统调用 | `lessons/K-OS01-005.md` |
| K-OS01-006 | 内核结构 | `lessons/K-OS01-006.md` |
| K-OS01-007 | 系统引导 | `lessons/K-OS01-007.md` |
| K-OS01-008 | 虚拟机 | `lessons/K-OS01-008.md` |
| K-OS01-009 | 程序链接与装入 | `lessons/K-OS01-009.md` |
| K-OS01-010 | 进程内存映像 | `lessons/K-OS01-010.md` |

编号来自仓库既有 03A 目录，未重排、未替换、未新增正式编号。范围映射依据 2027 大纲转载件（`SRC-003`），官方原件未取得。

## 二、包里有什么

| 目录/文件 | 内容 | 数量 |
| --- | --- | --- |
| `knowledge/knowledge-points.csv` | 知识点主表（ID、顺序、目标、先修、状态、大纲映射） | 10 行 |
| `lessons/` | 完整正文，固定 B01–B21 结构 | 10 篇 |
| `knowledge/structured-blocks.jsonl` | 按 B 块切分的结构化块（候选字段） | 210 条 |
| `knowledge/retrieval-chunks.jsonl` | 检索分片（派生数据，非权威） | 303 条 |
| `formula/formulas.json` | 公式、变量、条件、校验状态；另含 1 条 NOT_APPLICABLE | 28 条 |
| `examples/examples.json` | 原创例题、答案、解题步骤 | 39 条 |
| `terminology/terms.csv` | 术语词典（中英、缩写、定义、辨析） | 122 条 |
| `comparison/concept-comparisons.md` | 重要概念对照表与辨析 | 1 份 |
| `review/misconceptions.csv` | 易错清单（错误表述、原因、正确表述、严重度） | 79 条 |
| `review/flashcards.jsonl` | 知识卡片与主动回忆问题 | 54 张 |
| `review/chapter-summary.md` | 章节复习提纲 | 1 份 |
| `review/study-route.md` | 分级学习路线（基础→进阶→应试→补弱） | 1 份 |
| `relations/prerequisites.csv` | 章内先修边（REQUIRED/RECOMMENDED） | 20 条 |
| `relations/cross-chapter-links.csv` | 跨 OS02–OS06 与组成原理的关联边 | 40 条 |
| `sources/source-references.csv` | 来源登记与权利状态 | 5 条 |
| `media/teaching-requirements.csv` | 动画/实验/视频/题库需求（交 Work C） | 40 条 |
| `quality/editorial-checklist.csv` | 逐知识点 × 10 维编辑检查 + 6 项包级检查 | 106 条 |
| `quality/format-validation.json` | 机器校验结果 | 1 份 |
| `quality/quality-report.md` | 质量报告（含未运行项） | 1 份 |
| `import/field-mapping.csv` | 候选字段映射（未批准） | 32 条 |
| `import/open-issues.md` | GAP 核查与 OS01 候选缺口 | 1 份 |
| `HANDOFF-TO-WORK-C.md` | 交 Work C 的题库与媒体生产说明 | 1 份 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希与状态 | 见文件 |

## 三、状态口径（必须逐字保留）

| 状态 | 结果 | 说明 |
| --- | --- | --- |
| 正文草稿 | 10/10 | B01–B21 齐全，未审 |
| 来源核验 | 0 完整 / 10 部分 | 书目、目录页、章节名已核；原件与授权未取得 |
| 内容审核 | 0 | 无独立学科审稿人；AI 自检不计审稿 |
| 真题 | 0 | 10 个槽位全部 `UNVERIFIED_PENDING`，无原卷不填 |
| 导入 | 0 | `blocks`/`scene` 无获批契约，无批量接口 |
| 验收 | 0 | 未走验收流程 |

## 四、怎么复核

```bash
python3 tools/build_blocks.py      # 由 lessons 重建块与分片（可复现）
python3 tools/build_manifest.py    # 重建 manifest.json 与 SHA256SUMS.txt
python3 tools/validate_pack.py     # 输出 quality/format-validation.json
```

`validate_pack.py` 只查机器可判定项：编码、JSON/CSV 可解析、B01–B21 完整、ID 引用闭合、TeX 花括号与变量/条件字段、哈希清单。**格式通过不等于内容正确**。

## 五、明确不成立的说法

1. 不能称“已审核”“已验收”“可导入”“已发布”。
2. 不能把本包例题称为历年真题；本包无一道真题。
3. 不能把 `structured-blocks.jsonl` 的字段当作已批准契约（GAP-01 未关闭）。
4. 不能把教材目录页当作教材正文证据；`SRC-001` 只核到书目与章节定位。
5. 不能把 Linux / x86 的实现描述成所有操作系统的通用规则；正文已逐处标注实现例证。

## 六、权利与用途

本包为 StudyWeave 项目内部生产草稿，不对外发布、不商业分发。`sources/source-references.csv` 逐条记录 `copy_status=NO_ORIGINAL_COPY` 与允许/禁止用途；第三方材料仅作定位核对，不随包再分发其正文。
