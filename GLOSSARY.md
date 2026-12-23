# 中英文术语表 · 99 个常用概念

[课程入口](README.md) · [知识地图](KNOWLEDGE_MAP.md) · [论文导读](Papers/README.md)

先读一句话，再点右栏的周次看计算、代码与限制。可在离线课堂用左侧搜索框或在本页用 Ctrl+F 查找缩写。本表按首次重点讲解的周次编排。

## [概率、计算与训练 · W01–05](00-Overview/01-first-token.md)

| 术语 | 英文或缩写 | 用一句话理解 | 回到课堂 |
|---|---|---|---|
| 词元 | Token | 模型处理的一段离散输入。可以是字、子词或其他片段，不固定等于一个单词。 | [W01](00-Overview/01-first-token.md) |
| 词表 | Vocabulary | 将允许的片段与 ID 建立对应的表。输出分数的末轴大小通常由模型词表配置决定。 | [W01](00-Overview/01-first-token.md) |
| 词元编号 | Token ID | 查表用的整数，编号差距不表示语义距离。 | [W01](00-Overview/01-first-token.md) |
| 序列边界 | BOS / EOS | 开始与结束标记，具体模型的模板和停止规则可能不同。 | [W01](00-Overview/01-first-token.md) |
| 条件概率 | Conditional probability | 已知某些条件后事件发生的概率。更换条件要重新选分母。 | [W01](00-Overview/01-first-token.md) |
| 自回归 | Autoregression | 将前面已知或已生成的内容作为后续预测条件。 | [W01](00-Overview/01-first-token.md) |
| 未归一化分数 | Logits | 模型为候选项计算的实数，允许为负。 | [W01](00-Overview/01-first-token.md) |
| 归一化指数函数 | Softmax | 各项指数除以总和。要说明是沿哪个轴计算。 | [W01](00-Overview/01-first-token.md) |
| 温度 | Temperature | 对分数差异进行缩放。正温度变小一般使分布集中，教学代码将 0 单独定义为贪心。 | [W01](00-Overview/01-first-token.md) |
| 贪心解码 | Greedy decoding | 每步选当前最大分数，不保证完整序列概率最大。 | [W01](00-Overview/01-first-token.md) |
| 采样 | Sampling | 按给定分布随机选择。种子帮助复现随机序列，无法增加事实证据。 | [W01](00-Overview/01-first-token.md) |
| 候选截断 | Top-k / Top-p | 保留前 k 名，或按概率降序累加到阈值后截断，再按剩余分布抽样。 | [W01](00-Overview/01-first-token.md) |
| 张量 | Tensor | 按多条轴组织数值。先给批次、长度和特征轴命名。 | [W02](01-Foundations/02-math.md) |
| 点积 | Dot product | 对应分量乘积之和，受方向和长度共同影响。 | [W02](01-Foundations/02-math.md) |
| 余弦相似度 | Cosine similarity | 非零向量点积除以长度之积。接近 1 不保证事实一致。 | [W02](01-Foundations/02-math.md) |
| 负对数似然 | NLL | 对正确事件概率取负对数。用自然对数时单位常记作 nat。 | [W02](01-Foundations/02-math.md) |
| 交叉熵 | Cross-entropy | 用目标分布对预测分布的负对数做加权平均。单个独热标签得到正确项 NLL。 | [W03](02-Machine-Learning/03-loss.md) |
| 目标函数 | Objective | 优化器尝试最小化或最大化的量，未必等于产品的成功指标。 | [W03](02-Machine-Learning/03-loss.md) |
| 梯度 | Gradient | 由各参数的偏导数组成，指向局部上升最快的方向之一，零梯度时无该方向。 | [W03](02-Machine-Learning/03-loss.md) |
| 学习率 | Learning rate | 控制更新步幅的系数。太小进展慢，太大可能不稳定。 | [W03](02-Machine-Learning/03-loss.md) |
| 过拟合 | Overfitting | 学到了训练样本特有的模式，在未见数据上效果变差。 | [W03](02-Machine-Learning/03-loss.md) |
| 数据泄漏 | Data leakage | 不该提前可见的信息进入训练或决策过程，使评估过于乐观。 | [W03](02-Machine-Learning/03-loss.md) |
| 反向传播 | Backpropagation | 复用前向中间量，沿计算图反向应用链式法则并汇总梯度。 | [W04](03-Deep-Learning/04-backprop.md) |
| 激活函数 | Activation | 引入非线性，例子有 ReLU、tanh、GELU。 | [W04](03-Deep-Learning/04-backprop.md) |
| 自动微分 | Autograd | 框架记录计算并求导，仍需人为检查目标和数据是否正确。 | [W05](03-Deep-Learning/05-pytorch.md) |
| 优化器 | SGD / AdamW | 利用梯度及可能的历史统计更新参数。AdamW 将权重衰减与自适应梯度更新分开。 | [W05](03-Deep-Learning/05-pytorch.md) |
| 批量与轮次 | Batch / Epoch | 批量是一次处理的样本组，一轮是按约定遍历一次训练集。梯度累加时一次更新可跨多批。 | [W05](03-Deep-Learning/05-pytorch.md) |

## [文本、架构与预训练 · W06–11](05-Transformer/07-attention.md)

| 术语 | 英文或缩写 | 用一句话理解 | 回到课堂 |
|---|---|---|---|
| 相邻序列 | N-gram | 连续 n 个单位。预测下一个单位时常用前 n−1 个作条件。 | [W06](04-NLP/06-tokenizer.md) |
| 分词器 | Tokenizer | 把外部文本和模型 ID 序列相互转换的一组规则及词表。 | [W06](04-NLP/06-tokenizer.md) |
| 字节对编码 | BPE | 反复合并频繁相邻单位。教学版从字符开始，真实实现可能从字节开始。 | [W06](04-NLP/06-tokenizer.md) |
| 嵌入 | Embedding | 把离散索引映射到连续向量。检索系统也可把一整段编码为向量。 | [W06](04-NLP/06-tokenizer.md) |
| 循环网络 | RNN / LSTM | 沿序列更新内部状态，LSTM 用门控调节信息保留。 | [W06](04-NLP/06-tokenizer.md) |
| 查询、键、值 | Q / K / V | 查询与键决定混合权重，值提供混合内容。 | [W07](05-Transformer/07-attention.md) |
| 自注意力 | Self-Attention | 同一序列的不同位置计算匹配与信息交换。 | [W07](05-Transformer/07-attention.md) |
| 交叉注意力 | Cross-Attention | 查询和键值来自不同序列或表示源。 | [W07](05-Transformer/07-attention.md) |
| 因果掩码 | Causal mask | 为每行限制允许读取的历史与当前位置，阻止读取未来。 | [W07](05-Transformer/07-attention.md) |
| 多头注意力 | MHA | 多个投影子空间并行计算，再拼接混合。 | [W07](05-Transformer/07-attention.md) |
| 残差连接 | Residual connection | 将原输入与分支结果相加，保留直接路径。 | [W08](05-Transformer/08-transformer.md) |
| 归一化 | LayerNorm / RMSNorm | 按特征控制尺度。前者减均值，后者按均方根缩放。 | [W08](05-Transformer/08-transformer.md) |
| 前馈网络 | FFN / MLP | 在每个位置上以相同参数混合和变换特征。 | [W08](05-Transformer/08-transformer.md) |
| 仅解码器 | Decoder-only | 以因果序列模块为核心的生成架构，可在前缀后续写。 | [W08](05-Transformer/08-transformer.md) |
| 门控前馈 | SwiGLU | 一个经 SiLU 的分支按元素调制另一个分支，再投影回主干宽度。 | [W09](Track-A-Model/09-decoder.md) |
| 权重共享 | Weight tying | 例如让输入词嵌入矩阵也用于输出投影，减少独立参数。 | [W09](Track-A-Model/09-decoder.md) |
| 预训练 | Pretraining | 用大规模数据和通用目标形成初始模型。课程以合成数据缩小演示。 | [W10](Track-A-Model/10-pretrain.md) |
| 教师强制 | Teacher forcing | 训练时将真实前缀作为条件，生成时往往只能使用自己的历史输出。 | [W10](Track-A-Model/10-pretrain.md) |
| 填充 | Padding | 补齐序列长度的占位内容。需要正确处理注意力和损失。 | [W10](Track-A-Model/10-pretrain.md) |
| 困惑度 | Perplexity / PPL | 自然对数口径下为平均 NLL 的指数，比较时检查分词和计分范围。 | [W11](Track-A-Model/11-evaluate.md) |
| 规模规律 | Scaling laws | 在一定实验区域内拟合规模、数据、计算与表现之间的经验关系。 | [W11](Track-A-Model/11-evaluate.md) |
| 消融 | Ablation | 移除或替换一个组件，检查它如何影响可比较的结果。 | [W11](Track-A-Model/11-evaluate.md) |

## [后训练、架构扩展与部署 · W12–16](Track-A-Model/README.md)

| 术语 | 英文或缩写 | 用一句话理解 | 回到课堂 |
|---|---|---|---|
| 后训练 | Post-training | 预训练后用于适配任务、行为和偏好的训练过程。 | [W12](Track-A-Model/12-adapt.md) |
| 监督微调 | SFT | 用输入和示范回答继续学习，监督范围由数据和掩码决定。 | [W12](Track-A-Model/12-adapt.md) |
| 参数高效微调 | PEFT | 只训练基础模型的一小部分参数或新增模块。 | [W12](Track-A-Model/12-adapt.md) |
| 低秩适配 | LoRA | 用两个窄矩阵的乘积表示权重增量。 | [W12](Track-A-Model/12-adapt.md) |
| 量化低秩适配 | QLoRA | 在量化的冻结基础模型上训练低秩增量，降低部分资源需求。 | [W12](Track-A-Model/12-adapt.md) |
| 人类反馈强化学习 | RLHF | 利用人类反馈学习奖励或偏好并优化模型行为的一类方法。 | [W13](Track-A-Model/13-align.md) |
| 近端策略优化 | PPO | 限制过大策略更新的强化学习算法，经典 RLHF 流程的一种选择。 | [W13](Track-A-Model/13-align.md) |
| 直接偏好优化 | DPO | 借助参考策略和成对偏好直接优化回答相对倾向。 | [W13](Track-A-Model/13-align.md) |
| 组相对策略优化 | GRPO | 用同题样本组提供相对奖励信号的策略优化方法。 | [W13](Track-A-Model/13-align.md) |
| 奖励投机 | Reward hacking | 学会提高代理指标，却没有真正实现目标。 | [W13](Track-A-Model/13-align.md) |
| 混合专家 | MoE | 按输入路由到部分专家。总权重、激活量和速度是三种量。 | [W14](Track-A-Model/14-scale.md) |
| 旋转位置编码 | RoPE | 按位置旋转查询与键的二维分量，使点积反映相对位置。 | [W14](Track-A-Model/14-scale.md) |
| 长上下文 | Long context | 支持较长输入与历史。长度上限不能替代有效利用测试。 | [W14](Track-A-Model/14-scale.md) |
| 预填充 | Prefill | 对已有提示集中计算状态、缓存和下一个词的分数。 | [W15](Track-A-Model/15-deploy.md) |
| 增量解码 | Decode | 利用旧状态为新增位置计算预测。 | [W15](Track-A-Model/15-deploy.md) |
| 键值缓存 | KV Cache | 复用历史键和值，避免逐步重复计算同一前缀。 | [W15](Track-A-Model/15-deploy.md) |
| 分组查询 | GQA / MQA | 多个查询头共用较少的 KV 头。MQA 只用一组。 | [W15](Track-A-Model/15-deploy.md) |
| 分块注意力 | FlashAttention | 通过分块和在线归一化减少存储器读写的精确注意力算法。 | [W15](Track-A-Model/15-deploy.md) |
| 分页注意力 | PagedAttention | 以块管理 KV 缓存，便于复用和减少分配浪费。 | [W15](Track-A-Model/15-deploy.md) |
| 量化 | Quantization | 使用较低位宽表示部分数值，要分别标出权重、激活或 KV。 | [W15](Track-A-Model/15-deploy.md) |
| 知识蒸馏 | Distillation | 让学生模型学习教师输出或分布，仍需测试能力是否保留。 | [W15](Track-A-Model/15-deploy.md) |
| 测试时计算 | Test-time compute | 推理阶段投入的计算，如延长生成、增加候选或使用验证器。 | [W16](Track-A-Model/16-reason.md) |
| 多模态 | Multimodality | 在模型或系统中处理文字、图像、语音等多种信号。 | [W16](Track-A-Model/16-reason.md) |

## [应用与评测 · W17–24](Track-B-Application/README.md)

| 术语 | 英文或缩写 | 用一句话理解 | 回到课堂 |
|---|---|---|---|
| 提示工程 | Prompt engineering | 设计指令、例子和输出形式，使任务要求更明确。 | [W17](Track-B-Application/17-interface.md) |
| 上下文工程 | Context engineering | 选择和组织本次输入里的历史、证据、工具及预算。 | [W17](Track-B-Application/17-interface.md) |
| 结构化输出 | Structured output | 按指定字段或语法生成内容，仍需验证事实、权限和业务约束。 | [W17](Track-B-Application/17-interface.md) |
| 词频与逆文档频率 | TF-IDF | 根据片段在当前文档和语料里的出现情况加权。 | [W18](Track-B-Application/18-search.md) |
| 稀疏检索 | Sparse retrieval / BM25 | 多依靠词项匹配。BM25 还包含词频饱和和长度处理。 | [W18](Track-B-Application/18-search.md) |
| 稠密检索 | Dense retrieval | 用学习到的向量比较查询与文档。 | [W18](Track-B-Application/18-search.md) |
| 向量索引 | Vector index / ANN | 组织向量以查找邻近候选，近似搜索需测速度和召回。 | [W18](Track-B-Application/18-search.md) |
| 混合检索 | Hybrid retrieval | 组合字面、向量等不同候选来源。 | [W18](Track-B-Application/18-search.md) |
| 倒数排名融合 | RRF | 利用多个名次的倒数加权合并候选。 | [W18](Track-B-Application/18-search.md) |
| 重排序 | Reranking | 对已召回的候选再精细打分，不会补回从未召回的材料。 | [W18](Track-B-Application/18-search.md) |
| 平均倒数排名 | MRR | 对每题第一条相关结果的名次取倒数后平均，未找到记 0。 | [W18](Track-B-Application/18-search.md) |
| 检索增强生成 | RAG | 用检索到的资料帮助生成和核对答案。 | [W19](Track-B-Application/19-rag.md) |
| 分块 | Chunking | 将长资料切成检索单元，并保留范围、来源和上下文。 | [W19](Track-B-Application/19-rag.md) |
| 幻觉 | Hallucination | 生成了与依据不符或无充分支持却看似可信的内容。 | [W19](Track-B-Application/19-rag.md) |
| 依据一致性 | Groundedness | 回答中的断言能否被所提供的证据实际支持。 | [W19](Track-B-Application/19-rag.md) |
| 工具调用 | Function calling / Tool use | 模型提出结构化调用，由受控执行层验证、执行并返回结果。 | [W20](Track-B-Application/20-tools.md) |
| 模型上下文协议 | MCP | 在宿主、客户端和服务端之间组织上下文与能力交换的协议。 | [W20](Track-B-Application/20-tools.md) |
| 提示注入 | Prompt injection | 不可信内容尝试影响模型指令或行动的风险。执行权限应有独立边界。 | [W20](Track-B-Application/20-tools.md) |
| 工作流 | Workflow | 步骤和转移主要由预定义程序控制的任务流程。 | [W21](Track-B-Application/21-agent.md) |
| 智能体 | Agent | 围绕目标、环境反馈和工具选择行动的系统，自主程度需明示。 | [W21](Track-B-Application/21-agent.md) |
| 行动与观察 | ReAct | 将任务推断和对外行动结合，让新观察影响下一步。 | [W21](Track-B-Application/21-agent.md) |
| 多智能体 | Multi-Agent | 多个执行者分工与汇总，需核算重复和协调代价。 | [W22](Track-B-Application/22-memory.md) |
| 编程智能体 | Coding Agent | 在代码环境中读取、修改并用测试核对任务成果的系统。 | [W22](Track-B-Application/22-memory.md) |
| 运行轨迹 | Trace | 为复核保留的输入摘要、动作、工具结果、错误和停止状态。 | [W23](Track-B-Application/23-eval.md) |
| 至少一次命中 | pass@k | k 次候选中至少一个成功的机会，能否选出它另行衡量。 | [W23](Track-B-Application/23-eval.md) |
| 连续可靠性 | pass^k | k 次尝试全部成功的要求或相应估计。 | [W23](Track-B-Application/23-eval.md) |
| 大模型运维 | LLMOps | 维护版本、评测、成本、监测、回退与数据治理的实践。 | [W23](Track-B-Application/23-eval.md) |
