# Yanshi R3 · 02E 模型质量、教学评测与LLMOps

本批承接R1/R2/02A–D；10项候选功能规格。不是整个项目完成版。先读 INTEGRATION、SUBJECT_PROTOCOL、RESEARCH_SOURCES，再逐功能实现。任何外部模型评测在通用平台外呼许可实施前必须BLOCKED。原包不修改。真实质量报告、MySQL迁移、跨服务门控尚未执行，不允许上线；手册浏览器检查结果见QA。运行 `cd tests && python -B test_reference_eval.py` 复算参考测试；测试是合成输入，非模型表现。不得用参考测试通过数冒充教学准确率。请优先处理文档中列出的实际依赖和待决契约，不得生成空实现。
