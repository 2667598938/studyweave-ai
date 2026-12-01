# 03G 证据登记与批判性综述（2026-12-01）
范围：公开文档与论文摘要/正式出版页面的定向桌面研究，非系统综述、非完整论文复现、非实机竞品测试。产品陈述只限文档明确描述；未披露标UNKNOWN，不据此断言功能不存在。访问日期2026-12-01。下列设计推论归研序，不是原文结论。

|ID|来源与定位|可支持的事实|不可推出的结论|设计映射|
|---|---|---|---|---|
|E01|[Gemini Notebook（原NotebookLM）聊天](https://support.google.com/gemininotebook/answer/16179559)，官方帮助搜索摘录|回答可关联所选来源的文本/图像引用|不证明引用正确率|KB04原文定位、范围|
|E02|[来源导入](https://support.google.com/gemininotebook/answer/16215270?co=GENIE.Platform%3DDESKTOP&hl=en)，官方帮助摘录；本次全文打开失败|来源为副本或同步版本；修改来源不必然刷新既有产物|不证明内部索引结构|KB02/05派生物版本与撤回|
|E03|[ChatGPT Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)，官方帮助摘录|项目内聚合文件与对话；项目记忆边界有不同设置|不推断底层ACL|KB03显式作用域|
|E04|[ChatGPT文件留存](https://help.openai.com/en/articles/8983778-chat-and-file-retention-in-chatgpt)，官方帮助摘录|文件可独立于对话保存；删除存在后台处理期限和例外|不照搬30天作为研序承诺|KB05/06生命周期说明|
|E05|[Quizlet Study Guides](https://help.quizlet.com/hc/en-us/articles/18312306436365-Studying-with-Study-Guides)，官方帮助摘录|学习资料可生成提纲和卡片|不证明学习增益、中文可用性|KB04转练习预览|
|E06|[Qdrant Multitenancy](https://qdrant.tech/documentation/manage-data/multitenancy/)，已打开章节 Per-Tenant IDF Statistics、Limitations|共享分片默认共享稀疏IDF；文档列明v1.19.0起可指定IDF语料；分层分片隔离|不证明部署版本支持、性能或绝对保密|KB03、03H统计隔离|
|E07|[OWASP RAG Security](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html)，已打开实施优先级/隔离/输出治理|RAG各阶段都需要安全控制|不是认证或测试结果|KB01—08|
|E08|[AWS S3 version deletion](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html)，官方帮助摘录|开启版本控制后普通删除可能仅写删除标记|不证明研序使用AWS，也不证明所有介质清除|KB05对象versionId清单|
|E09|Lewis et al. [RAG](https://arxiv.org/abs/2005.11401), NeurIPS 2020，预印本摘要对应正式论文|检索非参数知识与生成结合|不是教育正确性保证|KB04|
|E10|Thakur et al. [BEIR](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html), NeurIPS 2021 D&B，正式摘要已打开|18数据集、10系统比较中BM25是强基线；重排/late interaction平均强但昂贵|不直接外推中文408、私人笔记、数学公式|03H基线与分层|
|E11|Liu et al. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/), TACL 2024，正式出版页面|研究上下文位置对利用率的影响|不证明所有新模型都一样|KB04证据顺序消融|
|E12|Li et al. [RAG or Long Context](https://aclanthology.org/2024.emnlp-industry.66/), EMNLP 2024 Industry Track, pp.881–893, DOI 10.18653/v1/2024.emnlp-industry.66，正式摘要已打开|该研究中充分资源下LC平均效果较优，RAG成本较低，Self-Route平衡|不证明自反思可替代安全门，不直接复用其效果数字|KB04短附件LC候选、03H消融|

证据等级：正式论文=研究证据，不等于适用性验证；官方文档=公开功能/机制，不等于实际体验；项目假设=待验证。前一轮AnythingLLM与Dify材料保留于01-product-research，本次未重新打开，不作为新增独立证据计数。
