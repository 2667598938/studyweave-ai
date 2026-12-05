# W01-A 质量报告

**校验时间**：2026-12-05
**校验对象**：`content-assets/w01/work-a/` 全部 24 个文件
**校验方式**：脚本全量校验 + 8 点人工抽样 + Git 范围复核
**结论**：候选级通过（`CANDIDATE_OFFLINE_ASSET`）；**不是**正式考纲/教材/真题级验收。

## 一、全量校验结果

| 检查项 | 结果 | 说明 |
|---|---|---|
| 文件齐全 | 通过 | 23 项指定 + `os02-source-diff-report.md`，共 24 个（含本报告与校验文件） |
| CSV 列数一致 | 通过 | 12 张 CSV 表头与数据行字段数一致，无错列 |
| JSON/JSONL 可解析 | 通过 | `coverage-report.json`、`manifest.json`、18 行 `source-verification.jsonl` 全部可解析 |
| ID 唯一 | 通过 | `source_id` 18、`map_id` 46、`audit_id` 39、`row_id` 469、`term_id` 62、`gap_id` 26、`exam_source_id` 34，均无重复 |
| 引用闭合 | 通过 | 三张 map 的 `knowledge_id` 全部在 03A；`source_id` 全部在 registry；`exam_source_id` 全部在 exam register；`gap_id` 全部在 missing-evidence |
| taxonomy 节点闭合 | 通过 | 420 个 NODE 行的 `taxonomy_node_id` 全部能在 `taxonomy.json` 找到 |
| 行数符合设计 | 通过 | 18/18/4/46/33/39/45/34/39/469/62/26，与 README 声明一致 |
| 章节覆盖 | 通过 | NODE 行覆盖 67 个 03A 章节；MA2 粗层不冒充章节 |
| 日期格式 | 通过 | 允许 `YYYY-MM-DD`、`YYYY-MM`，未知用 `n.d.`；已修正版本表的“2026”“2021-08（版权页）”等非 ISO 写法 |
| 权利红线 | 通过 | 18 条权利记录中 `ai_training=NO` 18/18、`redistribution=NO` 18/18 |
| Git 范围 | 通过 | `git status` 仅新增 `content-assets/w01/`，未修改 OS02、specs、业务代码 |

校验脚本输出：`ISSUES 0`。复跑命令见 `HANDOFF-TO-WORK-C.md` 第一节。

## 二、8 点抽样复核

| 抽样点 | 结果 | 证据 |
|---|---|---|
| 1. DS01 勘误 | 通过 | `BATCH-01-REPORT.md:56`、`OS02/quality/quality-report.md:100` 确实把 DS01 写成线性表；本批只在 `catalog-issues.md` 登记，未改原文件 |
| 2. OSTEP 章节号 | 通过 | `K-OS02-005.md:113` 写 Ch36/37；`os02-source-diff-report.md` 以 Ch26/27 纠正，并说明 Ch36/37 实为 I/O 与外存 |
| 3. sources.csv 错位 | 通过 | SRC-003/004/006 实际 16 列；差异报告逐字段还原了左移后的错误解读 |
| 4. 公式来源 | 通过 | 18 个公式对象均只有 8 字段，无 `source_refs`；覆盖率报告 `formulas_with_source_field=0` 一致 |
| 5. 2027 权威性 | 通过 | `syllabus-item-map.csv` 46 行全部 `W01A-SYL-001`；无一行把转载件写成官方原件 |
| 6. 真题标签 | 通过 | 39 行全部 `VISUAL_INSPECTED` + `NOT_OFFICIAL_VERIFIED`；无“官方答案”表述 |
| 7. 权利 | 通过 | 18/18 禁止 AI 训练与再分发；商业教材仅书目/目录层 |
| 8. 统计口径 | 通过 | 同时保留 921/925/1146、420/1485/347/1254，未用单一“总数”替代分层统计 |

## 三、统计台账（登记 ≠ 核验）

| 指标 | 登记 | 已查 | 取得证据 | 正式来源核验 |
|---|---|---|---|---|
| 来源条目 | 18 | 18 | 18（可访问+哈希） | 9（含书目/目录层） |
| OS01 知识点 | 10 | 10 | 8（正文级） | 0（对 2027 正式原件） |
| OS02 知识点 | 15 | 15 | 15（范围/书目） | 0 |
| OS02 公式 | 18 | 18 | 0（无 source_refs） | 0 |
| OS03 知识点 | 17 | 17 | 12（正文级） | 0 |
| 真题试卷 | 17 | 3（目检） | 3 | 0（官方原卷） |
| 真题题目 | 39 | 39 | 39（题面） | 0（官方答案） |

## 四、仍然存在的质量限制

1. **2027 正式原件未取得**：所有范围结论只对转载件成立；`CONFIRMED_AGAINST_REPRODUCTION` 不能简写为 `CONFIRMED`。
2. **汤小丹正文未取得**：教材侧最高只到“节 + 起始页”，不能引用正文原句或小节名。
3. **OS02 公式 0/18 可追溯**：`formulas.json` 仍是研究稿，不能进教学内容。
4. **真题非官方**：2025 卷有“小红书”水印；三份卷均为 Quark 扫描件；无官方答案。
5. **OCR 噪声**：2027 转载件“方法和院里”“工内存映射文件”等疑为识别错误，已在 `syllabus-diff.md` 标注，未当作正式措辞。
6. **taxonomy 缺 9 类节点**：只提议 `PROPOSED-OS-N01..N09`，未创建正式 ID。
7. **其他学科只有章节级映射**：DS/CO/NET/MA/EN/CT/PO 的 topic 级映射待后续批次。

## 五、可放行与不可放行

**可放行**
- 作为 W02 的输入底图、来源索引、目录核对依据。
- 作为 Work C 的审计对象与格式基线。
- 作为“候选资产”对外说明研究进展。

**不可放行**
- 作为正式考纲解读、教材正文、题库或可分发教学内容。
- 作为 OS02 原包的“已验收”结论。
- 作为 2027 真题官方答案或命题趋势结论。

## 六、复核签名

- 生产者：Content-Producer: Doubao-Work-A
- 批次：W01
- 校验脚本：本机 `w01-build/validate.py`，输出 `ISSUES 0`
- 建议下一环节：Work C 按 `HANDOFF-TO-WORK-C.md` 复跑并抽样；Work B 按 `HANDOFF-TO-WORK-B.md` 进入 W02。
