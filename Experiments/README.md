# 实验索引 · 先改一个变量

[使用环境](../SETUP.md) · [完整项目](../Projects/README.md) · [离线互动](../Start.html#labs) · [真实模型](open_models.md)

从项目根目录运行。下表最后一列是你要动手改变的条件。每次先记录预期，再写结果。用 `.\run.ps1` 或你自己的虚拟环境解释器启动脚本。

| 周 | 实验与依赖 | 最小命令 | 可改变的条件 |
|---|---|---|---|
| 01 | [七句语言模型](next_token.py) · 标准库 | `.\run.ps1 Experiments/next_token.py` | `--temperature 0.5` 或 `--context 2` |
| 02–04 | [手算与梯度](foundations.py) · 标准库 | `.\run.ps1 Experiments/foundations.py` | `xor --lr 0` 与默认学习率 |
| 05 | [自动微分对照](torch_bridge.py) · PyTorch | `.\run.ps1 Experiments/torch_bridge.py` | 观察重复反传，核对两倍梯度 |
| 06 | [简化 BPE](tokenizer.py) · 标准库 | `.\run.ps1 Experiments/tokenizer.py` | 合并轮数、生词与空白 |
| 07–08 | [注意力](attention.py) · 默认标准库 | `.\run.ps1 Experiments/attention.py` | `--compare` 加 NumPy 与 PyTorch |
| 09、14、15 | [两层解码器](../Track-A-Model/decoder_lab.py) · NumPy | `.\run.ps1 Track-A-Model/decoder_lab.py` | 分块方式、未来字符 |
| 10–12 | [训练与微调](mini_gpt.py) · PyTorch | `.\run.ps1 Experiments/mini_gpt.py` | `--seed 11`，或 `--adapt-steps 0` |
| 11 | [逐位置损失](position_losses.py) · PyTorch | `.\run.ps1 Experiments/position_losses.py` | 对比星期位置与其他七个标签 |
| 10–16 | [后训练与推理手算](../Track-A-Model/objectives_lab.py) · NumPy | `.\run.ps1 Track-A-Model/objectives_lab.py` | 奖励、路由、KV 头数与采样次数 |
| 17 | [一次本地 HTTP 往返](local_api.py) · 标准库 | `.\run.ps1 Experiments/local_api.py` | 比较正常文本与错误字段类型 |
| 18–19 | [中文向量及真实问答](open_models.py) · 可选模型 | `.\run.ps1 Experiments/open_models.py dense` | `rag`、`chat`、`route`、`tune` |
| 18–19 | [检索 24 讲或个人笔记](course_search.md) · 基础版标准库 | `.\run.ps1 Experiments/course_search.py --eval` | `--dense` 启用本地向量重排 |
| 19–24 | [图书馆助手](library_agent.py) · 标准库 | `.\run.ps1 Experiments/library_agent.py --eval` | [资料](library_data.json)与[18 条固定样例](library_cases.json) |
| 20–22 | [工具、会话、冲突](tool_lab.py) · 标准库 | `.\run.ps1 Experiments/tool_lab.py` | 到期日、额外参数、冲突资料 |
| 21 | [根据观察选择下一步](agent_loop.py) · 标准库 | `.\run.ps1 Experiments/agent_loop.py` | 开放、闭馆、失败、预算不足 |
| 23–24 | [拆分指标](evaluate.py) · 标准库 | `.\run.ps1 Experiments/evaluate.py` | `--cases` 改为自己的留出样例 |

## 四份可以逐格运行的笔记

- [第一讲 · 概率与事实](01-next-token.ipynb) 从闭馆记录开始，改变采样与条件窗口。
- [第七讲 · 只改变未来](07-attention.ipynb) 固定 Q、K，只变化 V，核对三种注意力实现。
- [第十一讲 · 任务与损失](11-evaluation.ipynb) 读取[实测 CSV](results/seed07.csv)，比较不同选择标准，最后一格可选重训。
- [第十九讲 · 证据与行动](19-rag.ipynb) 测试版本、冲突、工具失败和回归。

离线课堂提供教学笔记的代码预览。直接打开源 Notebook 可查看已保存的输出。四份笔记可从项目根目录或 `Experiments` 目录启动内核。查看[环境与重跑说明](../SETUP.md)。

## 改实验的三条习惯

1. 在自己的练习目录复制要修改的代码和依赖。先跑原版留下结果，再改一个条件。不要更新预期值来遮盖错误。
2. 对数值实验写下种子、数据切分、有效标签数与模型版本。对检索问题记录查询时点、候选和来源。对工具记录动作与停止原因。
3. 运行成功只说明程序完成了这次计算。提交时用一个能让错误实现失败的反例，说明你理解了它要验证的性质。
