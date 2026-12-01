# 03I 资源采集可行性与替代方案（2026-12-01）
本次针对用户提出的反爬限制，复查部分公开协议和官方下载方式。不是爬虫开发、并发压测、完整站点授权调查，也没有取得合作授权或下载题库。上游基线 44f4874d9b0d51800d1247c813ac76e4d2d80286。01/04是发现目录，不是可采集白名单；本文件优先解释采集可行性，仍继承03A SRC-01/02/03的精确定位、权利门与访问策略。
## 1 逐源证据和技术取舍
|04候选|本次取得证据|采集方案|当前状态|
|---|---|---|---|
|R001 研招网|未复核自动化规则|人工检索官方通知，优先正式文件或获准接口|待核|
|R002 国家智慧教育平台|未复核平台条款与下载接口|课程目录链接、合作包|待核|
|R003 MOOC联盟/中国大学MOOC|中国大学MOOC用户协议明确限制未获准的自动化收集；联盟域自身条款需另核|不将MOOC站点设为自动抓取白名单；人工课程定位、合作数据接口/授权文件|MOOC自动采集禁用；联盟待核|
|R004 MIT 6.006、R009 18.01SC、R010 18.06SC|MIT官方帮助鼓励下载完整课程；通常CC BY-NC-SA，第三方标注材料除外|课程Download Course官方ZIP/PDF，固定课程版本、登记包内文件清单、逐项用途检查；不需要整站遍历|可调查官方包，未执行下载|
|R005 VisuAlgo|官网Terms of use禁止在其他网站部署其客户端文件及自行fork/变体；个人离线副本可用|原站链接、引用允许的截图/视频、独立算法实验设计；不抓取题库或镜像|外链/研究参考|
|R006 OSTEP|官方Homework页明确提供git clone作业仓库方式；教材前言声明免费学习不等于开源|教材官方章节入口；作业仓库固定提交、独立核查各文件许可；不从免费阅读推定平台全文复用|官方取得方式已发现，具体用途待核|
|R007–008 Kurose/Ross|本轮未复核逐项下载及使用条件|官网练习链接及公开实验文件，受限教师答案不获取|待核|
|R011 OpenStax Calculus 1|书籍前言列CC BY-NC-SA；OpenStax部分书籍另列AI用途请求渠道|官方PDF下载/许可表；核具体版本、第三方组件、AI及再发布用途，不把所有教材许可一概而论|官方包候选，AI用途待核|
|R012 British Council|Terms §10个人非商用，§14复制到其他产品须事先书面许可|原站页面链接或书面合作；原创阅读语篇及习题替代|外链/合作|
|R013–015 院校题卷/样题|前轮已发现官方发布入口，本轮未核附件和访问条件|针对指定试卷官方附件的有限获取，记录年份及科目；先核用途|待核|
|R016 西安石油大学|前轮通知称2026及以后真题不公布|缺口登记、正式联系院校、用原创练习补教学目标，不伪造真题|无已确认的新卷下载入口|
|R017 中国石油大学华东|前轮通知限定考生登录|遵守考生资格与下载规则，平台合作另议|不作匿名批采源|
|R018 国务院政策文件库|本轮未核自动化策略|官方政策文件定位及获准更新渠道，保留效力版本|待核|
|R019 N诺|未核自动采集及用途；本轮robots.txt不可获取|只作真题线索、联系站方获得正式数据接口或导出|待核|
|R020 中国考研网|未核自动采集及用途|只作线索、追原始出处|待核|
新增数学概率资源：MIT 6.041SC 的官方资源下载页（https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/download/）列习题及部分解答，补充01此前概率入口空白；不等同数学一真题，不宣称已取得平台AI使用权。
## 2 核验引用
- MOOC https://www.icourse163.org/topics/mooc_privacy_service/ （公开协议搜索摘录）
- MIT https://mitocw.zendesk.com/hc/en-us/articles/4414664074651-How-do-I-use-OCW ；https://www.ocw.mit.edu/pages/privacy-and-terms-of-use/ ；https://mitocw.zendesk.com/hc/en-us/articles/4414756181403-How-is-all-rights-reserved-content-different-from-the-rest-of-OCW-content
- VisuAlgo https://visualgo.net/en/ （Terms of use已打开）
- OSTEP https://pages.cs.wisc.edu/~remzi/OSTEP/Homework/homework.html ；https://pages.cs.wisc.edu/~remzi/OSTEP/preface.pdf （仅公开搜索摘要，未逐页读PDF）
- British Council https://www.britishcouncil.org/terms （§10及链接条件已打开）
- OpenStax https://openstax.org/books/calculus-volume-1/pages/preface ；https://openstax.org/books/introductory-statistics-2e/pages/preface
- RFC 9309 https://www.rfc-editor.org/rfc/rfc9309.html ；robots规则不等于授权。
本次尝试读取www.icourse163.org、ocw.mit.edu、noobdream.com、learnenglish.britishcouncil.org的robots.txt，工具均返回不可访问；不证明这些网站没有robots、拒绝爬虫或允许爬虫。实际HTTP状态、路径规则、动态渲染和限额未验证。
## 3 四类获取适配器（逻辑设计）
PACKAGE_IMPORT：官方课程ZIP、授权题库CSV/JSON、正版授权文件；来源固定、离线解析，批量入库优先。不把包级许可强行赋予全部嵌入内容。
AUTHORIZED_API：合作方正式API/导出，使用专用账号、授权字段及合同速率；支持cursor、增量更新时间、水位和断点；不调用未公开或未获准的私有接口。
APPROVED_HTTP：仅精确审批的公开URL/路径，先核站点规则及权利；低频单域预算；优先条件请求ETag/Last-Modified（服务端支持时），按资源版本去重；只在获准范围内用HTML解析或动态页面渲染。浏览器渲染不是解除访问限制的工具。
MANUAL_OR_LINK：人工核对、用户提交自有/获准文件、仅原站链接；私库走03G，不进入公共库；限制性来源不进入抓取任务。独立原创练习走内容生产，不依赖站点授权复制。
## 4 调度与停止
每域建立source_policy：precise_path, mode, approval_ref, robots_snapshot, permitted_use, rate_limit, concurrent_limit, max_bytes, review_at。未知即暂停自动化；无默认通用抓取速率。队列按域分组，获得许可后使用固定可识别UA及联系信息、低并发、增量同步、缓存与幂等，不以提高速度压倒对方限制。
200且内容符合预期→隔离暂存、hash、格式及权限复核；304→保持版本；401/403/验证码→暂停并人工核查；429→遵从Retry-After及站点规则，超出预算停；5xx/网络异常→有限退避，反复失败停；robots/条款变化→重新审核；重定向按03A默认拒绝。200返回登录/验证页不能误作正文。不得通过更换IP、指纹伪装、验证码绕过或账号池规避访问限制。正式公开接口可用时不另爬页面。下载与内容审核分离；错误不得写成已获取。
## 5 真题与原创的双轨
真实历年试卷通过院校发布、考试机构或出版社合作包，建立逐年科目/题号台账；无法获取的年份标MISSING，不生成假真题。日常练习依赖独立原创题族、获准课程习题、参数化模板与学科验算。课程资料通过官方包/教材授权/引用链接及原创讲解，不要求某个网站必须可爬。英语采用有权使用的原文或原创语篇，政治依据核验官方事实原创设题。资源接入与教学覆盖分开：缺真题不等同缺所有教学资源，但原创不能补真题真实性指标。
## 6 开发前可行性验收（本轮未运行）
每个候选明确：官方入口/下载包、访问方式与限制、精确资源定位、权利证据、请求预算、解析格式、样本完整性、答案来源、更新频次、缺失与替代方案。取得允许后只做小样本下载/解析验收，核题面/公式/答案；不得先全站下载再补审。至少记录实际响应状态、可用资源数及失败原因；不使用未实测成功率。验收不通过更换来源或联系合作，禁止将全网无限爬取作为MVP依赖。当前仅定向条款研究与方案设计，无实际采集、授权、运行爬虫或完整站点可行性统计。
