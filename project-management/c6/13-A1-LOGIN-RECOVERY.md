# C6-01 · 登录响应中断后的原会话恢复

日期 2026-12-05（北京时间）。代码提交 `ecec8241f0f7a4d6c85b2184c3a3e690ee3ccddf`。依据 [AUTH-01 认证终态与超时查询](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-01.md#L22-L26)、[AUTH-A1 R8 登录及回执接口](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json)和 [A1-06 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-04-C5-b2b25da-auth-candidate-review.md)。

登录写入前，前端在当前标签页保存请求键。响应中断或刷新后，前端按原键和原命令查询。Core 同时验证原浏览器和命令。仅当当前 Cookie 已持有该次请求创建的活跃会话时，回执会附上该浏览器已有会话的标识；恢复进入业务前，前端再次校验当前会话标识。已提交但浏览器缺少原有效 Cookie，或设备替换凭据随响应丢失时，页面提示重新验证邮箱。回执只读，不签发凭据。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21 与隔离 MySQL 8.0.46 | 59 项通过 | 命令不符及缺失拒绝、无会话/其他活跃会话/已撤销会话不返回原会话标识、原活跃会话匹配、登录重放不签发凭据、注册和计划回归。 |
| Vitest 与 Vue 构建 | 45 项通过，构建成功 | 原键存储、命令与结果校验、可恢复会话、需要重新认证和设备替换。 |
| Chrome 158.0.8127.108、隔离 Core 与 MySQL | 三个场景通过 | 登录已提交后截断响应，首次查询暂不可用。刷新后，原 Cookie 保留时进入原目标页，原 Cookie 丢失时要求重新验证邮箱；各场景只有一次登录 POST 和两次原回执查询。注册断线后恢复与退出回归通过。邮箱采用模拟投递。 |

AUTH-A1 保持部分实现。验证码签发与验证、退出和设备替换自身的异常恢复仍待完成。真实邮件、正式 HTTPS 配置、独立验收及生产验证仍待执行。
