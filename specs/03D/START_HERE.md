# StudyWeave R3-03D · 混合检索、排名融合与重排序

本批L1规格与离线参考程序，不是正式检索服务。阅读顺序：INTEGRATION.md → features/RET-01..08 → contracts → fixtures/qrels.json → tests。`Handbook.html` 为实际实验数据的可交互手册，不是生产UI。

## 复现
Python 3.10+ 标准库即可：在本目录执行 `python reference/run_demo.py` 再执行 `python tests/test_reference.py`。`fixtures/03C_index_results.json` 保留上一批原始输出；`corpus.json` 将其15个块映射为C01-C15，追加18个Sxx自制教学片段，明确C15占位不可检索。`qrels.json` 为作者预先标注的26条小型查询，grade 2=充分、1=相关但不充分、0=不相关（未列默认为0）；含20条有充分答案、6条无充分答案。`tests/pre_run_freeze.sha256`记录首次运行前固定语料、标注、参考策略。`retrieval_results.json` 是实际实验全量输出。无网络或模型密钥需求。勿将演示材料上传生产知识库。

## 当前完成边界
实际运行BM25、词法哈希、RRF及启发式重排，比较全科与已知科目两种场景。真实神经模型、生产检索引擎、正式Benchmark、ACL服务、MySQL事务均未验证。所有输出`formal_publication=BLOCKED`；相关性门CANDIDATE_ONLY不等于能回答。禁止将结果写成正式模型准确率。
