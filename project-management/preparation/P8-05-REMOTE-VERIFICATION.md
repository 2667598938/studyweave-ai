# P8-05 · 原验收执行候选回读核验与剩余门禁
日期：2026-12-04。核验范围仅工程准备文件，不是软件测试。
原候选提交 09d69acd0564ee6715cf658900e41e6a21d842db，文件 P8-05-ACCEPTANCE-EXECUTION-ROUTING.csv，实际远端blob a4f461c39beaf502021662310fb4bf3410caae8f。
实际使用CSV引号解析和原行比对：303条记录，303个唯一ID，每条15列、原路径及blob匹配、原CSV记录逐字相等、actual全NOT_RUN、候选夹具/操作/步骤/预期/证据字段非空。对结构合规原行逐项比对expected。原CSV列宽异常 0 条（无）；异常行保留原文，拆分语义需人工确认，不可认定逐例冻结。
- engineering-spec/product-freeze/reviews/PLAN-01-R2-acceptance.csv：48条，blob 56bdcc15296065256b01d274b8ec5e09f4f1d7ba，列宽异常0。
- engineering-spec/product-freeze/reviews/PLAN-02-acceptance.csv：48条，blob ab5de3f6c5195321e0365ecaa1fca52b68210362，列宽异常0。
- engineering-spec/product-freeze/reviews/PLAN-03-acceptance.csv：63条，blob e8349db41c37d0bce6ef3efee01f5ff36951a064，列宽异常0。
- engineering-spec/product-freeze/reviews/PLAN-04-acceptance.csv：72条，blob 8485077a473faba6887fd921497575fb50afbe27，列宽异常0。
- engineering-spec/product-freeze/reviews/PLAN-05-acceptance.csv：72条，blob 62ebb4f88b0468fe1c7251ff2454ceaaf5b7c852，列宽异常0。
路由分类 {"RUNTIME_CANDIDATE":292,"GOVERNANCE_OR_REFERENCE_REVIEW":11}，分类为候选，不是原始产品签核或实际运行结果。不能以分组夹具替代各例具体输入、独立断言及真实证据；原303例均NOT_RUN。PLAN06另12个正文场景候选，不纳入303原ID。
PLAN03原文固定blob ff15ef9a14fb188993ede1a7f1cf2b4fc5dc044d（此前实际读取），可行性/未知、独立容量校验、唯一发生项及确认语义延续；PLAN01字段、PLAN02证据状态已读。尚需完整接口Schema合并、实际DDL、考试/通知/内容源资格、跨域锁图与消费者验证；不能关闭S7/LEARN-CROSS/OWNER-CROSS门。
P8-05仅候选路由与静态对账完成，下一P8-06汇总学习工作台可交接候选与开放阻断，并登记后续学科学习域的输入核验；不把P8当冻结合同，不修改实施队列，A0原许可及A1 BLOCKED保持。
