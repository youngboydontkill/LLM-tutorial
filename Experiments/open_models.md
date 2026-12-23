# 真实模型实验 · 用中文检索、生成和选择工具

[实验索引](README.md) · [脚本](open_models.py) · [模型下载器](fetch_models.py) · [环境](../SETUP.md)

这是进阶选修。建议先跑完标准库版 [图书馆助手](library_agent.py)，再接入真实模型。每个命令只读取本地权重，不调用云端、不使用 API 密钥。示例数据均为虚构资料。

## 0　准备一次

**仓库不包含模型权重。** 如已下载，不需要重复执行。在新机器上先安装 [CPU PyTorch](../SETUP.md)，然后按需运行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r Experiments/requirements-models.txt
.\run.ps1 Experiments/fetch_models.py bge
.\run.ps1 Experiments/fetch_models.py qwen
```

| 模型与来源 | 固定版本前缀 | 权重大小 | 用途 |
|---|---|---:|---|
| [BAAI/bge-small-zh-v1.5](https://huggingface.co/BAAI/bge-small-zh-v1.5) | `7999e1d33597` | 95.8 MB | 中文查询与段落向量 |
| [Qwen/Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) | `7ae557604adf` | 988.1 MB | 生成、读证据、两动作路由 |

固定的完整版本号见下载器。只下载配置、词表、说明、可用许可证和 safetensors，校验权重大小与仓库提供的摘要。权重连同必要文件共约 1.1 GB，虚拟环境另计。新电脑还需可用内存，建议为实验留出至少 3 GB 空余内存。课程选择这两个较小模型是为了在本机 CPU 跑通机制，不能据此比较当前前沿性能。

**兼容性**　为避免 Windows 的额外内存分配，冻结 Qwen 使用本课固定的 BF16 文件、只读映射与 meta 设备初始化。它与 Transformers 4.57.6、safetensors 0.8.0 及指定模型布局配套。不要对这份映射做原地更新、合并权重或在其上直接全量训练。所有训练只更新单独新建的低秩参数。选择其他模型需要重新核对配置、词表、特殊标记、权限和加载方式。

想先观察一次实际预测，运行 `.\run.ps1 Experiments/open_models.py trace --question "周日图书馆开门吗？"`。可对照[首讲的真实计算记录](../00-Overview/01-real-trace.md)检查对话模板、张量形状、分数和缓存。

## 1　让检索方法公平比赛

```powershell
.\run.ps1 Experiments/open_models.py dense
.\run.ps1 Experiments/open_models.py dense-eval
```

记录日期为 2026-12-23。第一个命令测三个候选、九个问题，每题只接受一个相关编号。本机首位命中次数依次为字符 6、BGE 9、倒数排名融合 8。第二个命令测 18 条链路回归，其中检索换成融合排序，其余仍是可查验的规则与字段，实际通过 18/18。两组分母和任务不同。不能用这个结果宣称 RAG 达到通用满分。

## 2　用同一条证据观察模型行为

```powershell
.\run.ps1 Experiments/open_models.py chat
.\run.ps1 Experiments/open_models.py rag
.\run.ps1 Experiments/open_models.py rag --question "总馆打印机在哪"
```

| 本机一次贪心运行 | 原样输出或观察 | 判读 |
|---|---|---|
| 问周日开放，不给证据 | “总馆周日是开放的。” | 恰好符合新规则，无法支持是哪一版 |
| 读了正确公告，要求简答并引用 | “知道” | 生成失败，正确资料已排第一 |
| 同样资料，限定选编号 | `[C-NEW]` | 通过范围和主题检查，展示标注的开放时间 |
| 问打印机位置，要求简答并引用 | `[C-PRINT]` | 引用正确却没给地点 |
| 改为选择资料，再查已标注字段 | `[C-PRINT]`，程序展示“二层自习区入口” | 结构化抽取可核验，需要可信标签 |

观察 `Qwen.answer` 的对话模板、输入 Token 数、生成上限和解码。`rag` 中模型只读候选正文。人工答案与规则用来做范围检查和教学核对。最终的已验证文本来自记录字段，不能归功于模型自由生成。实际输出可能随硬件和依赖发生差异，保留你的原始结果。

## 3　真实微调一个有限动作空间里的路由器

```powershell
.\run.ps1 Experiments/open_models.py tune --save .runs/my-router.safetensors
.\run.ps1 Experiments/open_models.py route --question "总馆空位还有吗"
.\run.ps1 Experiments/open_models.py route --adapter .runs/my-router.safetensors --question "总馆空位还有吗"
```

适配器已有同名文件时，换文件名或省略 `--save`。训练时取真实 Qwen 的末位隐藏向量 h，宽度 896。冻结原输出层，只选择词表中 A 与 B 两个动作行，对应“检索公告”和“只读余座”。对这两行的 logits 加上一个秩一分支。

$$s=W_{\{A,B\}}h+B(Ah),\quad A\in\mathbb R^{1\times896},\quad B\in\mathbb R^{2\times1}$$

训练量为 896+2=898 个参数。冻结骨干后可以先提取特征，后续只需重复计算两类交叉熵。训练集 12 条、验证集 8 条，实际测得：

| 更新步 | 训练命中 | 验证命中 | 训练交叉熵 |
|---:|---:|---:|---:|
| 0 | 9/12 | 6/8 | 0.984211 |
| 10 | 9/12 | 6/8 | 0.991920 |
| 40 | 12/12 | 8/8 | 0.000218 |
| 80 | 12/12 | 8/8 | 0.000012 |

手写的两个动作任务使用受限输出空间，只调整动作分数。它不改变开放生成，也不会自动产生更多工具。适配器重载后对测试提问选择 `read_seats`，由宿主检查后读取总馆快照 3 席。验证题与训练题表述接近，需要更多不同说法才能评估泛化。

**扩展任务**　另写两道带否定的题和两道同时包含多个意图的题。先写预期，再对照 Jupyter 或命令行结果。若意图不明确，就应澄清。程序能识别的语义很有限，请将发现的失败加入[项目报告](../Projects/report.md)。
