# P13-01 商业工程准备输入与恢复边界
2026-12-04。P12已核验，P13-01恢复后完成原合同源锁与验收追踪；不实施业务、不真实交易、不启动Muse。原任务池不改实施授权。
## 输入定位
ACCOUNT02/03/04整体签核分别为e4c5cead156e73ec83c93ba9ac6f4dc833a5129d、653c8ccdc569a93d1c34431d307059a70c8aa0ec、de76c53a0680c3306412152f90831c2e0bcd0184；路径engineering-spec/product-freeze/reviews/ACCOUNT-0{2,3,4}-final-signoff.md。ACCOUNT04原LOCAL_ONLY为历史状态；实际文件已可读于本授权分支，不据此推断原main已修改。PAY14后签及BILL10 R2覆盖历史未决候选，保持真实阻断。
- [MEM 16合同](P13-01-MEM-CONTRACT-SOURCE-LOCK.csv) 88d7abadef8f00da3384ddde733c4b571d3487d5。
- [PAY01–09](P13-01-PAY-01-09-CONTRACT-SOURCE-LOCK.csv) b6b6a0d14188f1e896c153a4f1e18036527c043f；[PAY10–18](P13-01-PAY-10-18-CONTRACT-SOURCE-LOCK.csv) 83ee2dfd961ff0aa9938b439ee5c575fa62c368d。
- [BILL01–10合同及签核](P13-01-BILL-CONTRACT-SOURCE-LOCK.csv) 4e5941bbfeaf2a8f9b578d84464ca610426b4140。上一批调用上限后续接；纠正BILL08签核blob录入错误，实际原件e73ad31d4b0031db1f3b383d71bfcf5e56f2549a，修复提交78612ec2904b1bba50ead4d9793c2c6c76c6bfc0。
- [MEM352](P13-01-MEM-ACCEPTANCE-TRACE.csv) 7ce743a16b01ec1472795e663c4319123a691e5f；[PAY352](P13-01-PAY-01-09-ACCEPTANCE-TRACE.csv) ecdf2b771b7485f7061ed0eae44f70eef3aadd41；[PAY496](P13-01-PAY-10-18-ACCEPTANCE-TRACE.csv) 2506b7f8b052b72c27461bc6f86f4163c9da199f；[BILL502](P13-01-BILL-ACCEPTANCE-TRACE.csv) e55077b8617af804300c13835f969d307b87d2a6。共1702原记录，原专题内ID唯一、列宽检查、原行及字段保留，实际全NOT_RUN，非1702个独立测试。
- [305支持行](P13-01-AUDIT-GATE-AND-ENTITLEMENT-TRACE.csv) 97d80d05c7b9d543422eacd86909a9a8fc970e9c：38/48/48/40审计与叠加、12发布门、12旅程、43权益、22生命周期、42活动原语，存在同一48项重复追溯。
- OWNER16/17/18原合同分别2214978810fc6a888e499da77a772e4f7ca9a7b1、520219e583c29968ac1f4d2002b4cc0419c7a945、f546a6fedc4609f3ef523922146db821bd3f03e2，签核分别9c0fef0c66a8a3545ade60c1fc92413bbed240f2、e249851f296875c1d0a94a37fda3218c3a9236ca、af1e579af4e4187205aa7ce551a9826ac901ad97；路径research-archive/product-mainline/OWNER-{16,17,18}-R1/{original/01-product-contract.md,owner-signoff.md}。Owner原验收仍在P15全域追踪，禁止重复计算为学生验收。
## 切片
P13-02会员商品合同日历与活动；P13-03订单支付/退款/财务及风控；P13-04唯一账本、计费及永久免扣；P13-05五层对账、账单救济、发布与验收交接。实际S7/BILL/PAY、原34门、A1 BLOCKED保留。原42活动原语仅候选，O02 Q7不开放。价格、费率、权益及法律不新增决策。
