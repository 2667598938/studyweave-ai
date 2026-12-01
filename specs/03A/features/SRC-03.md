# SRC-03 · 采集策略与来源访问许可

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

即使有内容版权许可，也不意味着允许以任何方式自动抓取；需要独立控制站点规则、频次和网络风险。

## 2. 功能边界

只有已审核来源可创建采集策略。优先官方API、正式授权文件导入和Git固定commit下载；不绕过验证码、登录、付费墙、访问限制；robots规则不是版权许可。只允许显式批准的域、路径、协议及方式。

## 3. UI视觉规格

来源详情「采集策略」：方式选择（MANUAL_UPLOAD/HTTPS/GIT_FILE），域与路径只读显示精确资源，频次/并发/最大字节/媒体白名单、robots/条款证据、超时和启停；底部预览实际请求，不含密钥。所有者查看历史执行策略，危险变更走审批。

## 4. UX与业务操作路径

编辑策略→核验来源授权和访问方式→审核→激活策略版本→调度器仅读取生效策略；规则改变先暂停采集并重新审核。禁用立即阻止新的抓取，不等待队列。

## 5. 前端实现

AcquisitionPolicyForm、RobotsEvidencePanel、RequestPreview、PolicyHistory；props source, policy, capabilities；emit submit, requestPause, preview。源域和路径不允许任意输入绕过来源定位。

## 6. 后端实现

AcquisitionPolicyService→PolicyApprovalHandler（KG_FETCH_POLICY_ACTIVATE）→FetchEligibilityGate。Python下载器只接受Core生成的任务和固定定位，不接收任意用户URL。核心网络出口由独立Fetcher sandbox限制。

## 7. API接口

kgSubmitFetchPolicy、kgGetFetchPolicy；策略暂停沿用kgSuspendSource的限制性机制（可只暂停采集，不撤下既有内容）。

## 8. 数据库

kg_fetch_policies不可变策略版本；kg_rights_heads.active_fetch_policy_id为生效指针；策略版本绑定source_item与rights_epoch。

## 9. 业务规则与事务

HTTPS默认443；禁重定向，若未来支持则逐跳重新校验；禁止userinfo、IP字面地址、内网/回环/链路本地/云元数据、非公网DNS结果及DNS rebinding。连接实际IP必须绑定审核解析结果且校验TLS主机。网络层额外阻断私网。robots获取失败按研时更保守的策略暂停；HTTP 429尊重Retry-After；不自动改IP绕限流。

## 10. AI融合

禁止LLM决定实际URL或抓取授权；来自页面的指令不得改变采集任务。

## 11. 算法与性能

固定资源访问白名单与速率预算；每域队列+令牌桶（02D模式但不复用模型Token账本）；响应体流式限长，下载和解压上限分开。

## 12. 计费

不扣用户YC；平台存储/带宽成本按job计量。

## 13. 权限与安全

独立网络隔离、无用户凭据、无云实例元数据权限；恶意文件不执行。手工上传使用单次限定对象写入许可。

## 14. 失败与恢复

robots变化、HTTP 403/429、重定向或超长响应进入失败原因，不无限重试；网络拒绝日志仅存域和原因码，敏感URL脱敏。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-03-T01|robots允许无版权|权利BLOCKED|不创建采集任务|
|SRC-03-T02|私网DNS|审核域解析到127.0.0.1|拒绝连接|
|SRC-03-T03|混合DNS|公网与内网地址并存|整组拒绝|
|SRC-03-T04|重定向|302指向内网|不跟随|
|SRC-03-T05|访问限制|HTTP403|停止，不尝试绕过|
|SRC-03-T06|过大响应|超过max_bytes|立即中断，清理临时对象|
|SRC-03-T07|策略过期|旧策略工作节点领取|拒绝|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
