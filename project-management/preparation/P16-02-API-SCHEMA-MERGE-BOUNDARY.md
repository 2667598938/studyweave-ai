# P16-02 API与Schema全局合并候选
历史18份OpenAPI的429操作声明，按method+相对path（路径参数名归一）得到417键、12双声明冲突；98个同名Schema声明属于37组。[API逐行路由](P16-02-API-ROUTE-AUTHORITY-CANDIDATES.csv) blob 8e7295da75c7c13b93973fc725bfd37acda07a5d；[Schema命名空间](P16-02-SCHEMA-NAMESPACE-CANDIDATES.csv) blob c19e0d8dfe4ba2dce8a9b2191d8b623e9e52ebc4。来源S7/01,02,03,12，逐行保留原operationId、路径、source。静态库存核对而非解析后真实路由数；没有生成可运行OpenAPI。
- 3 learning/focus重叠：同Core事实和幂等域，旧兼容、版本、过滤及响应超集；6 billing重叠：类型化执行、统一授权实体、唯一结算，禁止假费用/假hold；run snapshot保留02D getSnapshot权威，扩展S5摘要，修正首次候选路由的权威标签；Owner review由02F明确替代旧审批入口；删除状态合并R2隐私/03G/S5-E证据，不以简单完成代替真实清理。
- 新旧契约实际比较：base path、网关、参数类型/required/serialization、headers、body、responses及错误、status codes、security inheritance、callback/webhook、schema refs/anchors/discriminator/nullable/约束，需完整解析器。相同名称不等同义，按原source+name保留；只在结构和语义/权限等价证据成立后合并。原P3三认证冲突另行保留，不假定在12组内。
- 统一响应须维持原成功、受理、失败/UNKNOWN语义；错误code/message/request_id、可选trace_id、受控details；旧客户端版本适配。ID新ULID首位0..7；U64十进制字符串须比较18446744073709551615上界；货币YC整数最小单位、成本DECIMAL(24,8)独立；不从JS Number损失精度。兼容层无第二权威副作用。
- 逐操作冻结仍需具体输入输出JSON Schema、领域owner、handler、权限和作用域、幂等、回执、事务、限流、测试证据；所有429行候选未冻结、实际NOT_RUN。S7-B01/B05/B06保持OPEN。A0/A1原门不变。
