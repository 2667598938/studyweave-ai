# W02-A 质量报告

> 机器校验、8 点抽样、统计台账与放行判断
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、机器校验结果

| 检查 | 方法 | 结果 |
| --- | --- | --- |
| CSV 可解析 | Python csv.DictReader，utf-8-sig | 14/14 PASS |
| JSONL 可解析 | 逐行 json.loads | 1/1 PASS |
| Markdown 文件 | 存在性/UTF-8 | 9/9 PASS |
| 47 点主表覆盖 | knowledge-catalog 47 行，ID 唯一 | PASS |
| 47 点来源映射 | os04/05/06 合计 112 行，47 点均有 ≥1 行 | PASS |
| 47 点 taxonomy | 47 行，ID 唯一 | PASS |
| 47 点真题覆盖 | 47 行，含 NO_EXAM_EVIDENCE | PASS |
| 32 条 2027 条目 | 32 行；EXACT 22/PARTIAL 6/NO_CANDIDATE 4 | PASS |
| 来源 ID 闭合 | 30 个来源 ID 均在 source-registry | PASS |
| 术语 ID 闭合 | 67 条，term_id 唯一 | PASS |
| 公式线索 ID 闭合 | 18 条，clue_id 唯一 | PASS |
| 来源五态 | 30 行 source_state_5 ∈ 五态集合 | PASS（25 EXCERPT / 4 BIBLIO / 1 LOCATED / 0 RIGHTS_CLEARED） |
| SHA256 清单 | 除自身外全部文件 | 见 `SHA256SUMS.txt` |

## 二、8 点抽样

| # | 知识点 | 抽样动作 | 结果 |
| --- | --- | --- | --- |
| 1 | K-OS04-001 逻辑物理地址 | 读 OSTEP Ch13 §13.3 p.133-135 | PASS：地址空间定义可读 |
| 2 | K-OS04-009 页表 | 读 OSTEP Ch18 §18.2-18.3 p.203-206 | PASS：页表存储/页表项可读 |
| 3 | K-OS04-018 LRU | 读 OSTEP Ch22 §22.5 p.265-266 | PASS：LRU历史实现可读 |
| 4 | K-OS05-005 inode | 读 OSTEP Ch40 §40.3 p.526-530 | PASS：inode元数据/块指针可读 |
| 5 | K-OS05-011 VFS | 读 Linux VFS 文档 VFS Objects | PASS：四类对象可读 |
| 6 | K-OS06-001 I/O控制方式 | 读 OSTEP Ch36 §36.3-36.5 p.448-451 | PASS：轮询/中断/DMA可读 |
| 7 | K-OS06-006 SPOOLing | 只读汤小丹目录 6.6 p.204-208 | PARTIAL：目录未列SPOOLing子节 |
| 8 | K-OS05-014 磁盘调度 | 读 2024 卷 PDF p.6 Q32 | PASS：CSCAN题面可目检；答案未官方验证 |

## 三、统计台账

| 指标 | 数值 |
| --- | --- |
| 来源 | 30 |
| 核验 URL | 52 |
| 权利登记 | 30 |
| 2027条目 | 32 |
| 03A候选 | 47 |
| 来源映射行 | 112 |
| PRIMARY / PARTIAL / TOC_ONLY | 29 / 12 / 6 |
| 真题映射 | 25 |
| 术语 | 67 |
| 公式线索 | 18 |
| taxonomy 缺口 | 11 |
| 缺口台账 | 26（HIGH 12 / MEDIUM 10 / LOW 4） |

## 四、质量限制

1. 无学科专家审稿；所有内容仍是 DRAFT。
2. 2027 正式大纲原件未取得；范围结论只对转载件负责。
3. 汤小丹正文未取得；6 点 TOC_ONLY、10 点 PARTIAL。
4. 25 道真题无官方答案；只做题目识别与知识点映射。
5. 45 条 TOC/相邻来源不能支撑精确算法步骤与数值例子。
6. 本批不生产正文、公式、题库、动画；不能评价教学质量。

## 五、放行判断

| 通道 | 判断 | 理由 |
| --- | --- | --- |
| 格式归档 | 可放行 | CSV/JSONL/MD 可解析，SHA 清单齐全 |
| Work B 正文生产输入 | 有条件放行 | 29 点可直接写；12 点标 PARTIAL；6 点只写提纲 |
| Work C 教学资产输入 | 有条件放行 | 优先 PRIMARY 点；TOC_ONLY 点只做概念级 |
| 正式导入 | 不可放行 | 无 blocks/scene 契约、无学科审核、无官方来源 |
| 对外发布 | 不可放行 | DRAFT/NOT_REVIEWED/NOT_IMPORTABLE |

## 六、必须保留的否定声明

- 不是“已审核”“已验收”“可导入”“已发布”。
- 不是“2027 官方确认”；只是转载件对照。
- 不是“教材正文已核”；只是出版社目录页。
- 不是“真题官方答案”；只是视觉目检的题目映射。
