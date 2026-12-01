# ACCOUNT-01 R4 注册、登录与账户身份（待整体签核；保留R1–R3历史）
基线 27da46d49026a2a4fdb841adc5ef37e05654e0f3；核S1 ACCOUNT-01、S2 U01/U02、R2 OpenAPI auth/register/login/refresh/logout/recovery/confirm。原稿未明确第三方渠道、绑定、找回策略。用户要求从登录界面开始并考虑微信/QQ/手机号/各种邮箱/抖音，尚未决定启用哪些。
## 渠道及证据（2026-12-01）
邮箱验证码/邮箱密码：QQ邮箱、163/126、Outlook、Gmail及自有域均是标准邮箱地址，不需每家OAuth；发送服务、域名SPF/DKIM/DMARC、投递实测、限流。手机号短信/手机号密码（后者需已设密码）：实名报备、签名模板、供应商资质与预算；阿里云普通国内短信目前企业资质要求严格，个人可考察短信认证产品，实际资格未验证。微信网站扫码：微信开放平台网站应用审核和回调配置；官方正文此次无法读取，参照腾讯云开发者社区/接入文档，具体主体条件待控制台核。QQ：QQ互联网站应用及审核，官网无可读正文，接入文档为辅助证据，个人资格未确认。抖音：官方确认网站OAuth扫码，应用审核及回调配置。Google：Google Identity Services、OAuth client及服务端token验证，面向国内用户可达性实测。Apple：官方要求Services ID关联已启用Apple登录的primary App ID，网站首期不建议强制。其他微博/GitHub/Microsoft等是可选未来适配，不宣称已核。
来源：
- https://developer.open-douyin.com/docs/resource/zh-CN/dop/develop/sdk/web-app/web/permission/
- https://help.aliyun.com/zh/sms/user-guide/usage-notes
- https://help.aliyun.com/zh/sms/product-overview/selection-guide-for-short-message-service-and-sms-verification-service
- https://open.weixin.qq.com/ （入口）；https://developer.cloud.tencent.com/article/2182487 （辅助）
- https://connect.qq.com/ （入口）；https://docs.authing.cn/v2/guides/connections/social/qq/ （辅助）
- https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid
- https://developer.apple.com/help/account/capabilities/configure-sign-in-with-apple-for-the-web
## 方案
建议统一user_id，不同 verified phone/email/provider issuer+app namespace+subject 作为登录身份绑定，昵称/头像/相似邮箱不能自动合并。首次验证后提示创建新账号或登录现有账号绑定（防重复；绑定须当前会话与新增渠道验证、敏感操作再认证）。不要求每个社交账号天然返回手机号；最少授权，不读取联系人/作品。已绑定渠道直接进入原账号；关闭新注册与关闭既有登录分离，渠道停用前提供安全替代和恢复。找回经已验证渠道或受控人工流程，不允许客服仅凭昵称改绑定；禁止解除最后一个可用恢复/登录方式。手机号回收、失去邮箱/第三方账号、误绑定、重复账号均需专项后续评审，不自动合并资产。登录/注册/找回可统一页面切换，验证码登录可合并注册但首次明确创建及同意条款；密码登录作为可选路径。桌面扫码、手机适配、显式失败和重试；未获准渠道不显示可用按钮。学生与Owner身份验证分离，Owner仅预授予角色并强制MFA/fresh auth，不开放Owner自助注册。认证无需AI Token；验证码实际发送成本单独计量，防滥用不向学生钱包扣费（候选）。AI不读密码/验证码/secret。
## 实现和后台
Java Core统一身份及session；注册provider adapter，OAuth state/防CSRF、支持时PKCE及nonce、固定回调、服务端code交换并验证issuer/audience/subject；不信任客户端身份。密码Argon2id等成熟哈希，验证码短期一次性/次数限制/发送冷却，通用错误防枚举；会话HttpOnly/Secure/SameSite等适配、撤销、设备列表、安全通知。O22/O23为渠道/安全/隐私责任；O19仅布局与文案，O03账号治理；凭据只写不回显，发布/灰度/禁用有审计，AI只查询聚合或草拟策略。没有实际适配器、商户认证或发送实测。
## 当前仅询问渠道范围（下一轮逐项讨论）
建议完整设计邮箱、手机号、微信、QQ、抖音；首期邮箱为可独立上线基础，短信及社交按资质/实际集成通过后启用；Google/Apple等待用户决定。询问用户是否同意五类纳入，是否再加Google/Microsoft/Apple/GitHub或其他。随后逐项确认密码/验证码、是否强制绑定手机号、注册和绑定、恢复、设备/安全、Owner控制及界面，不在本次提前替用户冻结。状态DISCUSSING。验收候选：各渠道成功/取消/失败、同账号多入口、重复身份拒绝、最后登录方式保护、provider不可用、Owner MFA、验证码限流，均NOT_RUN。

## R2 决策更新（2026-12-01）
用户明确批准13种登录渠道范围，见 [AUTH-01](AUTH-01.md) 及 [渠道清单](ACCOUNT-01-channels.csv)。覆盖先前“五类建议、其他待选”的旧段落，不等于批准接入批次及其他产品规则。[AUTH-02注册草案](AUTH-02.md) 当前待讨论；[20项子功能登记](ACCOUNT-01-subfeatures.csv)。ACCOUNT-01总体仍DISCUSSING，PLAN-01继续暂缓。

## AUTH-02 签核与AUTH-03评审
[AUTH-02 R2](AUTH-02.md) 六项产品决定已批准，进入 [AUTH-03 邮箱验证码](AUTH-03.md)。13种渠道范围不变，默认公开注册/不强制双绑/Passkey后加/默认不赠送Token；实际认证、发送及注册未实现。

## AUTH-03签核与AUTH-04评审
[AUTH-03 R2](AUTH-03.md) 六项产品规则获准（6位、5min/60s/5次、合法邮箱与风险限制、多供应商、用户免费、Owner受控中英模板）；进入[AUTH-04短信](AUTH-04.md)。短信规则另行审批，未实际接入。

## AUTH-04签核与AUTH-05评审
[AUTH-04 R2](AUTH-04.md) 七项规则明确批准，首期+86、免费短信、PNVS优先验证；进入 [AUTH-05 密码设置与修改](AUTH-05.md)，Owner协助重置为候选，用户本人设置密码，恢复细节待AUTH-09。未开发。

## AUTH-05签核与AUTH-06评审
[AUTH-05 R2](AUTH-05.md) 七项产品规则已批准；[AUTH-06 第三方账户绑定](AUTH-06.md) 待决。渠道矩阵复核为4个邮箱/手机入口+8个第三方授权+1个Passkey，共13；此前口头称七种第三方为计数错误，不修改批准范围。未开发。

## AUTH-06签核与AUTH-07评审
[AUTH-06 R2](AUTH-06.md) 七项正式产品决定已确认；[AUTH-07 第三方账户解绑](AUTH-07.md) 待决。最后登录方式保护与本人撤回分离，本地解绑和平台撤销分别记录，换绑、会话、历史关联处理为候选。未开发。

## AUTH-07签核与AUTH-08评审
[AUTH-07 R2](AUTH-07.md) 七项产品决定已批准；进入 [AUTH-08 重复账户处理](AUTH-08.md)。首期空账号受控纠错、复杂资产处理范围、历史主体释放、双侧认证和独审均为待决候选；不自动合并或转移资产，未开发。

## AUTH-08签核与AUTH-09评审
[AUTH-08 R2](AUTH-08.md) 八项已批准：空账号受控归并、有资产保留及客服、历史身份受控释放、高风险身份转移独审及24h冷静期，必要处理免费。进入[AUTH-09 忘记密码与找回账户](AUTH-09.md)，恢复码、人工核验及高风险恢复时间为待决，不自动扩大AUTH-08的批准范围。未开发。

## AUTH-09签核与AUTH-10评审
[AUTH-09 R2](AUTH-09.md) 八项已签核：可信自助、10枚恢复码、高风险独审及至少24h冷静期、恢复后24h敏感动作追加核验、全部旧会话撤销、必要操作免费。进入[AUTH-10 更换手机号及邮箱](AUTH-10.md)。普通原子换绑、历史释放、二次号码专项接入及会话策略为待决候选；真实运营商接入及独审资格未证实。未开发。

## AUTH-10签核与AUTH-11评审
[AUTH-10 R2](AUTH-10.md) 八项产品规则获准；正常原子换绑、旧渠道丢失高风险恢复、历史冲突与二次号码受理、部分/全部会话撤销、必要操作免费。进入[AUTH-11 设备与登录会话管理](AUTH-11.md)。会话上限、时限、风险记忆、Web BFF、跨域撤销、任务连续性及Owner权限为候选，不重复投票改变AUTH-05/07/08/09/10已批准规则。未开发。

## AUTH-11签核与AUTH-12评审
[AUTH-11 R2](AUTH-11.md) 九项产品规则获准：10有效会话、普通/持久/MFA时限、设备记忆、远程退出、Web BFF及权威撤销、通知及历史、任务连续性、Owner治理和免费安全操作。进入[AUTH-12 异常登录及风险验证](AUTH-12.md)。五级风险、可解释硬门、网络误判防护、累计限流、通信预算及策略发布为候选；真实风险信号、阈值及验收未验证。未开发。

## AUTH-12签核与AUTH-13评审
[AUTH-12 R2](AUTH-12.md) 九项风险规则获准。进入[AUTH-13 双重身份认证](AUTH-13.md)，TOTP、Passkey、普通二次验证与合格MFA区分、统一13入口、认证器更换、恢复、会话及Owner抗钓鱼上线门均为候选；AUTH-02/09/11/12已签核规则不重投。未开发。

## AUTH-13签核与AUTH-14评审
[AUTH-13 R2](AUTH-13.md) 九项产品规则获准：普通可选保护、Owner强认证、TOTP/Passkey、统一登录策略、恢复、会话及治理。进入[AUTH-14 游客体验](AUTH-14.md)。公开内容、临时工作区、真实微课闭环、有限本地AI运营优惠（计量免扣且无正式钱包）、显式数据承接、预算及隐私为候选；D14/15/16/17及AUTH-02默认不赠送正式Token不变。实际合规、成本及验收未验证，未开发。

## AUTH-14签核与AUTH-15评审
[AUTH-14 R2](AUTH-14.md) 九项规则获准。进入[AUTH-15 邀请码与注册限制](AUTH-15.md)，默认公开、邀请制/暂停、准入原子核销、独立归因、容量限制、默认关闭奖励及Owner治理为候选；AUTH-02默认不赠Token、AUTH-14游客权限及D14–17不变。实际发行、奖励和开发均未执行。

## AUTH-15签核与AUTH-16评审
[AUTH-15 R2](AUTH-15.md) 九项规则获准。进入[AUTH-16 用户协议及隐私授权](AUTH-16.md)。分目的合法依据、不可变协议回执、最小上下文/出站授权、记忆及训练、隐私权利、分类保留、年龄与实名上线门、O23治理为候选；复用S5/P11/03G/02B契约，不改变前序游客及注册规则，法律适用与真实合规尚未核定，未开发。

## AUTH-16签核与AUTH-17评审
[AUTH-16 R2](AUTH-16.md) 十项规则获准。进入[AUTH-17 账户注销](AUTH-17.md)。默认立即生效/自选预约、账户停止服务与财务善后并行、全域撤销和清理、社交关系及历史身份释放、限用途售后与Owner治理为候选；AUTH-08/11/16、D15及02C守恒不变，真实退款和法律适用仍待审，未开发。

## AUTH-17签核与AUTH-18评审
[AUTH-17 R2](AUTH-17.md) 十项规则获准。进入[AUTH-18 Owner独立安全登录](AUTH-18.md)，管理域与主体隔离、硬件主备钥、单Owner有界日常运营、真实独审、同步应急止损、恢复与交接为候选；02F硬门不变，具体白名单及独立人员待验证，未开发。

## AUTH-18签核与AUTH-19评审
[AUTH-18 R2](AUTH-18.md) 十项规则获准，用户补充未来员工及客服；单Owner仅为初期组织配置，后续独立STAFF身份、岗位工作台、组织生命周期专项评审。进入[AUTH-19 后台登录渠道配置](AUTH-19.md)，13渠道统一控制、资格/发布/健康分离、秘密及主备、唯一登录保护、员工岗位权限与02F/S5发布为候选；真实供应商资质及测试未验证，未开发。

## AUTH-19签核与AUTH-20评审
[AUTH-19 R2](AUTH-19.md) 十项规则获准。进入[AUTH-20 登录记录与认证成本统计](AUTH-20.md)，用户30天安全视图、统一事件及指标字典、通信原币成本、预算预占与安全预留、真实账单对账、员工分权及AI治理为候选。20项子功能均已有研究规范；AUTH-20待签核、AUTH-01详细方案仍候选，ACCOUNT-01须整体一致性审计及独立产品签核，未开发。

## R3 整体一致性审计与签核准备（2026-12-01）
AUTH-20 R2十项规则已批准；AUTH-02–20完整子功能产品规则19/20，AUTH-01十三渠道范围已批准、详细R3待决。统一基线为[ACCOUNT-01-unified-baseline.md](ACCOUNT-01-unified-baseline.md)，审计登记[33项发现](ACCOUNT-01-audit-findings.csv)、[43条验收追溯](ACCOUNT-01-acceptance-trace.csv)、[员工组织治理依赖](ACCOUNT-01-organization-dependencies.md)及[整体签核准备与待裁决](ACCOUNT-01-signoff-readiness.md)。待A1–A6、B1–B7裁决后复审并另行整体签核；历史候选保留但不得覆盖已批准规则。所有实际验收NOT_RUN，真实供应商、法律、财务、工程迁移及组织资格仍未验证。不直接开发，S7/高保真暂停，功能族仍0/67。

## R4 最终产品复审与签核候选（2026-12-01）
A1–A6/B1–B7十三项具体决策已明确批准，补充无。AUTH-01 R4及AUTH-02–20规则签核20/20。统一基线R4、33项审计逐条处置、43条验收追溯（均NOT_RUN）、员工依赖范围均已同步。详 [R4最终签核候选](ACCOUNT-01-final-signoff.md) 与 [明确裁决记录](ACCOUNT-01-signoff-readiness.md)。当前READY_FOR_OWNER_SIGNOFF仅表示产品候选准备完成；S1仍DISCUSSING，0/67，不等整体批准。工程/合规/供应商/独审/财务/组织依赖继续开放，未开发；S7与高保真暂停。下一步必须由Owner明确批准R4-FINAL-CANDIDATE方可登记整体APPROVED。

## R4整体产品签核生效（2026-12-01）
Owner明确批准R4-FINAL-CANDIDATE，补充意见无；详[独立签核记录](ACCOUNT-01-final-signoff.md#7-独立整体签核记录2026-12-01)，提交2b72defd5d0d18b6e5f37eff623a84ec1a467f5f。S1-ACCOUNT-01 APPROVED，功能族1/67；所有工程及上线阻断、33项审计处置、43条NOT_RUN维持，未授权业务开发。后续进入S1-ACCOUNT-02会员与权益（U21）。前述待签核状态均为历史。
