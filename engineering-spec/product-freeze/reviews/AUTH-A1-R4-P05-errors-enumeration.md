# P05 错误码与防枚举
错误体code/message/request_id；可选trace_id及受控details，禁止secret、原码、内部identity、未核账户存在性。匿名issue对语法合法且策略可受理输入统一202 ACCEPTED，不承诺投递；未知渠道/资格采用统一不可用，不按账户存在性分支；格式错误400；验证码过期/错误/重放/跨用途对未核主体统一AUTH_PROOF_INVALID（401），内部原因分别审计；限流429 THROTTLED Retry-After不得泄漏账户存在；幂等异载荷/当前版本变化409 REQUEST_CONFLICT；已核真实身份缺当前资格403 ADDITIONAL_AUTH_REQUIRED/REGISTRATION_UNAVAILABLE（不展示其他user）；权威不可用503 AUTH_UNAVAILABLE；错误未知查询原receipt。Cookie丢失重认证；不得靠固定sleep声称防枚举，实际测响应体/状态/时延分布及渠道侧泄漏，禁止统一假投递。状态码映射OpenAPI候选中；所有错误路径不绕过失败计数提交。
状态：CANDIDATE_PENDING_OWNER_A1；输入基线R3及G0报告；不是实际实现/验收/生产准入。
