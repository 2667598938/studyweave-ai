# P2 AUTH-A0输入原件恢复及预检准备
日期2026-12-04；固定输入 ccedf9b1c65cc89ced354e43017f9a087e8bd273；P1提交6/6回读匹配。
实际从Owner文件库恢复两个同名历史交接ZIP（含(1)副本），64,664字节，独立SHA256均为 47b32ae665237a6bc63db87c97430d8b7c32cca1db6289e15d76cb1b52d4043a；两个包完全同摘要。ZIP包含36个成员，CRC全部通过，35份SHA256SUMS登记全部重算匹配（唯一未登记是清单自身）。
G0独立原始报告36,974字节、557行；独立SHA256 b928ba0bc5c4a3d8e7dfb7abf5650bddbdaee8f2f1c1f90fdd2ae58a710b776d 与原历史登记一致；ZIP内报告与独立文件逐字节一致。
ZIP内下列五份合同的实际Git blob算法SHA1与当前远端固定合同5/5一致：
- engineering-spec/product-freeze/reviews/AUTH-A0-implementation-handoff-R4.md | 26758d58850b2c961fb065ba83be20ce87d808e4
- engineering-spec/product-freeze/reviews/AUTH-A0-owner-authorization.md | 73fa3f5da69d46f9743e61a3bc673ab68f1c50e3
- engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv | 6ef3454dac6d5f1bce86608a8efadd6312c46017
- engineering-spec/product-freeze/reviews/AUTH-G0-review-R4.md | 436252c696701159fe49690648c548f05684b065
- engineering-spec/product-freeze/reviews/AUTH-G0-conflict-crosswalk-R4.csv | 89903dda249fca8c59038e39a5b3df73e5aa8dd6
原件私下提供给Muse：StudyWeave_AUTH_A0_A1_R4_Doubao_handoff.zip；名称保留表示旧原件，不是当前执行者。报告已包含其中。禁止将含私有报告的原ZIP/报告上传公开GitHub；本次只入库非敏感校验回执、预检和空白验收模板。历史START-HERE和A1 R4只是旧快照，必须先读当前授权；A1未授权。
本地实际工作树、Muse访问、容器运行、JDK/Node/镜像版本、隔离、真实构建及12项实际验收均尚未验证；准备不等于验收。P2材料恢复通过，待P3/P4完成正式交接；尚无开发任务可领取。
