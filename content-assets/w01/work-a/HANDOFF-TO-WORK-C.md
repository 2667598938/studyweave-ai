# HANDOFF TO WORK C（质检 / 发布核验）

**来源**：W01-A / `content/w01-a-source-research`
**交付目录**：`content-assets/w01/work-a/`
**基准提交**：`8e2c287b5f8030af5877b30715879ce5009125f7`
**状态**：候选资产，可审阅，不可作为“已验收内容”发布。

## 一、先做机器校验

在 `content-assets/w01/work-a/` 下依次执行：

```bash
sha256sum -c SHA256SUMS.txt
python3 -c "import json,glob; [json.load(open(f,encoding='utf-8')) for f in ['coverage-report.json','manifest.json','source-verification.jsonl']]"
python3 - <<'PY'
import csv,glob
for f in glob.glob('*.csv'):
    with open(f,encoding='utf-8') as h:
        n=len(next(h).split(','))
    rows=list(csv.reader(open(f,encoding='utf-8')))
    bad=[i for i,r in enumerate(rows) if len(r)!=n]
    print(f,len(rows)-1,'cols',n,'bad',bad[:5])
PY
```

预期：所有 CSV 列数一致；`source-verification.jsonl` 18 行且每行可 `json.loads`；`coverage-report.json` 与 `manifest.json` 可解析。

## 二、必须通过的完整性不变量

| 检查 | 期望 |
|---|---|
| 来源 ID 唯一 | `source-registry.csv` 18 行、18 个唯一 `W01A-*` |
| 来源引用闭合 | `os01/os02/os03` 与 `rights-register` 中出现的 `source_id` 均能在 `source-registry.csv` 找到 |
| 知识点闭合 | 三张 map 的 `knowledge_id` 均存在于 `specs/03A/catalog/topics.csv` |
| 大纲映射闭合 | `syllabus-item-map.csv` 的 `knowledge_id` 全部在 03A |
| 真题闭合 | `exam-question-mapping.csv` 的 `exam_source_id` 全部在 `exam-source-register.csv` |
| 缺口闭合 | 报告/审计引用的 `W01A-GAP-*` 全部在 `missing-evidence.csv` |
| 编号不重复 | `map_id`、`audit_id`、`row_id`、`term_id`、`gap_id` 各自唯一 |
| 日期格式 | 所有日期为 ISO `YYYY-MM-DD`；`n.d.` 仅允许出现在无法确定的公开页 |
| JSON 可解析 | `coverage-report.json`、`manifest.json`、`source-verification.jsonl` |

## 三、抽样复核（建议 8 个点）

1. **DS01 勘误**：`BATCH-01-REPORT.md:56` 与 `OS02/quality/quality-report.md:100` 是否仍写“DS01 线性表”；W01-A 是否只在 `catalog-issues.md` 登记而没有改原文件。
2. **OSTEP 章节号**：`lessons/K-OS02-005.md:113` 是否写 Ch36/37；`os02-source-diff-report.md` 是否给出 Ch26/27 的正确纠正。
3. **sources.csv 错位**：SRC-003/004/006 是否只有 16 列；`os02-source-diff-report.md` 的字段位移表是否与实际值一一对应。
4. **公式来源**：`formula/formulas.json` 18 个对象是否都没有 `source_refs`；`coverage-report.json` 的 `formulas_with_source_field=0` 是否一致。
5. **2027 权威性**：`syllabus-item-map.csv` 是否所有行都用 `W01A-SYL-001`（转载件）；有没有任何行写“官方原件”。
6. **真题标签**：39 行是否全部 `VISUAL_INSPECTED` + `NOT_OFFICIAL_VERIFIED`；有没有任何一行写“官方答案”。
7. **权利**：`rights-register.csv` 是否有 `redistribution_allowed>0` 或 AI 训练许可为 Y 的行；预期为 0。
8. **统计口径**：`coverage-report.json` 是否同时给出 921/925/1146、420/1485/347/1254，而不是只给一个“总数”。

## 四、已知缺陷与放行判断

| 缺陷 | 严重度 | 是否阻断候选发布 | 说明 |
|---|---|---|---|
| 2027 正式原件未取得 | HIGH | 阻断“正式考纲”表述 | 只能写“据转载件”；范围结论不得称官方 |
| 汤小丹正文未取得 | HIGH | 阻断“教材正文级”表述 | 只能写“出版社目录页已核” |
| OS02 18 条公式无来源 | HIGH | 阻断 OS02 公式进正文 | 必须补 `source_refs` |
| OS02 OSTEP Ch36/37 错 | HIGH | 阻断 OS02 线程讲义直接复用 | 按 R1/R2 修 |
| sources.csv 三行列错位 | MEDIUM | 阻断机器读取 | 按 R6 重建 |
| 2025 卷“小红书”水印 | MEDIUM | 不阻断线索使用，阻断“权威原件”表述 | 保留水印记录 |
| 2009–2025 无官方答案 | MEDIUM | 不阻断题号映射，阻断答案映射 | 只标题面 |
| taxonomy 缺 9 节点 | HIGH | 不阻断本轮候选发布，阻断完整挂载 | 走审批，不擅自建 ID |
| 其他学科只有章节级映射 | MEDIUM | 不阻断 OS 批次 | 后续批次补 |

## 五、发布标签建议

- 总标签：`CANDIDATE_OFFLINE_ASSET`。
- 来源标签：`ACCESS_VERIFIED`（18/18）、`TEXT_READ`（5）、`TOC_ONLY`（多条）、`NO_URL`（B01 SRC-006，本轮已用 W01A-SYL-002 补书目）。
- 真题标签：`VISUAL_INSPECTED` + `NOT_OFFICIAL_VERIFIED`（39/39）。
- 考纲标签：`CONFIRMED_AGAINST_REPRODUCTION`，禁止缩写为 `CONFIRMED`。
- 公式标签：`RESEARCH_ONLY`，禁止进入正文，直到补 `source_refs`。

## 六、验收标准（满足才可签“候选通过”）

1. 22 个指定文件全部存在，且 `manifest.json` 与 `SHA256SUMS.txt` 覆盖一致。
2. 上述 8 个完整性不变量全部通过。
3. 8 个抽样点全部与报告描述一致。
4. 没有任何“官方原件/官方答案/教材正文已核”的越级表述。
5. 没有任何商业教材正文、插图、扫描页或完整第三方题库被写入仓库。
6. 明确保留 26 条缺口的登记，不用“已登记”替代“已核验”。

## 七、不能签的情况

- 有人把 `W01A-SYL-001`（转载件）写成“教育部官方大纲原件”。
- 有人把 2019/2024/2025 的第三方解析结论写进答案栏。
- 有人把 `formulas.json` 的 `RESEARCH_ONLY` 公式直接搬进讲义而不补来源。
- 有人为凑 1485 条而把 EN1/EN2 的 61 个同构节点重复计数。
- 有人为“补齐”67 章而改动 OS02 原文件或稳定 ID。
