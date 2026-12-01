# R3 合并边界与验收
13共24个候选实体变更，16共12个HTTP操作，17共6事件。16复用既有focus/duration/run snapshot路径；新增tasks/operations/automation；现有plan preview/commit、attempts/feedback、reviews/rate、sync push/pull保持原路径，尚未逐字段合并。TaskDraft各due_kind互斥、数量单位、时区及主体校验必须领域实现；PATCH当前为完整候选替换而非任意JSON patch。Receipt 202仅受理，查询结果才确认提交。policy_ref/scope_ref/consent_ref准备合同尚待完善；未提供服务端内部命令/评分修订等完整API。RunSnapshot只最小摘要，不能替代现有02D完整snapshot、费用及验证结果。事件是内部outbox候选，不是浏览器授权数据；不覆盖SSE既有事件。18实际执行14项孤立算术/结构断言，不能证明业务实现、锁竞争、独立验证或标准OpenAPI/Schema通过。
迁移顺序：先扩展nullable字段与子表→盘点旧枚举/归属/版本→真实数据可证明才回填→兼容投影比对→同一写路径切换→独立事务测试→必要收缩。C24/C37/C38/C40/C41/C48逻辑与物理候选已补，不关闭冲突；学习证据修订与曝光细节关联E的C05/C11/C43，待安全合同统一。R2计费/配置开放项仍存在。
## 待执行验收（均NOT_RUN）
|ID|场景|期望|
|---|---|---|
|D01|independent task without plan|null plan, same task ID, no hidden plan|
|D02|100 words no duration|quantity and unit; no fabricated seconds|
|D03|task moved while plan preview pending|version conflict, re-preview|
|D04|two devices start simultaneously|one active head; duplicate returns same receipt|
|D05|task subject edited later|historical attribution unchanged|
|D06|focus overlap imported|union total; disputed bucket|
|D07|open grading pending|no zero or mastery update|
|D08|late model result after regrade|generation rejects old projection|
|D09|view solution then H0|exposure preserved|
|D10|review rating corrected|append revision and replay|
|D11|task commit response lost|query operation; no duplicate|
|D12|task succeeded reminder failed|partial and only safe failed step recovery|
|D13|worker lease expires after send|UNKNOWN, no blind retry|
|D14|cancel competes with claim|Core gate linearization|
|D15|subscription edited same occurrence|one instance|
|D16|free activity ends before automated call|no paid claim without authorization|
|D17|outbox replay|inbox dedup, no new side effect|
|D18|sync cursor after revoke|deny old payload; safe rebootstrap|
|D19|SSE cursor expired|410 snapshot, no duplicate execution|
|D20|old GenUI task card edits|CAS conflict and re-preview|
下一步E工作包：考试锁、隐私撤回、内容验证及角色授权，之后S6剩余商业/服务与完整合同合并、S7高保真和验收。不继续增加模块。
