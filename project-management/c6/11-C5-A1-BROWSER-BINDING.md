# C6-01 · 认证回执与凭据的浏览器绑定

日期 2026-12-05（北京时间）。代码提交 `8198758d8a4f4a8d1b5f2312269c3577d86177a8`。范围覆盖 AUTH-A1 的浏览器绑定及凭据重放整改。依据 [A1-06 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-04-C5-b2b25da-auth-candidate-review.md)、[R5-05 补充审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-04-C5-dfbbe01-replacement-receipt-addendum.md)及 [AUTH-A1 R8 接口合同候选](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json)。

- 验证码挑战、认证证明、设备替换凭据和请求回执绑定到原浏览器。同一浏览器的认证写操作还需一次性 CSRF；退出回执另外校验原会话凭据。浏览器凭据通过 HttpOnly Cookie 发送，MySQL 按环境只保存摘要及有效期。
- 普通回执仅返回原命令、结果状态和允许公开的引用。验证码验证、登录或设备替换成功后的同键重放要求重新认证。原业务结果保留，重放不会签发新的证明或会话。V21 保留没有浏览器绑定的历史记录，现行接口要求重新认证。
- 设备替换凭据和候选会话列表只在前端内存中保留。刷新或凭据失效后页面提示重新认证。

## 开发者验证

| 验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、隔离 MySQL 8.0.46 | 59 项通过 | 认证请求回执、事务恢复、跨浏览器证明/回执/替换隔离、退出回执对原会话的绑定、事件投影、学习计划回归。 |
| V20 → V21 实际迁移 | 1 项通过 | 在创建浏览器表并添加首个绑定列后重跑，四个绑定列完整，原回执终态保留且未被补配给任何浏览器。 |
| Vitest 与 Vue 构建 | 41 项通过，构建成功 | 现有前端回归与类型检查。 |
| Chrome 158.0.8127.108、真实隔离 Core 和 MySQL | 通过 | 通过实际页面完成验证码注册、登录、查看并退出当前会话。浏览器确认 HttpOnly、SameSite=Lax 和 Cookie 路径，退出后 Core 拒绝原会话。邮箱使用隔离模拟投递。 |

整项 AUTH-A1 保持部分实现。前端超时后的稳定请求键与回执查询、真实邮件渠道、正式 HTTPS Cookie 配置、独立验收和生产验证仍待执行。
