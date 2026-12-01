# 03I GitHub 文件级审计 R2
日期2026-12-01；基线 c9022a065457061e62ef01db05906221d9ac1c5f。本轮补查9个完整Git tree，合并上轮5个，共14个固定提交的文件树均truncated=false。没有批量下载、题目正确性复核或入库。文件数量不是题数。以下固定SHA可复查，所有来源仍METADATA_ONLY，许可资格沿03A审核。
## 1 年度资源核查
G04 数学一：papers目录按含“年”且以“真题.md”结尾的规则命中38文件；另查2024发现三种不同命名的题面/答案版本，故1987–2026共39个年份有题面路径候选，1994仍缺。2024三版本不得算三套试卷，需比对来源、题号及公式。201个JSON中包含OCR content_list/model/layout等派生物，并非201套结构化试卷。
G05 数学二：严格匹配年度题面Markdown路径得到1987–2026共40文件。早年文件的实际考试类别、题面完整性及是否对应现行数二尚未核验；不要因文件名认定历史真实范围。
G06 英语：44个年度JSON路径，1998–2009每年1个、2010–2025每年2个。早期统考英语不直接标作当年英语一/二。实际读取2025-1 JSON，根字段year,exam,sections，sections长度6，每节title,instructions,score,groups。只核结构，不核题面答案；未发现2026文件。导入须保留语篇、题组、共享材料和图片引用。
G02 408：2009–2026每年各一个题面Typst和答案Typst，共18对36个文件，另有模板/旧题型。PDF部分blob极小，疑似LFS指针；不等同可获取原件。G01 408Lab 的src/data/questions中发现65个文件（含SPEC及部分聚合模块），不能按文件数计试题。G03 408-knowledge的5个JSON均位于评测/示例/测试路径，不是独立知识正文数据集；其正文数据及来源需另行定位，降低直接入库优先级。
G09 政治：当前固定提交仅有README及2021–2024四个解析MD，作者描述1994–2024不代表当前树覆盖；Release/外链未检查。G10 政治专题：data目录有early/middle/recent/latest四个题库候选JSON，另有分类和提示文件；dist/questions.json为聚合候选，不重复累计。尝试读取该1,192,531字节文件时返回JSON不完整，解析失败；760题仍为作者声称，不标实测。
G07 词汇：实际读取data/catalog.json，根字段说明,datasets，6条数据集描述含id,name,count,json,list_key,sql,table；多个数据版本不相加。G08 ECDICT：ecdict.csv大小66,009,548字节，另有词形及词根文件；未读取完整词典或统计词条。
G13 综合：1437 blobs，存在各科Release说明及构建流程，未取得实际Release资产清单/包内容。G14 数学综合：6434 blobs，其中6049 PNG，无法从图数推题数。
## 2 新补候选（公开搜索发现，尚未固定树）
- https://github.com/3056810551/Math-I-Past-Exams 数一MD，2024题面候选，用于交叉核对。
- https://github.com/TsekaLuk/Kaoyan-Math1-Papers 数一题面及解析；与G04可能存在共同上游，先核fork/来源，不能当独立证据。
- https://github.com/Sizhe-Chen/SJTU-Automation-Materials 交大自动化课程资料。
- https://github.com/rongkunxue/XJTU-Automation-share 西交自动化课程资料及往年题/实验。
- https://github.com/MasterYip/HITSA-Courses-Xmind-Note 哈工大课程笔记及自控期末考试线索。
- https://github.com/HITSZ-OpenAuto/AUTO3002B 控制实践课程及实验，复试/本科用途与初试分离。
- https://github.com/nucleusbiao/Automatic-Control-Theory 研究生控制课程资料候选。
以上控制资源不等于对应学校初试真题，尤其不能用本科期末卷填补初试真题缺口；按院校、科目代码、考季核官方考试范围。
## 3 格式适配优先级
JSON先验证schema、实际字节数及完整性；语篇组与题号稳定映射，不能扁平化破坏共享材料。MD/TeX/Typst采用静态解析，公式原字符串与渲染验证分开；多版本并存记录source path/blob SHA，不执行第三方脚本。TS仅静态AST解析字面对象，聚合import需可审依赖图，不运行第三方代码。CSV/SQL词库采用数据解析，不直接执行SQL；重复词表版本不能累计。PDF、图片、LFS、Release单列获取/解析成本。实际代码与数据许可、上游原始权利分别记录；当前只保存元数据，不复制题库内容。
## 4 下一轮研究验收
按固定提交列出年度/科目/题组/来源身份；原件与派生物去重；核准后取样比对至少题面、公式、答案、图、题号及解析；统计真实可获取、合格、待审和缺失，不能使用仓库介绍或文件计数代替。控制工程补院校范围与教学资料，政治补年份及政策时效。没有获得授权、完整样本和独立复核，正式可入库题量UNKNOWN。