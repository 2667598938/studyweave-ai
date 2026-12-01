# PAR-05 · 网页、Markdown及代码块解析

## 1 产品目标与用户
保留章节、链接、表格、引用、数学公式源码与代码缩进。。使用场景：O05来源编辑、U14资料库。

## 2 功能边界
只解析03A已采集快照或用户上传的HTML/MD；不运行网页JS、不加载远程CSS图片、不自动跟踪链接；数学与代码保留文本而非执行。

## 3 UI视觉与布局
WebMarkdownReview 双栏原文结构与安全预览，章节导航、代码语言标签、被剔除内容提示；外链显示文本，未采集资源占位。

## 4 UX与前端组件
StructuredTextViewer {blocks}; emits selectBlock, copyText；所有字符串textContent，安全Markdown renderer禁原生HTML；代码编辑器只读，执行另走沙箱。

## 5 后端服务与职责
Python HtmlAdapter使用BeautifulSoup/lxml候选提取DOM语义标签；MarkdownAdapter使用markdown-it token/map；保留DOM路径或源码行区间，预处理不能破坏定位。

## 6 API接口
统一unit commit与block查询。。字段及错误响应见 contracts/openapi.yaml。

## 7 数据库与数据所有权
parse_blocks, parse_revisions。Core权威写入，Python受控提交；表结构见SQL。

## 8 事务、状态及幂等
源码UTF-8严格解码或显式编码配置；DOM中script/style/iframe/form不作为知识文本；列表及表格结构保留；重复标题不合并；原始代码包含换行和缩进。

## 9 算法与处理策略
按语法树识别fence、heading、paragraph、table；代码仅解析语言声明，不根据内容执行；HTML主体识别复杂页面需人工复核。

## 10 AI融合与费用
默认本地解析；仅明确需要模型推理的候选流程才走02F平台授权/预算/出站许可。私人资料的外部处理必须单独授权。 不依赖大模型即可完成本功能的基础路径。

## 11 安全、异常与恢复
禁XSS、javascript URL、远程加载；输入HTML不直接注入DOM；避免执行危险代码；模型抽取时文档内容视为数据。

## 12 验收用例
- PAR-05-T01：脚本不进入正文；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T02：代码缩进完整；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T03：重复标题分开；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T04：源行号正确；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T05：未知编码拒绝；测试环境执行，记录请求、结果和相关持久化证据。
- PAR-05-T06：恶意外链不加载。；测试环境执行，记录请求、结果和相关持久化证据。

## 13 交付证据与阶段
L1候选设计；正式代码需提供真实页面截图、API回执、SQL事务记录、错误回归及CI测试。参考解析器仅覆盖指定样板，不替代生产验收。
