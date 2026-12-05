# B01 / 408 操作系统 / OS02 进程、线程与调度

离线知识资产试生产包。**状态：DRAFT｜不可导入｜不可发布｜未验收。**

## 这是什么

按 `reviews/KNOWLEDGE-ASSET-OFFLINE-R1.md` 的离线资产规范，对 03A 中 `OS02` 全章 15 个候选知识点做一次完整试生产，用来验证"一个章节能否被稳定地生产、校验、映射、复核"，而不是证明"内容已经正确"。

基线：`2667598938/studyweave-ai` @ `main` / `08449e5`（2026-12-02）。`main` 未被修改。

## 包里有什么

| 目录 | 内容 | 数量 |
| --- | --- | --- |
| `scope/` | 考纲条目映射 | 15 行 |
| `knowledge/` | 知识点主表（ID、章节、粒度、先修、状态） | 15 行 |
| `lessons/` | 完整教学正文，B01–B11 块 | 15 篇 / 53,884 字符 |
| `formula/` | 公式、适用条件、单位、校验状态 | 18 条 |
| `graph/` | 节点、边、DOT | 17 节点 / 25 边 |
| `questions/` | 原创练习与答案、评分点 | 60 题 / 60 答 |
| `media/` | 动画、实验、视频设计卡与分镜 | 15 套 / 45 行时间码 |
| `experiments/` | 调度模拟器、量化模型、参考运行、自检 | 97 段轨迹 / 30 断言 |
| `sources/` | 来源登记、真题映射槽位 | 6 条 / 15 槽（已核 0） |
| `import/` | 字段映射、差异与阻塞清单 | 25 行 / GAP-01…13 |
| `quality/` | 格式校验、门禁表、质量报告 | 3 份 |
| `manifest.json` / `SHA256SUMS.txt` | 逐文件哈希与状态 | 45 个受检文件 |

## 状态口径（必须逐字保留）

| 状态 | 数量 | 说明 |
| --- | --- | --- |
| 草稿 | 15/15 | 正文已成形，未审 |
| 来源已核验 | 0 完整 / 15 部分 | 书目、章节、页码已核；原件与授权未取得 |
| 内容已审核 | 0 | 无独立学科审稿人；AI 自审不计 |
| 待导入 | 0 | `blocks`/`scene` 无契约，无批量导入接口 |
| 验收通过 | 0 | 未走验收流程 |

## 关键限制

1. **真题 0 条**。`sources/exam-map.csv` 的年份、卷别、题号、题面哈希全部为空，状态 `UNVERIFIED_PENDING`。没有原卷就不填，这是刻意留白，不是遗漏。
2. **2027 大纲只有转载件**。官方出版物原件未取得；算法名与指标名属教学推定，映射状态已区分 `CONFIRMED_AGAINST_REPRODUCTION` 与 `INFERRED_*`。
3. **教材原文未复制**。仅用出版社目录页核对书目与页码；正文为原创表述，未复制段落、插图或扫描页。
4. **动画与视频未制作**。只有设计卡；`media/timecodes.csv` 的时间码是设计值，不是实测。
5. **实验不连接真实内核**。`scheduler_sim.py` 是单 CPU、整数时间片、无 I/O 的确定性模型，用于复算与反例，不用于声称内核行为。

## 怎么复核

```powershell
python tools/validate_pack.py      # 输出 quality/format-validation.json
python experiments/selftest.py     # 30 项断言 + 5 个负例
python tools/build_manifest.py     # 重建 manifest.json 与 SHA256SUMS.txt
```

`validate_pack.py` 当前结果：**FORMAT_VALID，0 错误，0 警告，45 个受检文件**（含 manifest 共 47 个文件）。格式通过不等于内容正确；门禁结论见 `quality/quality-report.md`。

## 导入前置

`import/open-issues.md` 记录了 13 项差异，其中 4 项是硬阻塞：`blocks` 无结构契约（GAP-01）、`scene`/媒体无 schema（GAP-03）、跨章前置外键（GAP-07）、无批量导入 API（GAP-09）。在这些缺口关闭前，本包**只能作为离线资产存在**。

## 权利与用途

本包为 StudyWeave 项目内部生产草稿，不对外发布、不用于商业分发。引用来源的权利状态逐条记录在 `sources/sources.csv`；`rights.bulk_copy` 一律为 `false`。第三方材料（大纲转载件、出版社目录页、OSTEP 站点）仅作定位与核对，不随包再分发其正文。
