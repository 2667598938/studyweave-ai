# P3 A1既有合同静态收敛（非实施冻结）
固定父 4af7204cecb6d2373ddedae80ce27e235a632807；P2远端7/7核验。对R8原9操作、16 schema生成R9叠加候选：通用Error不替换，按R9各操作+HTTP细分54组错误枚举（63行）；注册CREATED必须NOT_CREATED及一次性续接，200重放不发秘密；UNKNOWN禁止原HTTP/result_code/result_ref。保留路径、鉴权、参数、响应状态、头的R8原结构。141/141项限定静态/合成检查通过；不是外部标准OpenAPI/JSON Schema完整校验、实际HTTP或运行库通过。测试含正负例及声明锁图；所有真实软件验收仍NOT_RUN。
S7历史扫描与R8路径实际对账发现3个重合：POST /auth/register, /auth/login, /auth/logout；原R2和R8 base均/api/v1。旧register verification_required、旧login access_token、旧logout bearer与新BFF语义不等价。保留历史路径及兼容义务，禁止重复注册handler或恢复旧token绕过新安全策略。全仓路由/版本适配尚待实证，不自行改变产品政策。
182候选字段、12物理映射、6事件、11 A1局部命令锁序保持原件；声明图无环不证明实际FK/跨域锁图无环。四组无旧同名证据的MAP不伪造运行表；实际MySQL DDL、消费者合同和两连接测试依赖A0交付。A1未冻结、仍BLOCKED；本准备不要求伪造A0之后才有的证据才能交接A0。S7、OC、LEARN-CROSS风险均保持。
当前只准备已获准A0的Muse最终交接，P4不解锁A1。源文件及固定Blob：
- engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json | c9314a0464bc06befd53eb5a18409659a98b0fe1
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-error-candidates.csv | 4ad1385883767b4ae17975ff98d01f6a43cf0590
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-contract-convergence.md | 7889c5ee3f6d82619684c394cf35211f3ee871a1
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-physical-map.csv | c4e18ea5e4301bfe65d03dfef51837410594cc05
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-event-candidates.csv | 5c191ea9dad1244fa2a320ac8c450e15659e7922
- engineering-spec/product-freeze/reviews/AUTH-R9-lock-candidates.csv | 4ba5b7eaa333d5e9695d540f2866dc5a5fb3a39c
- engineering-spec/product-freeze/reviews/AUTH-A1-R8-field-consolidation.csv | d7edbaa8415e714319f7033ed92bc4d6973f7d0a
- engineering-spec/product-freeze/reviews/AUTH-A1-R9-acceptance.csv | f4661cafa7c08dfb37c9b8dc5cf263be1677b004
- engineering-spec/S7/01-api-operation-inventory.csv | e71e9dcfee4095b30cdac142d59de8811347cfb5
- engineering-spec/S7/13-contract-merge-authority.md | d450cf6fef56761d917bb2193f7658b8cadd01ca
- engineering-spec/S7/14-event-envelope-reconciliation.md | 9ea634857945c2ef59ed421aa9adb4df7b953a10
