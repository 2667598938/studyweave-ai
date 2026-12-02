# P06 A1 OpenAPI候选
本轮提供独立OpenAPI 3.1片段 /api/v1（网关同源实际base待A0），9项操作：bootstrap、challenge issue/verify、register、login、replacement、session、logout、receipt。R3 8项历史保留，新加bootstrap，不重复业务handler；原6条R2路径映射显式替代/禁用，未部署客户端不假兼容，正式网关合并仍需S7-B01解析及安全覆盖。CookieAuth、BrowserBinding、CSRF（bootstrap同源GET、后续副作用双绑定）及服务器Origin规则；schema不替代安全门。JSON整数版本用严格U64十进制字符串+服务端范围；OTP为字符串保前导零；不能传user_id/env/role作为授权。register续接proof为独立LOGIN_CONTINUATION，不能把已消费REGISTER_OFFER重复登录。OpenAPI仅静态结构及本地ref检查，未运行真实HTTP服务/lint外部工具。
状态：CANDIDATE_PENDING_OWNER_A1；输入基线R3及G0报告；不是实际实现/验收/生产准入。
