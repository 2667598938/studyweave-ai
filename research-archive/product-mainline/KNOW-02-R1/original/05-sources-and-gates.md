# 来源、矛盾及门禁
- main固定SHA 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6：engineering-spec/S1/01-product-capability-tree.csv KNOW02；engineering-spec/deep-binding/01-action-binding-crosswalk.csv ACT036–038；engineering-spec/product-freeze/reviews/PRIV-05-owner-signoff.md；specs/03G/MIGRATION_DECISIONS.md及features/KB-01.md、KB-02.md、KB-03.md。03G迁移仍未冻结DDL；本轮不实施。PRIV05既有24小时候选与长期晋升须保留；不能为OCR/索引单设外发授权；文档版本与索引世代双CAS，统一Core权威。
- OWASP File Upload Cheat Sheet https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html （2026-12-02核阅公开搜索结果）：格式允许列表、真实签名、容量限制、隔离存储、安全扫描及解析资源控制；并非本项目安全验收。
- OWASP Prompt Injection https://genai.owasp.org/llm2026/llm012026-prompt-injection/ 及 RAG Security Cheat Sheet https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html （同日核阅公开搜索结果）：检索文档也可能包含恶意指令，须独立权限与隔离。未运行实际攻击测试。
- 候选容量、文件及批次数均为设计假设，不是既有会员权益或供应商承诺；实际并发容量、对象库存、扫描及解析性能需独立实测。所有软件验收NOT_RUN。不得依据本轮签核启动生产、真实用户文件、真实支付、外发或业务代码。原历史原件不覆盖，新增独立征求授权。
