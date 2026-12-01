# AUTH-01 R2 多渠道登录 · 范围已确认
用户明确决定（2026-12-01）：“研序需要支持邮箱验证码登录、邮箱密码登录、手机号验证码登录、手机号密码登录、微信登录、QQ登录、抖音登录、Google登录、Microsoft登录、Apple登录、GitHub登录、微博登录、Passkey通行密钥。补充意见：无。” 仅确认全部13种产品支持范围；不把建议批次、资质、注册方式、安全细则或上线状态算批准。S1-ACCOUNT-01仍DISCUSSING。CSV为逐渠道实现/身份/验收候选。无实现。
## 共用交互及实现
手机号/邮箱可选验证码与密码；密码为同一个研序账户凭据，不为两个联系方式分别维护密码。任意合法邮箱走统一发送链，QQ邮箱与QQ OAuth、Gmail与Google登录独立。桌面社交扫码/授权跳转，移动端按官方支持方式适配，不强制手机扫自己屏幕；回调保留安全return_to，取消/超时/拒绝明确回到原页。主入口建议邮箱、手机号、微信、QQ及通行密钥，更多收纳其余，按设备和可用性调整，非最终视觉。识别已绑定稳定身份进入原用户；未绑定进入AUTH-02，不自动建第二账户或凭邮箱/昵称合并。OAuth state一次性绑定发起session、固定回调、PKCE/nonce按协议支持使用，服务端交换和验证；不得把所有OAuth都当OIDC。登录只请求必需身份，拒绝无关联系人、仓库、作品权限；不保存第三方长期token除非有独立获准用途。Passkey公钥凭据不是Apple/Google登录：服务端保存公钥及credential id，私钥由认证器管理；平台本地指纹/面容解锁不上传生物模板。稳定RP ID、HTTPS、challenge/origin/RP/UV验证；建议先经已有已验证身份创建passkey，是否支持passkey-only首次开户在AUTH-02讨论。恢复不能仅依设备。参考NIST SP800-63B-4，建议单因子密码至少15字符、允许长密码/密码管理器、泄漏密码阻断、成熟哈希；具体参数AUTH-05。邮箱OTP为低保障便捷登录，不宣称符合NIST认证保障等级；SMS受限且有回收号风险；Owner高风险操作须强认证、不可仅邮件/SMS。
## Owner控制
沿D17/O22/O23/O19/O03。各渠道状态UNCONFIGURED/CONFIGURED/VERIFIED/ENABLED/DEGRADED/DISABLED，审核资格另记；上线前测试凭证/回调/真实授权成功与故障降级；注册开关与既有登录开关分开，禁用前识别唯一登录渠道用户并提供安全替代。展示顺序、默认入口、启用区域、限流在批准范围内配置；secret仅写入安全存储、脱敏审计、版本及回滚。不能由Owner或AI代登录用户、获取验证码或凭据。认证非AI功能，建议不扣用户AI Token，实际邮件短信费用与供应商预算独立；此费用政策待统一。Owner角色授予独立，不能从社交登录自注册Owner。
## 查证及限制
继承ACCOUNT-01 R1微信/QQ/短信/邮件参考；本轮补核以下官方资料：
- https://developer.open-douyin.com/docs/resource/zh-CN/dop/ability/opensdk/user-authorization/solution （网站扫码、openid）
- https://developers.google.com/identity/gsi/web/guides/verify-google-id-token （sub及后端验证）
- https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc 及 https://learn.microsoft.com/en-us/entra/identity-platform/id-token-claims-reference （个人/组织账号与sub/oid/tid）
- https://developer.apple.com/help/account/capabilities/configure-sign-in-with-apple-for-the-web 及 https://developer.apple.com/documentation/signinwithapple/receiving-a-users-identity-token （primary App ID及隐私邮箱）
- https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps 及 https://docs.github.com/en/rest/users/users （OAuth与真实用户id）
- https://www.w3.org/TR/2026/REC-webauthn-3-20260825/ （WebAuthn 3）
- https://pages.nist.gov/800-63-4/sp800-63b.html （参考安全设计，不宣称合规）
- https://open.weibo.com/wiki/Oauth2/authorize （无可读正文），https://docs.authing.cn/v2/guides/connections/social/weibo/ （辅助接入说明，非官方资格证据）。
微信/QQ/微博个人开发者网站申请资格未核；Microsoft组织租户开放策略待决；Apple资格未具备证据；所有渠道实际接入、成本、可用性、浏览器实测NOT_RUN。批次仅建议，不是删除渠道。13渠道范围已批准，完整AUTH-01实现方案仍候选。
