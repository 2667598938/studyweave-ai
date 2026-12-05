# W02-A 批次记录

> 连续批量模式 · Work A · OS04–OS06
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、批次元数据

| 项 | 值 |
| --- | --- |
| 批次编号 | W02 |
| Work | A（资料研究、权威来源、考纲、真题、知识目录与标准化） |
| 生产者 | Doubao-Work-A |
| 分支 | `content/w02-a-os04-06-research` |
| 基准提交 | `607414ec4f7b90748fac10b6479162062aa9559c`（W01-A HEAD） |
| 产出目录 | `content-assets/w02/work-a/` |
| 批次状态 | DRAFT / NOT_REVIEWED / NOT_IMPORTABLE |
| 内容提交 SHA | `18da085acab5a10f6139de94e448dda392951ff4` |
| 记录提交 SHA | `5207df6c39d61b7315a54021dea17227e5ce64e6` |

## 二、交付文件与实际数量

| 交付 | 数量 |
| --- | --- |
| README / SCOPE-DECISION / BATCH-RECORD | 3 |
| source-registry / rights-register | 30 / 30 |
| source-verification.jsonl | 52 |
| syllabus-item-map | 32 |
| knowledge-catalog | 47 |
| os04/os05/os06-source-map | 54 / 41 / 17 = 112 |
| exam-source-register / exam-question-mapping / exam-coverage | 3 / 25 / 47 |
| taxonomy-crosswalk | 47 |
| terminology | 67 |
| formula-source-clues | 18 |
| syllabus-diff / research-outline / catalog-issues | 3 |
| missing-evidence | 26 |
| HANDOFF-TO-WORK-B / HANDOFF-TO-WORK-C | 2 |
| QUALITY-REPORT / coverage-report.json | 2 |
| manifest / SHA256SUMS | 2 |
| tools/validate_w02.py | 1 |
| **合计** | **28** |

## 三、已完成任务

- 读取 Work B W01 `0863f0b` 的 OS01 正文包与 `import/open-issues.md`，确认其来源五态建议。
- 读取 Work C W01 `31af845` 的 OS02 教学资产包与质量报告，确认其无新增 Work A 来源请求。
- 读取 Work B W02 `785fef2`（OS02 W02a 5/15 点）与 Work C W02 `7da4174`（OS03 W02a 6/17 点）的最新提交、批次记录与交接；二者 W02b/c 尚未生产，未对本批 OS04–OS06 提出新依赖。
- 读取 2027 转载件 OS04–OS06 全文、2013 存档对应段落、汤小丹出版社完整目录。
- 建立 30 条来源登记、52 条 URL 核验、30 条权利登记。
- 完成 32 条 2027 条目 → 47 候选的双向映射；识别 4 个 NO_CANDIDATE。
- 完成 47 点来源映射 112 行；PRIMARY 29、PARTIAL 12、TOC_ONLY 6。
- 完成 25 道真题映射；DIRECT 19、SUPPORTING 6、LEGACY 3。
- 完成 47 点 taxonomy 原子映射；11 个原子缺口。
- 完成 67 条术语、18 条公式线索、26 条缺口台账、14 条目录问题。
- 已完成格式自检、SHA256 清单与远端回读准备。

## 四、未完成任务

- Work B 正文/公式/例题：0/47（本批不做）。
- Work C 动画/实验/视频/题库：0/47（本批不做）。
- 6 个 TOC_ONLY 点的教材正文核实：0/6。
- 10 个 PARTIAL 点的完整正文核实：0/10。
- 3 个 LEGACY 点的 2027 范围裁决：0/3。
- 4 个 NO_CANDIDATE 2027 条目的正式候选/ID：0/4。
- 11 个 taxonomy 原子缺口的正式批准：0/11。

## 五、待审核事项

- 全部 47 点内容：NOT_REVIEWED。
- 2027 范围结论：CONFIRMED_AGAINST_REPRODUCTION，非官方。
- 25 道真题：VISUAL_INSPECTED，NOT_OFFICIAL_VERIFIED。
- 11 个 `PROPOSED-*`：未批准。
- 26 条缺口：OPEN。

## 六、依赖缺口

| 缺口 | 影响 | 责任 |
| --- | --- | --- |
| 2027 正式大纲原件 | 所有 2027 范围结论不能升级为官方确认 | 资料采购/Work A |
| 汤小丹正文 | 6 点 TOC_ONLY、10 点 PARTIAL 无法补全 | 资料采购/Work A |
| 官方真题答案 | 25 题只能做题目映射，不能给答案 | Work C/学科 |
| 学科审稿 | 所有内容不能升级 REVIEWED | 学科 |
| blocks/scene 契约 | 不能导入 | 工程/架构 |

## 七、下一批任务

- W03-A 待 W01–W55 路线确认；若沿用 03A 连续块，候选为 DS01–DS03 来源研究。
- 若不延续，按上游映射表执行；本批按章文件可复用。
- 下一批启动前读取 Work B/C 最新提交与交接；截至本批，Work B W02b/c、Work C W02b/c 仍未生产。

## 八、提交与回读

- 提交信息：`content(w02): Work A OS04-OS06 来源、考纲与真题研究（47 知识点）`
- 提交标记：`Content-Producer: Doubao-Work-A` / `Batch: W02`。
- 回读：`git archive origin/content/w02-a-os04-06-research` → 校验 25 文件、SHA256、JSON/CSV。
- 不合并 main、不强制推送、不删除历史分支、不覆盖其他 Work 资产。

## 九、范围依据

仓库未提供 W01–W55 逐批映射表；W02-A 按“W01-A 已覆盖 OS01–OS03 + 03A 连续顺序”确定为 OS04–OS06。详见 `SCOPE-DECISION.md`。
