# C6-01 · 注册响应丢失后的回执恢复

日期 2026-12-05（北京时间）。代码提交 `fcea4fa359657ef6d95fa58f50fc4261cf83bc92`。依据 [AUTH-01 注册终态与超时查询要求](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-01.md#L22-L26)及 [AUTH-A1 R8 认证回执接口](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json)。

用户确认注册后，页面在写入请求前保存本标签页的原请求键。网络错误、超时、5xx 或无法解析成功响应时，页面查询原回执。刷新页面继续查询，结果未知时保留原请求键。浏览器存储仅包含请求键。原回执由 Core 使用浏览器凭据授权；账号创建成功后的登录需要新验证码。当前浏览器无法取得原回执时，页面提供明确的重新验证入口。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Vitest 与 Vue 构建 | 44 项通过，构建成功 | 原请求键存储、回执命令及状态校验、网络错误、明确拒绝和回执不可取得。 |
| Chrome 158.0.8127.108、隔离 Core 与 MySQL 8.0.46 | 通过 | Core 返回注册 201 后代理截断响应正文，首次原回执查询临时返回 503。刷新后只读原回执，页面展示账号已创建；会话内发生一次注册 POST、两次原键查询。随后以新验证码登录并正常退出。邮箱为隔离模拟投递。 |

AUTH-A1 保持部分实现。验证码签发/验证、登录、退出和设备替换在前端的未知结果恢复仍待推进。正式 HTTPS Cookie 配置、真实邮件渠道、独立验收及生产验证仍待执行。
