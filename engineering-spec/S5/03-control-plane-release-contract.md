# S5-C 配置及跨域发布合同（候选）
D17唯一控制面，D16活动连接O24/O12/O16/O19；沿02F审批及执行器。各域配置独立类型与数据权威，统一发布协调，不用无类型全局JSON覆盖任意业务字段。
## 对象与生命周期
ConfigDefinition: key、authority_domain、schema_version、allowed range、allowed scope、risk policy、fallback、handler、required dependencies。ConfigRevision: key+scope+revision、immutable payload/hash、base head、environment、effective/expires、author、validation evidence。ReleaseManifest: release id/revision、成员不可变版本、依赖、受众、时间、审批hash、expected heads、activation/rollback reference。原owner_change_requests与execution_jobs负责审核/执行，禁止另建审批库。配置修订和发布状态分开；草稿→待审→已批准/待执行→已准备→ACTIVE/SCHEDULED；FAILED/UNKNOWN不等于生效。传播状态独立，客户端离线不阻断权威配置。
## 事务与发布
1 保存草稿：typed schema、业务规则、对象ACL；CAS；仅写草稿。2 预览：当前与候选、影响对象范围、价格/权益、桌面/移动预览、缺失证据UNKNOWN。3 审批：冻结hash、依赖及expected heads，依02F R/D/A/E；低风险直接发布/预授权未获批准不得擅开。4 prepare：逐域持久化不可变候选版本及准备回执，尚不可被运行时读取为有效。5 activate：Core同一权威激活门锁定release/相关head并校验全部依赖、审批、版本、环境、有效期与撤回水位；原子切换单一有效清单指针，运行时从该清单读取已就绪版本；不能保证跨域物理原子时禁用该组合或明确过渡状态，禁止先显示免费后才改价格。6 outbox通知客户端按版本重新获取；客户端旧schema/过期则回退，最终报价/准入仍由Core执行。7 回滚必须新修订、重新验证当前资格，禁止复活旧权限/已撤回内容/改历史账目。
## 冲突和优先级
权限、考试、隐私、可信验证、硬资源/价格门 > 合法有效配置 > 活动优惠 > 用户偏好与展示；配置不能扩大权限。重叠受众同placement需确定优先级及冲突拒绝，不以最后保存覆盖；商品与费率不能并发静默修改原承诺。活动[begin,end)以服务端时间，停止和领取共用权威门，旧标签不授权新收费。D17可配置但不能关闭核心不变量。安全事件同步限制只用02F现有固定白名单，AI只能准备方案，恢复需原审批。平台Owner工作授权的旧eval_bundle_versions外键仍为生产阻断：候选统一真实注册execution_profile版本（purpose、工具/模型、数据范围、质量门），禁止伪造bundle；物理迁移及合规审批待完成。
## 前台合同与可观察性
Manifest仅注册组件props、受众计算结果、schema/版本、失效、server time、fallback；禁止脚本、任意HTML/URL、密钥、名单、私人数据。服务端准入不依赖前端flag。SSE/事件只通知版本变化，客户端重拉并按版本去重；不能把传播完成当业务执行。Owner视图显示草稿、批准、实际生效、传播、停止、回滚的不同回执。所有AI使用计量而不扣Owner额度。完整路由、物理表和事件schema待后续，不承诺实际实时SLO。
