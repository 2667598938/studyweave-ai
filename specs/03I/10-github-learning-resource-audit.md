# 03I GitHub学习资料与课程实验审计 R3
2026-12-01，父提交 292a1238214f181bf40ccd3d49655e5daafd6d8c。本轮新增4个学习资料仓库的固定树检查，并核完R2新增7个候选；25个候选固定提交的文件树均有记录（14见09，11见11）。不是内容质量审定、实际下载成功率、可用题量或全网统计。首次并行批量调查因工具调用次数限制失败，改分批读取，成功结果仅记录本文件及11 CSV。
## 1 文件级发现
G22 zhaanng/408-notes：1630 blobs，155 Markdown、1466 PNG，路径含操作系统硬件视角、系统调用、进程、线程、同步等。图片占比大，必须保存相对路径、题图关联及来源，不得只导入正文后宣称完整。G23 Didnelpsun/Math：86 blobs，43 TeX与41 PDF；advanced-math/exercise目录有极限、函数、一元微分、积分、空间几何、多元微积分、级数。TeX与PDF常为同一内容的不同表示，不累计题数。G24 math-review-notes：206 blobs，190 TeX，book/appendix有answers、formula_quickref、method_navigation；book/chapters包含函数极限、微分、积分等。需分析include依赖，正文/答案/索引不得当成独立题。G25 22408_Notebook：363 blobs，234 MD、125 WEBP；408历年真题存在题面及解析分文件的结构；README公开描述涉及政治、英语二语法及数学。需确认每科实际文件覆盖、第三方材料来源与AI生成标记；不能将综合备考库当正式考纲。
## 2 重复来源的实际反例
G04 yy11111111111111111111/kaoyan-math1-papers 固定32291c1505c37297050db4a3077f9684301a5853 与G16 TsekaLuk/Kaoyan-Math1-Papers 固定3151b4acf26ea19ccd427b869a715e65e1990091，均读取 papers/2024考研数学一真题.md，Git blob SHA完全相同657976ab751ad48c57dbcf85fb8ea6a86809edd5。这证明此文件不是两份独立内容；不证明整个仓库完全相同或两作者关系。按blob身份和原始出处归并候选，不累加题量、不把镜像一致当独立答案核验；来源与许可仍独立。G15 3056810551/Math-I-Past-Exams 有2024年全国硕士研究生招生考试数学（一）.md路径，可作进一步对照，尚未比对题面。
## 3 控制资源实际审计
G17 交大自动化仓库19文件，匹配自动控制原理 中文.pdf一项；G18 西交自动化仓库15095文件，48路径匹配自动控制等关键词，大量WAV/代码与考试无直接关系，必须定向目录，不能整库导入。G19 哈工大笔记141文件，71路径命中控制关键词，包括自动控制.xmind、教材PDF及课后题答案ZIP；教材转载和作者笔记用途分开。G20 AUTO3002B 109文件，71 PDF、13 SLX、11 DOCX；2021课程试题及2024回忆版课程题均明确不冒充初试。G21 Automatic-Control-Theory 47文件，30 PY与13 PDF，部分内容是声音处理代码；仓库名称不能证明每个章节符合考研控制范围。以上路径筛选仅线索，不作为学科覆盖率。
## 4 学习资源与工具引擎独立目录（新候选，未逐文件核）
本轮GitHub REST元数据确认下列工具/课程仓库存在；网页公开资料补充用途。将它们作为实现原理或教学设计候选，不作为现成真题或教材导入：
|仓库|类型|研究用途|限制|
|---|---|---|---|
|https://github.com/OI-wiki/OI-wiki|知识参考|算法定义、复杂度、图与树|竞赛知识超出408，许可逐文件核|
|https://github.com/TheAlgorithms/Python|算法代码|实现思路与测试参考|MIT元数据；不能自动作为C/C++机试答案|
|https://github.com/trekhleb/javascript-algorithms|算法代码/讲解|前端算法实验原理|MIT元数据；须对照算法条件|
|https://github.com/PKUFlyingPig/cs-self-learning|课程索引|寻找大学计算机课程|MIT元数据；链接目标授权独立|
|https://github.com/3b1b/manim 与 https://github.com/ManimCommunity/manim|动画引擎|数学和算法解释动画|MIT元数据；预渲染动画非实时实验，不复用第三方视频|
|https://github.com/sympy/sympy|符号计算|数学结果核验、表达式与矩阵|许可及版本待核；保留原始定义域|
|https://github.com/python-control/python-control|控制计算|时域响应、Bode、Nyquist、根轨迹|BSD-3-Clause元数据；明确连续/离散模型和稳定性定义|
|https://github.com/ossu/math|课程索引|寻找概率与数学公开课|MIT元数据；非考研范围或题库|
|https://github.com/openstax/osbooks-calculus-bundle|教材源文件|研究公式、章节与习题结构|NOASSERTION；逐材料用途核验|
进一步公开搜索发现 https://github.com/hneemann/control 、https://github.com/jkobierczynski/PID-Control-Loop-Bench 作为控制教学交互参考，未固定提交、未运行；后者README自述扫描频率及增益范围固定，需检验极端输入。另有 zhaoyang51/cs408-notes、w0odst0ck/408Notes、TingQang/Math-Notes 作为后续笔记候选，尚未完成树级确认，不计入25个已审树。
## 5 七科资源缺口及开发研究指引
408：真题、笔记、算法代码候选较多；OS/计组/网络需单列真实状态实验与模型假设，不以算法动画替代。数学一：真题、TeX讲义、章节习题候选较丰富；概率统计的实际题族、证明及参数边界仍需逐章调查。数学二：同数学一共享概念，范围单独核验，不能从数一库自动删概率就宣称完整。英语一/二：已发现历年语篇、词库、部分语法综合笔记，尚缺独立查证的词义、搭配、长难句解析与作文评分资源；真题文章与词条例句来源分开。政治：现有专题题库与笔记候选不能替代政策原文、年度时政及官方考纲；按有效时间建设。控制工程：课程、作业、仿真材料有候选，但初试院校范围与历年卷仍缺，必须按学校/科目代码。当前不为任何科目给出百分比或可用题量。
资源按COURSE_INDEX、KNOWLEDGE_NOTE、TEXTBOOK、PRACTICE、EXAM、EXPERIMENT_SPEC、COMPUTATION_ENGINE、ANIMATION_ENGINE分类；同一仓库可多类但每个文件精确登记。03J只从计算原理与已审核知识构建独立教学交互：先预测、参数操作、可解释计算、独立作答、延迟复习。实验需明示输入域、边界、单位、计算容差和错误状态；演示动画不当数学验证。研究阶段不执行第三方脚本或模型，不开发正式服务。
## 6 后续验收
25个树级候选仍METADATA_ONLY，未取得具体用途资格。11 CSV记录11个增量及固定SHA；09记录14个历史候选。工具库不混入题库统计；需补年度题目身份、逐知识点资源映射、可获得性/许可/完整性与学科审查。对2024重复先建立来源关联；不能仅增加仓库数量代替资源建设。