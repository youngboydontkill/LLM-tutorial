# 学习资源 · 每周只挑一项来核对

[周计划](../ROADMAP.md) · [论文清单](../Papers/README.md) · [前沿材料](../Frontier/README.md)

在线资料于 2026-12-23 核对。课程与文档可能更新。外部资源是延伸阅读，不打开它们也能完成核心课堂例子。

| 时间 | 选读材料 | 建议读法与检验 |
|---|---|---|
| W01 | [Python 官方中文教程 · 数据结构](https://docs.python.org/zh-cn/3/tutorial/datastructures.html) | 查列表切片、元组、字典和循环，用七条记录做条件计数 |
| W01–02 | [3Blue1Brown 线性代数](https://www.3blue1brown.com/topics/linear-algebra) · [《动手学深度学习》中文线性代数](https://zh.d2l.ai/chapter_preliminaries/linear-algebra.html) | 先画向量，后读矩阵乘法，用手算和代码核对形状 |
| W03–04 | [线性回归](https://zh.d2l.ai/chapter_linear-networks/linear-regression.html) · [3Blue1Brown 神经网络](https://www.3blue1brown.com/topics/neural-networks) | 回归与分类的目标不同，重点看变化率与训练循环如何复用 |
| W05 | [PyTorch Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) · [Autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) · [参数优化](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) | 自己写出梯度清零到更新的四步，再核对官方解释 |
| W01、06–10 | [Jurafsky 与 Martin，Speech and Language Processing 第三版草稿](https://web.stanford.edu/~jurafsky/slp3/) | 2026-08-19 版。一次只读当前主题的分词、n-gram、Transformer 或预训练部分 |
| W06、17 | [Hugging Face 中文 LLM 课](https://huggingface.co/learn/llm-course/zh-CN/chapter1/1) · [Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4) | 先用课程的字符合并表，再比较真实模型分词和特殊标记 |
| W07–09 | [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) · [PyTorch 注意力接口](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html) | 图解帮助找通路，接口帮助核对掩码语义。实现细节回到原论文和本地代码 |
| W09–15 | [Stanford CS336，2025 春季](https://stanford-cs336.github.io/spring2025/) · [Karpathy 的 nanoGPT 代码课程](https://github.com/karpathy/build-nanogpt) | 从已跑过的 Mini-GPT 出发，对照数据加载、训练日志和模型定义。无需照搬大型硬件配置 |
| W11、16 | [Hugging Face 生成策略](https://huggingface.co/docs/transformers/en/generation_strategies) | 比较贪心、采样和束搜索的候选与结束条件 |
| W12、18–21 | [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) · [BGE-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) | 核对模板、向量池化、输入提示、固定版本和许可证，按[本地指南](../Experiments/open_models.md)实验 |
| W20–21 | [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) · [工具章节](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) | 画出 Host、Client、Server。找出教学模拟缺少的传输与协商步骤 |
| W22–24 | [应用导读](../Papers/Application.md) · [Stanford AI Index 技术表现](https://hai.stanford.edu/ai-index/2026-ai-index-report/technical-performance) | 用一个任务对照系统实践与基准。先查报告回顾的时间范围 |

## 课外材料怎样取舍

**只剩 20 分钟**　选本周最难的一段，先写出一句疑问，阅读后用自己的小数字核对，不另开新课。

**有 90 分钟**　运行本地脚本，读一份原始材料，最后修改一个输入使自己的猜想失败。只收藏链接没有形成证据时，回到课后练习。

**准备长期更新**　优先留官方论文、维护者代码、规范与模型卡。教程和社区图解用于建立直觉。发现差异时，记下版本与复现条件，不要混用不同代际的 API 示例。
