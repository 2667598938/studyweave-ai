# 03H 研究证据及适用性（定向文献研究）
方法：2026-12-01查阅正式论文出版摘要、模型卡及公开研究摘要；没有完整论文复现，不是系统综述。不从其他任务排行榜推断研序学科准确率。证据等级与03G一致。
|ID|来源|可借鉴|不可直接推出|设计映射|
|---|---|---|---|---|
|H-E01|Thakur等 BEIR, NeurIPS 2021 D&B https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html|异构检索基准；BM25强基线，重排/late interaction成本较高|中文考研、公式及代码效果|保留BM25，比较成本|
|H-E02|C-Pack https://arxiv.org/abs/2309.07597 与BGE模型卡 https://huggingface.co/BAAI/bge-large-zh-v1.5|中文嵌入任务及本地模型候选|模型卡与预印本的数据集数量口径不同；不混用版本或成绩|冻结具体模型/benchmark版本；英中混合另测|
|H-E03|Es等 RAGAs EACL 2024 Demo https://aclanthology.org/2024.eacl-demo.16/|自动化评估检索上下文、忠实性、生成等维度|无参考评审不保证数学正确或安全|仅作辅助筛查|
|H-E04|Saad-Falcon等 ARES NAACL 2024 https://aclanthology.org/2024.naacl-long.20/|上下文相关、答案忠实和相关性；结合人工标注校正自动评估|不能直接外推本项目七科判断|校准自动裁判并保留人工盲评|
|H-E05|Gao等 ALCE EMNLP 2023 https://aclanthology.org/2023.emnlp-main.398/|引用质量与回答正确性分离|引用真实不保证推导有效|claim级支持及引用定位|
|H-E06|CRAG NeurIPS 2024 D&B https://proceedings.neurips.cc/paper_files/paper/2024/hash/1435d2d0fca85a84d83ddcb754f58c29-Abstract-Datasets_and_Benchmarks_Track.html 与竞赛规则 https://kddcup24.github.io/index.html|动态事实、查询时间、错误前提|不等于考研题库或政治审核|as_of及错误前提样例|
|H-E07|RAGTruth ACL 2024 https://aclanthology.org/2024.acl-long.585/|细粒度幻觉标注|通用检测器不等同学科验证器|逐句/逐claim错误类别|
|H-E08|Park与Lee Toward Robust RALMs TACL 2024 https://aclanthology.org/2024.tacl-1.91/|检索不完整、对抗及冲突条件|合成对抗通过不证明生产安全|证据剥离、污染和冲突配对|
|H-E09|Zheng等 LLM-as-a-Judge https://arxiv.org/abs/2306.05685 （本轮查阅预印本摘要）|位置、冗长、自偏好及推理局限|模型裁判一致不等同正确|盲化、顺序互换、人工复核|
## 项目历史证据审计
03D EXPERIMENT_REPORT：33块、26条查询、208个方法/范围组合；已知科目时BM25与heuristic hybrid nDCG@5均0.9687，RRF 0.9485。Q01首位仅缩写LNR仍通过候选门，表明相关性阈值不能替代证据充分性。03F：61个作者构造样例，9允许渲染，52个不应放行中0误放行；作者同时设计规则、证据及标签，不是独立模型风险估计。两批保持历史回归，不进入确认集。
## 研究判断
不默认选复杂GraphRAG，不默认向量或混合优胜。BGE等中文embedding只列候选；中英代码与数学符号场景需专门检索标签。自动评审是降低人工筛查成本的工具，不能作为生产批准者或独立金标。题目解答、证据忠实性、授权和教学独立掌握是四种不同终点。
