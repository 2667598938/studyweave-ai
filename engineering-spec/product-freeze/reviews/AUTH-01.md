# AUTH-01 R4 多渠道登录 · 产品规则已签核（保留R2/R3历史）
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

## R3 详细产品方案补充（2026-12-01，待Owner确认）
13渠道范围保持批准，以下只补充详细产品政策；不重投AUTH-02–20既有决定。以ACCOUNT-01-unified-baseline.md及审计表为准，历史建议不作已上线。四个联系方式入口+八个第三方+Passkey；普通邮件/手机共享同一账户密码；社交身份不自动绑定其profile邮箱；稳定subject按实际官方命名空间；Passkey仅已有正式账号后登记。首期Web同源BFF，独立后台域。原AUTH-01单维渠道状态由AUTH-19多维覆盖，必要认证费用由AUTH-03–20明确免费。
### 入口、流程及错误
U02统一登录/注册/恢复页，主入口候选邮箱、手机、微信、QQ及Passkey，更多收纳其他渠道，实际仅显示获准且适用设备/地区的可用入口；允许明确维护说明及合法替代，注册模式、邀请资格、隐私及恢复入口单独展示。不把未接入或测试渠道伪装成功。桌面扫码或官方跳转、手机官方App/浏览器流程；跨设备授权必须有发起意图和一次性安全handoff，不能凭扫码链接自动登录陌生浏览器；用户能看到目标设备/操作并确认。扫码/回调失败、过期、取消、重试、弱网、无可用入口、账号冲突、MFA不足、容量、注册暂停、邀请码不符、预算及风险阻断各有明确合法恢复路径；匿名前不枚举账号，已核验后只显示必要下一步，不泄露他人归属及资产。return_to只允许注册内部路径，避免旧身份跨账号缓存；用户取消或重新登录不泄露上个用户草稿。
登录意图可识别已绑定稳定身份；未绑定凭据通过受信短时限用途回执进入明确选择“创建新账户”或“绑定现有账户”。在请求证明前告知验证仅用于身份确认及随后本人主动选择的注册/绑定；新动作需要绑定原意图、当前浏览器/环境、作用域、身份、安全版本、一次性消费、当前准入及确认。若渠道/用途政策不许可转换、证据过期、会话变化、原告知不覆盖，则重走相应用途验证。不可将LOGIN_OTP当通用恢复码、无需已有账户证明即绑定、客户端自改purpose或自动开户。密码登录仅已设密码的既有账号，未登记密码不触发注册；Passkey未知credential不自动开户。完成完整认证后如达10会话上限，先限用途显示本人可撤销会话，明确选择并在Core原子撤销与建会话；取消无撤销，新会话不提前开放业务。登录/开户/绑定/会话终态独立；超时查询权威回执。
### 技术与上线
采用已审固定adapter、服务器核签、严格回调/issuer/audience/PKCE及nonce按协议、禁止任意端点/降级，OAuth code仅在合法协议回调所需处短暂出现并清理，不进入日志/分析/AI；不可把OAuth当全部OIDC。Passkey UV及RP验证；严格MFA与普通二次验证分别显示，当前账户policy覆盖13入口；Owner强认证不沿普通入口。邮箱地址域名规范化及保守local-part策略，Unicode与密码语义S7确定。首期推荐A邮箱OTP、邮箱密码（密码已设才可用）及合格Passkey独立验收；B手机、微信QQ；C抖音及其余外部；批次仅排序，不是生产承诺，某渠道证据充分可独审调整批次。Microsoft先个人账号，组织租户另审；未知微博主体字段、微信/QQ/Apple申请资格及各平台网络/数据处理待实测。合规、安全、预算、独审、真实E2E全部成立才开放；无依赖不启用，不承诺13渠道同日上线。AUTH-19停用及回滚不复活凭据。W3C WebAuthn L3、RFC10017、NIST SP800-63B-4本轮已打开原始规范（见统一基线§9），不宣称研序符合AAL或已通过安全测试。
### AUTH-01 待Owner裁决
Q1 接入：保留13项范围，A邮箱及经验证Passkey、B手机/微信/QQ、C其余按证据逐步上线，独审允许调整顺序（推荐）/仅先做邮箱两入口，其他批次另审。
Q2 统一入口：采用上述明确告知、短时一次性身份确认回执及显式注册/绑定派生意图，必要时重验；绑定仍需既有账号证明（推荐）/注册及绑定一律重新独立验证新身份，不复用初始证明。
Q3 第三方范围：Microsoft首期个人账号，组织租户后续审查；官方稳定主体与应用迁移独立，未知平台禁用（推荐）/同时研究个人和组织租户，组织资格未验不得开放。
Q4 认证呈现：普通二次验证与严格MFA分开，按实际证明而非渠道名称，严格MFA当前所有入口不降级（推荐）/首期仅开放合格严格MFA路径，暂不开放普通二次验证产品选项（涉及AUTH-13已批准范围，需明确修订）。
Q5 会话满额：完整认证后限用途选择本人旧会话，原子撤销及创建，不提前发完整session（推荐）/要求本人通过既有会话先退出，再重新登录；无旧设备时仍需安全恢复路径。
Q6 页面及异常：主入口+更多、合法动态布局，桌面/手机官方流程，未验证前防枚举、验证后最小下一步，失败/取消/不可达均提供安全替代（推荐）/所有已获准渠道平铺展示，其他安全规则不变。
状态仍SCOPE_APPROVED_DETAIL_CANDIDATE，等待明确Q1–Q6批准；不存在真实接入、UI实现或生产验收。

## R4 Owner签核（2026-12-01）
用户明确选择A1–A6推荐方案，补充意见：无。覆盖R3待决及R2中冲突的旧候选；13渠道范围不变。
A1. 保留全部13渠道，A邮箱及合格Passkey、B手机和微信QQ、C其余，分批验收，可经独审调整顺序，未知资格禁用。
A2. 明确告知后，使用短时一次性限用途回执派生注册或绑定意图，必要时重验，绑定仍需已有账号独立证明。
A3. Microsoft首期个人账户，组织租户后续专项，稳定主体与应用迁移独立核验，未知平台禁用。
A4. 明确区分普通二次验证与严格MFA，所有入口遵循实际认证因素及当前账户政策，不降低严格保护。
A5. 完整认证后以限用途意图选择本人旧会话，原子撤销及创建新会话，取消不撤销，不提前开放业务。
A6. 主入口加更多登录方式，后台合法动态配置，桌面及移动适配，验证前防枚举，验证后最小信息，保留合法恢复入口。
状态APPROVED_PRODUCT_RULES；Passkey列入A批次但只能在已有已验证账户后登记，普通账户合格UV与独立Owner硬件RP分开；A批次/顺序获准不等供应商及生产启用。原R3待决段是历史，当前详细规则已批准，工程参数、实际资格、接口、测试仍未验证，全部NOT_RUN。ACCOUNT-01整体另行签核。
