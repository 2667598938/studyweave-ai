# 跨规范核对与处置
以下为规范差异/候选工程缺口，不是生产事故，未修复代码。
|ID|证据与差异|推荐处置|状态|
|---|---|---|---|
|A01|PAY09/O12旧费用等式无F；BILL10后续已签|保留历史，候选新版显式F，迟到证据不再扣|PRODUCT_CLARIFIED; S7_OPEN|
|A02|O18旧读取只有reserved|He/Hr分列，未知不等0|ENGINEERING_OPEN|
|A03|PAY09登记旧R2 grant缺互斥lot与scope|当前叶清单和历史父lot分离|ENGINEERING_OPEN|
|A04|PAY09登记R2按到期锁与02C按ID锁不一致|业务FEFO与物理稳定锁独立，S7锁图|ENGINEERING_OPEN|
|A05|MEM08登记旧D15版本参与幂等键|稳定义务，版本仅证据|ENGINEERING_OPEN|
|A06|BILL08旧RELEASED无法表达责任免除且执行未知|新增用户费用终态独立轴；全入口与灾备未验禁用|DEPENDENCY_BLOCKED|
|A07|BILL08 REC01未区分恢复付费谱系|RESTORATIVE继承原份额，禁止双本金|DEPENDENCY_BLOCKED|
|A08|PAY09旧预选优惠与MEM15实际最低合法价冲突|冻结可比集合及保证资源，无法保证阻组合|ENGINEERING_OPEN|
|A09|旧O18冻结动作易误解为E|矩阵明示A；既有P0权威限制不扩权限|PRODUCT_CLARIFIED|
|A10|O12旧公式/用户扣0可能掩盖成本未知|BILL10证据轴分离；成本继续对账|PRODUCT_CLARIFIED|
|A11|历史BILL签核文件仍标PAY14待审|ACCOUNT03/04最终签核及独立PAY14签核优先；不关闭财税门|PRODUCT_CLARIFIED|
|A12|O18单一available可能被解释为任务适用|账面A/有效A/合格路径容量分离|ENGINEERING_OPEN|
|A13|会员提额与欠发/余额混算|目标承诺差额，原欠发与增益键独立|PRODUCT_CLARIFIED|
|A14|工作AI零扣或活动零价被解释为不限资源|预算/资格/考试/隐私硬门继续有效|PRODUCT_CLARIFIED|
