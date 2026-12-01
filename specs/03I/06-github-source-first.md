# 03I GitHub优先资源研究 R1
2026-12-01。用户决定以GitHub公共仓库为主要发现渠道。此决策调整发现和获取优先级，不替代官方考纲/原卷权威或03A逐项用途核验。实际搜索发现候选，调用GitHub REST读取14仓库元数据，对其中5个固定提交读取完整tree（truncated=false）；未批量下载、逐题核对或验证许可全文。07 CSV保留证据级别。size_kb是GitHub仓库元数据，不是可用题目或下载包体积。
## 实证差异
G06英语库确有44 JSON、47 Markdown与43张图像文件，共134 blobs；不能仅凭44 JSON断定44套完整正确试卷。G01 408Lab共265 blobs，主要TypeScript/TSX，不能假设存在独立JSON；作者称1636题，需静态提取数据定义，不执行第三方项目脚本。G02有Typst/Org结构化资料，多个PDF blob仅132/133字节，疑似Git LFS指针，需检查实际对象可取得性，不将指针当正文。G11电子科大839仅10 Markdown且大量章节空白，降低优先级；G12哈工深自控课资料实际224 blobs，含132 PDF、42 MATLAB脚本、13 Simulink文件、16 DOCX，适合课程习题及实验候选，不等同该校考研真题库。
## 搜索SOP
按科目+别名+代码+资源类型分别检索；例如 408 真题 JSON、计算机组成原理 笔记、考研数学一 latex、301 真题、数学二 302、英语一 201 json、英语二 204、NETEM vocabulary、考研政治 101、自动控制原理 801/839/873 等（院校代码需核实）；再按年度、知识点、院校、课程名及文件格式扩展。GitHub repository search用于发现，code search用于定位已审核候选路径；分批分页，记录搜索时间/查询、返回页及去重；不以搜索命中数代表独立资源。可并用公开网页搜索定位新仓库，跟踪fork/upstream及README提及来源。
## 获取机制
优先官方GitHub API、固定commit tree/Contents API、获准的release或source archive；只有经过批准才按固定提交下载文件或浅克隆，限制大小与文件数量。禁止执行第三方仓库脚本、安装依赖或自动跟随外链；LFS、子模块、网盘、release资产单独审查及记录缺失。Markdown/JSON/CSV/LaTeX/Typst/Org优先静态解析；TypeScript仅以非执行AST方式抽取字面数据；PDF/图像走03B；Anki包静态读取数据库和media，避免执行模板脚本。GitHub常规REST未认证限额60次/小时，认证用户通常5000次/小时，搜索独立限额；按实际响应头、Retry-After及官方最佳实践调度，不以多账号规避限制。参考 https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api 和 https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api 。
## 质量、去重及用途
先仓库身份与版本，再文件路径、blob SHA、格式/是否LFS、原出处、许可/第三方内容、题号与年份、答案来源、适用考纲。GitHub license=null或NOASSERTION不等于许可；MIT代码许可不自动覆盖嵌入的真题、教辅、词表或图像。参考 https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository 。候选一律METADATA_ONLY，核实用途后再选择导入；未批准不进入公共知识库。复刻、fork、同一上游镜像按来源图去重，同一真题多仓库用于交叉核验而非相加计数。星数、仓库体积、作者自报题量不作为质量认证。优先验证高价值结构化资源；控制工程按院校/科目/考季找官方附件及课程仓库；政治政策/年度时政和正式范围仍以官方原文为准。03H盲测不从公开题库随机抽题冒充独立确认集。
## 研究门
已确认GitHub发现渠道丰富且有可解析结构化文件；未得出七科真实可用题数、覆盖率、文件级授权、实际下载成功率及解析正确率。下阶段应逐候选登记固定commit和文件清单、核准用途、对获准样本进行结构及题面答案核对。当前只归档元数据、统计及技术研究，不下载/复制题库正文，不开发业务。
