# 公共与私人知识库：产品研究
资料依据：AnythingLLM 官方文档 https://docs.anythingllm.com/chatting-with-documents/introduction （1.8.5及以上）；Dify 官方项目文档 https://github.com/langgenius/dify-docs/blob/main/en/cloud/use-dify/nodes/knowledge-retrieval.mdx；OWASP https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html 。本次为文档研究，不是实际竞品操作或用户访谈。
AnythingLLM区分对话临时附件和工作区持久索引；研序借鉴生命周期区分，临时附件不自动加入资料库。Dify支持元数据过滤、Top K、阈值；研序把检索参数留给后台，学生只选择资料范围，且过滤不能代替授权。OWASP强调派生数据权限、文档污染、撤回与缓存隔离；研序采用独立Core授权。
用户假设：考研学生需要在复习过程中复用资料、定位原文、发现教材与个人笔记差异；不希望学习工具变成向量数据库控制台。待访谈验证，不宣称已有用户证据。
优先级：P0个人资料、学科分类、当前会话附件、来源范围、引用查看、删除与导出；P1版本比较、批注关联、重复资料提醒；P2教师共享与协作须单独合规研究。公共知识与私人资料可同时检索，但明确来源，冲突不自动覆盖。私人内容不进入公共训练。
研究验收：可追溯来源、任务场景、设计决策与待验证假设；不要求部署生产服务。
