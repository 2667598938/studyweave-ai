# StudyWeave 03F · 可信RAG与教学证据验证

L1候选工程契约 + 有限离线参考实现。阅读顺序：INTEGRATION.md → features/TRU-01..08 → contracts → EXPERIMENT_REPORT.md → DELIVERY_QA.md。Handbook.html可离线交互查看61条真实参考运行结果，正式学生端未实现。

复现（已安装requirements中的SymPy时）：
```bash
python -B reference/build_fixtures.py
python -B reference/run_experiment.py
python -B tests/test_verify.py
```
原始03D C02作为本批独立保存的未审核回归样例。所有其余证据均作者合成；参考任务义务与证据是预先固定的白名单，不接受自由自然语言生成。仅当全部required checks通过才渲染结构化答案；VERIFIED_FIXTURE不代表RELEASED。生产服务、真实模型、学科评审、数据库与权限未运行。

本批依赖03A、03B、03C、03D、03E与02E/02F；下一批03G公共及个人知识库。严禁将合成材料发布为真题或真实政策。完整知识目录的核验、教学正文与真实模型评测仍未完成。
