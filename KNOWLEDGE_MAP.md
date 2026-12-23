# 双路线知识依赖图

[技术全景](00-Overview/landscape.md) · [24 周安排](ROADMAP.md) · [术语](GLOSSARY.md) · [离线课堂](Start.html)

从终点回溯，问“我最先缺什么”。从顶部基础顺着箭头学，每周只补本周实验需要的数学。下图中箭头表示支持下一项的知识或能力。离线课堂还提供可点击的简图，支持 Mermaid 的编辑器可直接渲染完整关系。

```mermaid
flowchart TD
  P["Python 列表、字典、切片"] --> W1["W01 下一词预测"]
  W1 --> W2["W02 条件概率、对数、向量与矩阵"]
  W2 --> W3["W03 损失与梯度下降"]
  W3 --> W4["W04–05 神经网络、反传、自动微分"]
  W1 --> W6["W06 分词、词向量与序列"]
  W2 --> W6
  W4 --> W7["W07 缩放点积与因果注意力"]
  W6 --> W7
  W7 --> W8["W08 Transformer"]
  subgraph A["A · 模型原理"]
    A9["W09 解码器"] --> A10["W10 数据与预训练"]
    A10 --> A11["W11 指标与训练预算"]
    A10 --> A12["W12 SFT 与 LoRA"]
    A12 --> A13["W13 偏好与奖励"]
    A9 --> A14["W14 路由、长文本与位置"]
    A14 --> A15["W15 推理与缓存"]
    A11 --> A16["W16 推理评测与多模态"]
    A13 --> A16
    A15 --> A16
  end
  subgraph B["B · 应用系统"]
    B17["W17 接口与上下文"] --> B19["W19 RAG 与证据"]
    B18["W18 向量和检索"] --> B19
    B17 --> B20["W20 工具与 MCP"]
    B19 --> B21["W21 受约束行动"]
    B20 --> B21
    B21 --> B22["W22 记忆、协作与代码"]
    B22 --> B23["W23 评测、成本与回归"]
    B23 --> B24["W24 可核查助手"]
  end
  W8 --> A9
  W8 --> B17
  W2 --> B18
  W6 --> B18
  A11 -.-> B23
  A16 -.-> B23
  A15 -.-> B24
  B24 --> R["提出新问题，读论文，设计对照"]
  A16 --> R
```

## 文字版 · 用同一个故障找到入口

1. **完全没接触过模型**　[切片与计数](01-Foundations/README.md) → [预测下一个词](00-Overview/01-first-token.md) → [矩阵与概率](01-Foundations/02-math.md) → [梯度](02-Machine-Learning/03-loss.md) → [反传](03-Deep-Learning/04-backprop.md) → [PyTorch](03-Deep-Learning/05-pytorch.md)。
2. **想知道每一个符号怎样变成答案**　[分词](04-NLP/06-tokenizer.md) → [注意力](05-Transformer/07-attention.md) → [Transformer](05-Transformer/08-transformer.md) → [解码器](Track-A-Model/09-decoder.md)。
3. **想训练和研究**　[训练](Track-A-Model/10-pretrain.md) → [评估](Track-A-Model/11-evaluate.md) → [微调](Track-A-Model/12-adapt.md) → [对齐](Track-A-Model/13-align.md)。从解码器另接[稀疏架构](Track-A-Model/14-scale.md)与[部署](Track-A-Model/15-deploy.md)，汇到[推理报告](Track-A-Model/16-reason.md)。
4. **想让模型用新资料和工具**　[接口](Track-B-Application/17-interface.md) + [检索](Track-B-Application/18-search.md) → [RAG](Track-B-Application/19-rag.md) + [工具](Track-B-Application/20-tools.md) → [行动](Track-B-Application/21-agent.md) → [记忆](Track-B-Application/22-memory.md) → [回归](Track-B-Application/23-eval.md) → [毕业](Track-B-Application/24-capstone.md)。

## 核心知识索引

| 优先级 | 遇到的困难 | 先修检查 | 去哪里验证 |
|---|---|---|---|
| P0 | 模型越自信却越容易错 | 条件信息与解码策略 | W01 窗口和温度 |
| P0 | 张量维度对不上 | 给每个轴命名，检查共同维度 | W02、W05、W08 形状表 |
| P0 | 损失不降或低得可疑 | 标签、梯度、训练与评估划分 | W03–05、W10 数值检查 |
| P0 | 模型训练偷看未来 | 因果遮挡和正确标签移位 | W07–09 后缀扰动 |
| P0 | 回答无法核对 | 版本、引用、工具最终状态 | W17–21 固定回归 |
| P1 | 提示和回答分数背离 | 分开损失位置、试验与成功标准 | W11、W23 |
| P1 | 训练与推理太贵 | 全量与激活参数、字节、并发 | W12、W14–15 |
| P2 | 奖励很好但行为变差 | 组内优势、偏好与真实目标 | W13、W16 |
| P2 | 长任务丢失关键事实 | 上下文预算、记忆更新、版本 | W14、W17、W22 |
| P3 | 无法判断新论文的价值 | 检查基线、消融、预算与可复现性 | [前沿追踪](Frontier/README.md) |

**何时跨路线**　如遇“答错了”，用正确原文替换检索结果。换后答对，先排查 B 路。仍错，先检查模板和解码，再考虑 A 路的训练或模型能力。若答对却慢，拆分模型推理、检索、工具与等待时间，先优化占比最大的部分。
