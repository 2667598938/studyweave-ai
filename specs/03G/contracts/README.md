> 历史7表12操作候选草案，不是现行研发合同。R2逻辑字段与23项操作清单见 [22](../research/22-contract-design-R2.md)，并发和清理见 [23](../research/23-concurrency-deletion-and-delivery.md)。最终DDL/OpenAPI须按此统一后再实施；不要叠加旧表或直接迁移。

# 03G 历史候选增量契约
7表、12操作、15 schema是早期候选。当前研究设计以 ../research/16-design-baseline-R1.md 为后续修订输入；冲突清单见 ../research/18-contract-alignment.csv。旧上传会话要求已有documents行，与新上传顺序冲突；独立staging为设计选择，尚未改DDL。当前契约未支持会话附件、历史读取、完整版本世代绑定、依赖清理、受限留存及细粒度外发。03A/03B/03C/03F权威仍复用，禁止把旧SQL直接当实施基线。真实集成属于后续开发。
