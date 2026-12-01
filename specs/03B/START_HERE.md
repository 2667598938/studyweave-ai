# R3 03B · 资料解析与知识提取

阅读顺序：INTEGRATION.md → features/PAR-01…10 → contracts/openapi.yaml、core_additive.sql → traceability.csv、tests/acceptance.csv → reference/README.md 与 DELIVERY_QA.md。

继承R2、02A–02F审查版、03A。03A负责发现、来源及考纲；03B只负责资料解析与候选证据。03C负责分块和索引。所有生产契约仍为L1；参考脚本仅在合成样本运行通过。不得将解析结果直接发布为标准知识。

正式开发首个纵向切片：已授权的数字PDF快照→预检→队列→逐页解析→复核→知识候选→交接→撤回验证。再扩展Word、Markdown、网页、图像、公式和复杂表格。先实现本地路径，02F依赖解决前不调用外部AI。
