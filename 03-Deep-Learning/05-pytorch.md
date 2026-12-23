# W05 · 把手写网络交给 PyTorch，再检查它

[上一讲](04-backprop.md) · [实验](../Experiments/torch_bridge.py) · [下一讲](../04-NLP/06-tokenizer.md)

**P0 · 75 分钟。** 目标是将同一组参数、同一批数据、同一个损失函数，交给两套计算过程，验证每一个梯度。用 [环境说明](../SETUP.md) 确认已装 CPU 版 PyTorch。

## 1　手写循环能装进一个矩阵吗？

把四个样本排成 X，形状 [4,2]。把三颗隐藏单元的权重按行排成 W，形状 [3,2]，偏置 b 是 [3]。每个输入要分别与三行做点积，因而写成 `X @ W.T + b`，输出 [4,3]。PyTorch 将同一个长度为 3 的偏置向量加到每行，叫作广播。

若 X 第一行是 [1,0]，第一个单元的权重为 [2,3]，偏置 −1，激活前为 1，`tanh(1)≈0.7616`。这和逐个循环的结果相同。要确认这一点，先在实验副本里打印 `x.shape`、`layer.shape`、`h.shape` 和 `logits.shape`。

一个常见陷阱是把形状 [4,1] 的预测和 [4] 的标签直接相减。常规广播会得到 [4,4]，16 个差值中有 12 个配错了样本。写出 `assert logits.shape == labels.shape` 再算逐样本损失。

## 2　拆开一个训练步骤

```python
opt.zero_grad(set_to_none=True)
loss = objective(p)
loss.backward()
opt.step()
```

- `p` 是一个带 `requires_grad=True` 的叶子张量。第一行清理上一轮留在参数上的梯度。
- `objective` 执行前向，得到标量损失。PyTorch 同时记录了求导所需要的运算。使用 `binary_cross_entropy_with_logits` 时传分数 z，它内部已经处理 Sigmoid 与损失的组合，再做一次 Sigmoid 会改变目标。
- `backward` 沿着刚才的计算图反向累加梯度。此时参数值还未改变。
- `step` 读取梯度并按照优化器的规则更新参数。这里使用不带动量的 SGD，一步就是上一讲的 `p ← p − ηg`。

手算检查。假设某个参数当前为 2，两批的梯度都为 0.3，学习率 0.1。在参数保持不变的条件下做两次反传且不清零，梯度累积成 0.6，执行一次更新会得到 1.94。若想用两小批模拟一个大批的**平均**梯度，还需按有效样本数加权，等大时每份损失除以 2。

## 3　在自己的电脑上复核反向传播

```powershell
.\run.ps1 Experiments/torch_bridge.py
```

实验用双精度，先比较 PyTorch 与手写版损失，再比较 13 个梯度。两者最大差在本机约 `2.8e−17`。接下来重新前向但暂时不清梯度，证实同一批数据的梯度翻倍。最后清零后正常训练，默认 500 步损失从 0.829115 降到 0.017493。

如果使用单精度，浮点误差可能变大，需要结合量级调容差。若差距很大，不要先放宽容差。按顺序检查初始参数、数据顺序、求和还是求平均、激活函数和维度。每次只改变一件事。

## 4　为什么以后还会看到 AdamW？

若各参数收到的梯度尺度差异很大，同一个学习率未必合适。Adam 利用梯度的一阶、二阶滑动统计调节每个参数的步幅。AdamW 将权重衰减与这套自适应更新分开。它还有步数和历史状态，训练断点若要**原样续训**，仅保存权重往往不够。教材的 Mini-GPT 文件只提供推理重载，实验报告需写清这一界限。

评测也有两个开关。`model.eval()` 切换 Dropout 等模块的行为，`torch.no_grad()` 或 `torch.inference_mode()` 关闭自动求导的相关记录。一个控制网络行为，一个控制求导，两者各有用途。

**下课题**　[8,4] 的输入交给 6 个输出单元，各有一个偏置，权重、偏置、输出是什么形状？从清零到更新的四步里哪一步改变权重？平均两个不等大的批次时需要什么信息？[解析](../Exercises/answers/foundations.md)

延伸材料见 [PyTorch 自动求导](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html)、[优化循环](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) 和 [AdamW 论文](https://arxiv.org/abs/1711.05101)。
