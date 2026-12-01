# AUTH-06 R2 第三方账户绑定 · 七项产品规则已批准
固定基线 41b8ccbacf4507f97b19f5a36e8f245e478ccc80。实际复核AUTH-01渠道矩阵、AUTH-02注册规则、AUTH-05 R1及本轮签核、R2 core_schema/OpenAPI、Owner O03。历史R2身份相关表只有users/user_roles/auth_sessions，users仅可空email/password_hash，历史API只有auth/register/login/refresh/logout/recovery/confirm，无明确绑定、身份列表及OAuth intent合同；O03仅搜索、冻结、会话撤销与历史，不能当作已实现绑定。本轮只定产品，不写代码、DDL或实际OAuth授权。
## 1. 定位与范围
按已批准矩阵逐项复核第三方渠道：微信、QQ、抖音、Google、Microsoft、Apple、GitHub、微博，共八种。AUTH-01历史“七种”的文字计数错误；13登录方式=四个邮箱/手机验证码或密码入口+八个第三方渠道+一个Passkey。密码/邮箱/手机/Passkey不属于社交OAuth；同一账户安全中心展示，分别走AUTH-03/04/05/10及Passkey登记专项（AUTH-13/19补齐），不把凭据管理混为社交OAuth。绑定=将新身份加至现有user_id，不改变用户身份、角色、会员、钱包、任务、笔记、作答或学习记录；不触发注册奖励、新建用户或合并资产。默认普通账户可以同时绑定不同平台；候选首期每平台最多一个有效身份（生产同一平台若确有不同租户/应用则按已批准命名空间核，仍不绕过每渠道上限）。每外部稳定身份在同一环境只归属一个研序账户。解绑AUTH-07、重复账户AUTH-08，不能借绑定接口覆盖。
## 2. 两个入口与交互
A 已登录→账户与安全→登录方式→选择已启用平台→重新验证已存在的可信研序登录因素→展示用途/平台→官方扫码或授权→服务端验证回调→展示平台返回的最小脱敏身份及当前研序账户→本人明确确认→Core提交→返回原页/状态/安全通知。候选重新认证与绑定意图有效期5分钟（实际扫码时长、可用性和风险评估后冻结）；过期重新认证，不由刷新延长。当前已有可靠会话不等于可绑定；新增渠道本身不能充当旧账户证明。高风险必须独立可信因素或AUTH-09受控恢复。平台支持时提供选账号/重新授权；若无该能力则明确提示在官方平台切换身份，不能假装总能强制第三方重输密码。
B 未登录→点击第三方登录→已绑定身份正常登录原账户；未绑定身份遵AUTH-02选择新建或绑定已有账户。选择绑定后须登录已有研序账号、核旧身份及当前风险，临时第三方验证仅绑定于同一交互意图，最终双侧均有效才提交；若原身份已绑定其他账户，不得借流程登录/合并资产，交AUTH-08。暂停公开注册不自动暂停已有账户合法绑定；分别遵AUTH-19渠道开关。失败/取消/超时不影响原账户及会话；授权成功不等于绑定成功。最后确认时明确“以后此平台可登录当前研序账户”，不得借后台或浏览器自动绑定。桌面扫码、手机官方跳转，安全return_to、无障碍；不强制手机扫自己。
## 3. 身份识别和第三方特性
微信/QQ按实际官方应用命名空间openid（微信unionid仅经官方返回并在合法适用同一开放平台主体时辅助迁移）；抖音应用作用域open_id；Google verified issuer+sub；Microsoft issuer+sub及实际应用/租户上下文，oid+tid仅在官方定义适用时用于关联，不能拿email或组织名称合并；Apple issuer+sub及团队/应用作用域，支持隐私邮箱，开发者团队迁移走官方transfer identifier及核验；GitHub官方服务端已认证用户id、区分实例，不使用可修改login名称；微博稳定ID与命名空间须实际官方文档/控制台确认，未核不上线。绑定身份键由受信服务端验证值、provider及真实作用域组成，不能使用客户端提交的openid、昵称、头像、email作为归属证据。第三方返回email即使verified也不得直接合并或自动新增研序邮件登录/恢复身份；绑定邮箱仍走AUTH-03验证。用户可手动选择是否导入昵称/头像，默认不覆盖已存在研序资料；若平台最低登录权限必然返回头像昵称，仅按必要用途短期处理，不宣称完全不接收。不得请求联系人/好友/作品/私有仓库；未来GitHub项目功能、日历等独立业务授权不复用登录授权。
## 4. OAuth绑定安全与状态
参考RFC9700：使用官方授权端点、严格注册回调URI、一次性高熵state绑定环境/provider/app配置版本/发起浏览器session或可信扫码handoff/target user/intent/purpose（LOGIN或LINK）、服务端code exchange；按支持情况采用PKCE S256、OIDC nonce，验证实际issuer/aud/signature/expiry及主体。不能用OAuth access token当ID token，纯OAuth调用官方身份接口重新验证。不同授权服务器防mix-up，缺可靠协议与防护的适配器不开放。扫码handoff不得让另一设备或旧回调替换当前绑定目标；状态过期、配置变化、会话撤销、用户切换、双侧验证不一致均拒绝。秘密与code/token不可进URL历史之外的日志/分析/LLM，回调尽快清理敏感参数；OAuth回调含参数是协议行为，不承诺浏览器从未接触code。
候选bind_intent PENDING/PROVIDER_VERIFIED/AWAIT_CONFIRM/COMMITTED/CANCELLED/EXPIRED/CONFLICT/FAILED/UNKNOWN，第三方授权状态与本地绑定状态独立；已提交但响应丢失查同一操作回执。Core同一事务核现有session、旧身份重新认证、第三方验证证明、目标版本、渠道开关、唯一身份键、每平台上限及一次性intent，原子提交；同身份同用户重复回执幂等，无第二条；异用户并发至多一人成功。已绑定本用户显示已绑定不新增，已绑定其他用户统一提示无法绑定此身份，不能透露另一用户资料或资产；不允许覆盖、自动迁移或先解绑对方。已有本平台另一身份时不直接覆盖，AUTH-07/08处理，期间原方式仍有效。绑定成功保留当前用户及轮换敏感会话安全状态，通知原有可信渠道和安全中心；通知失败不回滚或显示已送达。是否撤销其它会话仅异常/失窃策略AUTH-11/12决定，不擅自沿用AUTH-05改密的全退出。
## 5. 外部撤销与令牌留存
本地身份归属与平台授权有效性、渠道运维状态分离。收到可信撤销通知/核验确认失效→标记NEEDS_REAUTH或REVOKED、停止该身份新登录，保留原身份归属直到AUTH-07/17；无法可靠得知平台撤销时在下次登录验证，不宣称实时收到所有平台事件。临时网络错误、token自然过期、provider故障不等于身份丢失或解除绑定；标渠道不可用/待核，不清钱包数据。重新授权只有同一稳定身份且走合法登录或绑定验证才恢复；新身份不得替换旧主体。现有研序会话是否撤销取决于可信事件与会话来源/风险，确认失窃及时撤销，普通外部授权撤销的全面细则AUTH-07/11/12。若是最后方式引导AUTH-09，鼓励绑定备用但不强制普通注册。
默认仅保存必要稳定身份、可选脱敏展示/经同意资料、绑定/验证时间及状态，不保存长期访问令牌用于无关业务；Apple等明确需要令牌执行撤销或应用迁移的例外按官方要求最小范围加密存放、严格访问、期限/删除/轮换，禁止作为通用模型/Owner可读数据。真实资格、处理区域、协议/授权范围审查未完成，不一概宣称所有平台不保留任何token。应用/团队/客户端ID迁移必须验证官方迁移映射，不能直接改配置导致旧用户重复注册；无可信映射时保留旧关系、受控恢复，不以邮箱匹配迁移。
## 6. Owner与AI
O03查看本人授权范围内的脱敏绑定渠道、数量、状态、时间及安全事件；O22渠道配置、独立新绑定/注册/既有登录/撤销可用性策略、风险和适配验证；O19顺序/文案；O23最小scope、保留及撤销；O21故障与回调监测；O04工单。普通停新绑不应连带停既有登录；关闭既有登录前评估唯一渠道用户、可用替代与通知；紧急限制沿固定动作，恢复遵独审。后台不能任意给用户绑他人的微信、编辑稳定主体ID、转移账户或获取授权令牌；异常关系经AUTH-08/09受控工单，不允许AI执行。AI可以引导用户进入安全中心、解释错误、汇总脱敏渠道指标或草拟策略；不能接触密码、验证码、oauth code、token、原始主体或替用户同意授权。建议绑定/重新授权及必要安全操作免费，不扣AI Token。
## 7. 待Owner决定
Q1 绑定数量：每种第三方平台最多绑定一个账号，可同时绑定不同平台（推荐）/同一平台允许多个账号（需要明确显示、恢复与解绑规则）。
Q2 绑定流程：验证已有可信身份+新平台授权+本人最终确认（推荐）/在双侧验证后允许直接提交，不再单独确认（双侧认证不得省略）。
Q3 重复身份：阻止绑定，不自动转移或合并，引导AUTH-08受控处理（推荐）；若希望允许本人验证两账户后迁移，在AUTH-08专项研究，不在此批准直接迁移。
Q4 资料同步：默认保留研序昵称头像，用户可手动选择导入（推荐）/仅绑定身份，不提供资料导入。
Q5 第三方授权失效：保留绑定归属、限制该渠道、提示重新授权/恢复，不删除资产（推荐）；具体既有会话和彻底解绑在AUTH-07/11讨论。
Q6 Owner控制：配置启用、绑定与展示策略，查看脱敏状态；只可发起受控安全工单，不可代绑/改外部身份（推荐）/进一步限制后台只读用户绑定情况，渠道配置仍在O22。
Q7 费用：正常绑定、重新授权与必要安全操作全部免费，不扣Token（推荐）/另行制定（不得阻断必要安全控制）。
Microsoft个人/组织租户策略及Passkey多凭据管理不是本轮已决；分别在AUTH-19和AUTH-13等登记后续问题。
## 8. 缺口和验收 NOT_RUN
需要唯一身份关系、平台命名空间与版本、绑/登录意图区分、短时重新认证证明、授权和本地状态、回调处理及幂等回执、通知和审计、令牌安全策略、适配器启用门，后续S7统一，不创建第二user或账本。测试：同一平台重复绑定；一个主体两账户并发；跨会话/跨provider/跨环境回调；LOGIN回调不能写LINK；会话撤销/切账号/过期；取消授权；用户拒绝最终确认；不同主体同邮箱；Apple隐私邮箱和迁移；GitHub改名；Microsoft租户差异；微信unionid缺失；第三方无email/昵称；回调丢失；已有同平台另一身份；外部撤销和故障区别；原学习/会员/Token不变；后台不代绑；拒绝过宽scope；资料导入不覆盖默认；暂停注册仍可合法绑定；停渠道及最后方式保护；移动扫码、可访问性及真实供应商成功率。均未运行。
## 9. 官方研究依据（2026-12-01）
- https://www.rfc-editor.org/rfc/rfc9700.html OAuth安全BCP；https://www.rfc-editor.org/rfc/rfc9207.html issuer识别。
- https://developers.google.com/identity/gsi/web/guides/verify-google-id-token Google sub及后端核验。
- https://learn.microsoft.com/en-us/entra/identity-platform/id-token-claims-reference Microsoft sub/oid/tid。
- https://developer.apple.com/documentation/signinwithapple/transferring-your-apps-and-users-to-another-team Apple团队迁移；https://developer.apple.com/documentation/technotes/tn3194-handling-account-deletions-and-revoking-tokens-for-sign-in-with-apple Apple令牌撤销/保留要求。
- https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps 及 https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/best-practices-for-creating-an-oauth-app GitHub身份验证。
- https://developer.open-douyin.com/docs/resource/zh-CN/dop/ability/user-authorization/solution 抖音openid；https://developer.open-douyin.com/docs/resource/zh-CN/dop/develop/openapi/account-permission/refresh-access-token 授权撤销。
微信、QQ、微博沿AUTH-01待核，未重新确认实际资质/字段；所有渠道尚无真实接入及安全测试。仅候选设计。

## R2 Owner签核（2026-12-01）
1. 每种平台最多绑定一个账号，可以同时绑定不同平台。
2. 验证已有可信身份＋新平台授权＋本人最终确认。
3. 第三方身份已经属于其他研序账户时阻止绑定，不自动转移或合并，进入AUTH-08账户处理流程。
4. 默认保留研序资料，用户可手动选择导入。
5. 保留失效授权的原绑定归属，限制该渠道并提示重新授权或找回，不删除资产。
6. Owner可配置渠道及绑定策略、查看脱敏状态和处理安全工单，不可代绑或修改外部身份。
7. 绑定、重新授权及必要安全操作全部免费，不扣Token。
补充意见：无。覆盖R1待决项；实际渠道接入、认证时间窗、Microsoft租户策略及现有会话撤销细节仍待核。APPROVED_PRODUCT_RULES，验收NOT_RUN。

## R4 跨功能裁决生效补充（2026-12-01）
依据 ACCOUNT-01-signoff-readiness.md §5明确用户裁决：A2：明确事前告知后，未绑定主体的短时一次性确认回执仅可由Core显式派生注册/绑定意图；绑定必须另核已有账户归属，必要时新身份重验。A3：Microsoft首期个人账户；组织租户后续专项，外部稳定主体及应用迁移独立核验。
此前其他已批准R2规则继续有效；实际验收NOT_RUN，ACCOUNT-01整体待签核。
