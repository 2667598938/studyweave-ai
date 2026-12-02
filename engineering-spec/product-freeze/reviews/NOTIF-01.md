# NOTIF-01 R1 站内通知中心及统一分类（待Owner决定）
固定基线 0861ee4515e7a07bd251a860c48609f2e8b83260。R2 notifications: id/user_id/dedup_key/kind/payload/read_at/timestamps，唯一(user_id,dedup_key)，现有GET /notifications、POST /notifications/{notification_id}/read。缺环境、源版本、当前授权、撤回、模板、可见状态及多渠道状态分离。复用表和旧路径，正式DDL及统一OpenAPI待S7，不造第二通知权威。
## 产品与流程
消息中心为业务事实的受控投影。来源事件写入→去重及授权检查→创建站内记录→本人列表/详情→已读或合法目标深链。源版本、当前ACL、账户状态与用途实时核验；目标撤回时只显示合规最小提示或隐藏，不保留泄露内容。已读只代表本人操作，不是退款、付款、课程完成、客服解决或外部送达。必要消息必须有真实业务/法律依据；可选学习提醒、运营活动按后续偏好，营销不能伪装必要通知。站内首期优先，真实邮件/短信/push未获准。AUTH安全发送与紧急报告不能被普通偏好关闭；不能把站内消息当法定通知已经送达。
## 数据及接口候选
现有notifications保留id/user_id/dedup_key/kind/read_at；新增environment、source_domain、source_event_id、source_ref、source_version、purpose_class、template_revision、visibility_state、visibility_epoch、created_at及有界payload引用；唯一(environment,user_id,dedup_key)，索引(environment,user_id,visibility_state,read_at,created_at,id)。同环境主体FK及源权威引用实时核验（跨域不伪FK）。read_at只首次写入；列表cursor绑定owner/filter/排序/快照水位，按(created_at,id)稳定排序；snapshot批量已读绑定合法范围、水位、短期授权与幂等键。撤回与已读竞争以当前权威为准，禁止迟到旧事件复活内容。禁止任意URL或可执行HTML，外部渠道dispatch另案NOTIF03。
候选操作GET /notifications、GET /notifications/{id}、POST /notifications/{id}/read、POST /notifications/read-batch/preview、POST /notifications/read-batch/confirm、GET /notifications/unread-summary。旧路径保留兼容映射；本轮仅语义，不注册实际handler。未知权限或统计显示UNKNOWN，不伪0。
## UI及后台
继承U28 /notifications及U27偏好入口。桌面1440候选：左侧分类240px、中心列表flex min 440px、右侧详情360px；标题20–24px，正文14–16px，卡片间8–12px；未读点+文字、来源/时间/必要性/状态可访问标签；点击深链前核权；移动390px单栏列表→详情页，顶部分类可横滑，批量操作固定底部但不遮系统键盘。消息与反馈为两个工作区，不在通知列表内模拟工单处理。加载、空、离线、权限撤回、未知、失败分别呈现；已读与处理完成用不同文字，不使用仅颜色区分。O19模板及分类配置，O13/O21投递监控，O04客服，O23隐私；不新增O25。Owner无默认私人正文权限。AI只解释及草拟建议，不代发、不代批量标读，不改任务或账务。本人查询及必要权利免费不扣YC。
## 待决事项
Q1 统一现有通知权威及七类分类；Q2 必要服务/可选严格分开，站内首期，真实外部渠道另审；Q3 来源引用、最小内容及实时验权，撤回不跳旧内容；Q4 已读独立、批量快照及真实未读计数；Q5 U28两工作区、O19等分域及AI边界；Q6 接受18项控制、15项验收登记及后续专题划分。全部工程NOT_RUN。不得自动把NOTIF01批准为ACCOUNT06整体批准。
