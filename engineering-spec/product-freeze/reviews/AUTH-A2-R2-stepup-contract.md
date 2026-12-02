# AUTH-A2-3 R2 近期认证最小工程合同（候选，不授权）
基线 d8dd03b5e69b848743f01923ca5deabeeeca6d7d；沿用AUTH-A2-R1-engineering-scope.md。AUTH11已有5分钟近期认证、普通会话10个、远程撤销要求现行MFA。A2不引入第二身份权威，不把EMAIL_LOW冒充MFA。NIST SP800-63B-4不允许邮箱作为带外认证器；这是外部安全参照，不声称产品符合NIST AAL。已批准低强度邮箱路径仍按历史产品门禁；高危能力必须独立因素。
## 目的与证据
近期认证是指定操作的短期凭据，不是给整个session永久提权。目的由服务端从已登记操作枚举选择，目标由Core当前版本生成，前端只提交候选动作。intent绑定environment、user_id、session_id、identity_generation、authz_epoch、purpose、target_kind/ref/version、canonical_action_digest、policy_ref、required_strength、expires_at和版本；proof绑定全部上述内容及真实factor evidence、verified_at、digest、state。候选有效期不超过5分钟，且不超过当前会话/意图/因素证据期限；以服务端UTC为准，等于到期时拒绝。每次真实成功只能产生一个指定用途proof；一次消费与业务写在同事务；取消、失败、撤销、版本变化或当前策略提高均不得放行。失败的计数和非秘密回执独立持久化；提交未知先查原键。明文凭据不落库、不进事件、AI或日志；不可持久化于浏览器存储。
## 最小实施范围（未来批准后）
只允许当前已支持且实际满足required_strength的因素；未具备适配器、MFA或独立因素则显示ADDITIONAL_AUTH_REQUIRED/不可用。邮箱重复核验只能满足已批准的低强度路径；不得为远程撤销、换绑、高风险恢复或Owner高危操作发合格proof。普通密码设置所需强度若当前策略无法满足则A2-1保持阻断，不绕过依赖；需独立审定最低因素引入顺序，不改历史批准政策。会话列表仅本人及环境、脱敏设备及时间；当前退出复用A1，远程撤销在MFA未验前禁用。设备类型不等于可信设备。
## 交互
敏感操作前展示操作名称、真实目标及影响；弹窗选择当前允许方式，不展示不可用渠道为可执行。处理成功后用真实权威回执，过期/目标变化重新确认，取消不执行。不要因其他标签页成功而自动继续当前操作。Owner与AI不得代认证、代提交proof或读取凭据；独立Owner主体另审。
## API及状态
候选POST /auth/step-up/intents, POST /auth/step-up/intents/<built-in function id>/verify, DELETE /auth/step-up/intents/<built-in function id>（取消语义候选，合并前核历史路径）, GET /auth/sessions（本人列表），POST /auth/sessions/<built-in function id>/revoke（依赖MFA门）。消费不是通用独立HTTP接口，由真实业务命令原子执行。意图 OPEN→VERIFIED/CANCELLED/EXPIRED/INVALIDATED；证明 OPEN→CONSUMED/EXPIRED/INVALIDATED；proof的签发、消费分别有原幂等权威；成功回执重放不重复签发。真实错误码及API合并另审。禁止预先开启生产端点。
