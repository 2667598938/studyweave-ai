# P10 邮件适配
A1只准本地合成adapter和测试域（如example.invalid），网络无真实SMTP/HTTP；adapter接口固定prepare、claim/send、query evidence、normalize receipt，结果带provider account/service/version、attempt key、evidence status、cost unit、可核时间；禁止动态任意URL。模板版本及语言受控，仅必要变量，码不进普通日志；加密短TTL专用payload可在允许时发给合成sink，测试读取入口不能在生产构建/配置激活。真实provider、域名、SPF/DKIM/DMARC、合同、处理地域、主备、秘密存储、预算及退信投诉另验，未知资格禁用；确定未发才按批准新挑战切换；托管码验证只能原供应商。ACCEPTED≠DELIVERED≠READ≠VERIFIED；timeout保持可能已发，查询原请求，禁止盲重试。独立成本真实原币，免费认证不扣YC。A0不实现业务adapter，A1待授权。
状态：CANDIDATE_PENDING_OWNER_A1；输入基线R3及G0报告；不是实际实现/验收/生产准入。
