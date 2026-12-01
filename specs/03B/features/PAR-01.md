# PAR-01 · 统一资料接入与解析预检

## 1 产品目标与用户
识别真实文件格式，避免把上传成功等同可解析；公共来源绑定03A快照，私人文件绑定R2 documents 当前版本。。使用场景：U14 PDF伴读、U13资料；O05内容CMS。

## 2 功能边界
接收已登记且扫描通过的对象引用，不接收客户端任意URL、路径或对象键；支持PDF、DOCX、HTML、Markdown、PNG/JPEG；DOC/加密文件/压缩包作为不支持或待人工处理，不静默转换。

## 3 UI视觉与布局
资料列表行显示格式、大小、来源版本、扫描状态；打开PreflightDrawer，左侧原始信息、右侧页数及策略建议，主按钮仅在预检通过时可用。移动端改为全屏表单；不展示原始存储地址。

## 4 UX与前端组件
PreflightDrawer {input: InputRef} → requestPreflight(input,profileVersion); result: PreflightResult；confirmParse(preflightId,expectedEpoch)。状态 idle/loading/eligible/blocked/expired/error；403隐藏详情，409重新预检。

## 5 后端服务与职责
Core ParseInputService 通过公共/私人两个适配器读取权威对象；校验来源状态、目的、当前版本和ACL；对象服务计算SHA256、magic MIME及大小；返回短时预检记录。Worker仅凭作业身份读取受限对象。

## 6 API接口
POST /parse/preflights; POST /parse/jobs。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_preflights, parse_jobs。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
预检锁定来源身份+sha+epoch+profile；创建作业在同一事务内重新校验预检，写入Outbox；同一请求键不同参数返回409；预检过期不得复用。

## 9 算法与处理策略
格式路由使用magic bytes、容器成员检查，扩展名仅提示。文件大小、页数、解压膨胀、像素数、运行时上限按profile版本记录。默认本地0外部YC；不自动上传外部OCR。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
服务端限制对象访问，禁止路径穿越、远程关系、Zip bomb、外部网络；不信任扩展名；不允许所有者读取无授权私人文件。

## 12 验收用例
- PAR-01-T01：合法PDF成功；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T02：扩展名伪装拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T03：快照epoch变化拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T04：跨用户引用403；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T05：文件过大返回413；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-01-T06：同请求重复仅一个作业。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。
