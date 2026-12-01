# 03H 数据来源、使用资格与污染控制
2026-12-01 定向桌面研究；基线 5c4430824e1dda3516e3c5f8a210e74c2121013b。未下载数据、未检查全部样本或完成许可审查。与02互补。公开可访问、代码许可、题目原始权利、再发布及外发资格是不同概念。
## 外部来源登记
|ID|公开依据|候选用途|限制与当前资格|
|---|---|---|---|
|H-E10|C-MTEB任务清单 https://github.com/FlagOpen/FlagEmbedding/blob/master/research/C_MTEB/README.md ; DuReader Retrieval https://github.com/baidu/DuReader/blob/master/DuReader-Retrieval/README.md|中文段落检索、模型初筛|通用检索；代码Apache许可不自动覆盖所有语料；具体数据版本、原始许可待核；METADATA_ONLY|
|H-E11|C-Eval NeurIPS 2023 https://github.com/hkust-nlp/ceval|中文知识基线；计算机网络、数学等候选子集|官方README列数据CC BY-NC-SA 4.0；不代表允许商业训练或对外发布全部衍生物；需查原题权利及当前版本；METADATA_ONLY|
|H-E12|CMMLU https://github.com/haonan-li/CMMLU/blob/master/README_EN.md|跨学科中文知识|本轮仅检索README摘录，未核原始数据许可全文；METADATA_ONLY|
|H-E13|AGIEval https://github.com/ruixiangcui/AGIEval|标准化考试客观题基线|README要求遵守原始数据许可；仓库MIT不替代原始权利；METADATA_ONLY|
|H-E14|DomMa预印本 https://arxiv.org/abs/2304.11679|考研及大学考试领域知识参照|摘要声称十万题，未确认可下载版本、授权、七科实际覆盖；METADATA_ONLY|
|H-E15|Investigating Data Contamination in Modern Benchmarks, NAACL 2024 https://aclanthology.org/2024.naacl-long.482/|训练污染研究|不能仅用模型答得对推断污染|
|H-E16|Rethinking Benchmark and Contamination for Language Models with Rephrased Samples https://arxiv.org/abs/2311.04850|改写与近重复污染；本轮阅读预印本摘要|不能靠精确hash独立排除语义近重复|
|H-E17|Search-Time Data Contamination https://arxiv.org/abs/2508.13180|检索时返回题目及答案造成污染；本轮仅预印本摘要|定位风险而非断言所有检索到答案都无效|
每数据源登记dataset_id, upstream_url, version/commit, retrieval_date, raw_hash, original_author, original_rights, license_text_ref, allowed_use_internal_eval, allowed_training, allowed_redistribution, allowed_external_processing, attribution, reviewer, expiry, status。状态 METADATA_ONLY/REVIEW_PENDING/APPROVED_FOR_NAMED_USE/RESTRICTED/REVOKED；未知不导入、不上传第三方、不再发布。用户曾设非商用研究目标，但不能自动替代各具体授权。
## 三套相互独立的评测
A 外部公开基准：只在获准版本、规定切分和指定任务上比较，训练记忆风险高；结果只作外部能力画像。
B 私有确认集：学科专家独立原创、明确授权；题干、答案、rubric、义务组、对抗样例不进入模型训练、知识生产语料或调参集。仓库公开只保存设计及统计；真实盲测题另受控存储，不能把题库上传公开GitHub后再称盲测。
C 开卷原文定位：明确目标就是检索已有文档中事实，允许知识库包含答案所需事实；不得把这类成绩称为独立解题能力。
B内部再分推理型（可索引定义/定理/通用例题，不可索引目标题或同题解）、事实核对型（允许权威事实直接出现）、冲突/权限/时效型。目标问题的答案文档出现并非所有任务一概污染：由任务合同决定。索引中命中完整同题解时推理型标CONTAMINATED，不能悄悄剔除；报告受影响数量及重新冻结记录。
## 题族划分与污染检查
原始source_id、document_lineage、题模板、推导结构、原语篇、图表、改写变体、近重复簇连成图；取关联组件作为最小切分单位。归一化前保留原文，不能消除负号、数学域、否定词或控制模型类型。逐层检查原始hash→规范化hash→字符/词n-gram近重复候选→语义近邻→学科人工复核。相似度只用于候选召回，阈值在pilot标注对上选定，不默认某阈值万能；数学仅替换数值、英语共享语篇、控制连续/离散反例、政治年份替换均需族级隔离。若组件过大，报告覆盖损失，重新设计数据来源而非随机切断相关边。
训练污染未知时明确UNVERIFIED；模型厂商未披露不声称无污染。记录模型版本、公开题发布时间、数据创建/冻结时点。比较闭卷、合法检索、oracle evidence及同族改写表现；闭卷正确仅风险信号不是训练污染证明。推理型测试屏蔽题解检索、检查召回与最终上下文近重复，污染配置不得参与正式比较。题库和源索引各有独立hash，任何数据变化新版本。公开报告不暴露盲测正文、金标或私库。
