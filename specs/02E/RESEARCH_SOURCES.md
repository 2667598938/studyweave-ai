# 外部研究依据与采用范围

1. Liang et al. Holistic Evaluation of Language Models (HELM), TMLR 2023. https://arxiv.org/abs/2211.09110 ; 官方实现 https://crfm-helm.readthedocs.io/en/stable/ 。采用场景×多维指标、透明局限及可复现记录；不搬用其基准分数作为研时表现。
2. Zheng et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, NeurIPS 2023. https://arxiv.org/abs/2306.05685 。研究报告模型评委的顺序、冗长、自我偏好等局限；本设计采用盲化、交换顺序和人工标定，不把评委一致视为真值。
3. OpenTelemetry GenAI semantic conventions, 官方仓库 https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md 。采用token与首token等指标命名思路；实际SDK版本与指标名需在实施时锁定，不能直接假设规范稳定。

以上为本次查阅的公开资料，02E阈值、架构、字段、候选分配属于研时设计提案，非研究结论；未进行真实模型评测或数据集采集。
