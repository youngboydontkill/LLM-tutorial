# 环境与运行说明

[回课程](README.md) · [实验入口](Experiments/README.md) · [首讲](00-Overview/01-first-token.md)

## 1　最快入口

离线阅读和互动实验直接双击项目根目录的 `Start.html`，无需服务器、账号或联网。外部论文链接需联网。源文件为 UTF-8 Markdown，在 VS Code 里可用预览阅读。离线版是一次构建快照，编辑 Markdown 后需要按末节重新生成它。

先安装 Python。下面假设你把仓库放在用户主目录下的 `LLM-tutorial`，可按实际解压位置修改首行。

```powershell
Set-Location -LiteralPath "$HOME\LLM-tutorial"
.\run.ps1
.\run.ps1 Experiments/attention.py --compare
```

`run.ps1` 优先使用项目环境，再尝试本机已有的 Codex Python 和常规 Python。它不永久修改 PATH。脚本默认只运行首讲。如果系统限制运行 PowerShell 脚本，直接指定解释器：

```powershell
.\.venv\Scripts\python.exe -X utf8 Experiments/next_token.py --context 2
```

若默认 `python` 命令指向 Windows 应用别名，可直接指定解释器。其他操作系统可在已激活的环境中用 `python` 替代 `.\run.ps1`。若看到字符乱码，可先执行 `chcp.com 65001`，再用 `-X utf8` 启动 Python。

## 2　换电脑或使用压缩包时

压缩包保留网页、源文档、代码、Notebook 和小型结果表。不包含机器相关的虚拟环境、下载缓存、模型权重或个人运行输出。请先完整解压。推荐 64 位 Python 3.12。若只学首讲与标准库实验，安装 Python 3.10 及以上即可。以下命令使用 Python 启动器 `py`。若已用其他方式装好 3.12，可把首行 `py -3.12` 换成对应解释器。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install "torch==2.10.0+cpu" --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip check
```

以上 PyTorch 命令针对 Windows x64 CPU，与本机实测一致。其他平台按 [PyTorch 官方安装选择器](https://pytorch.org/get-started/locally/) 选择合适系统。课程无需 CUDA。安装不同版本时，数值末位和采样可能不同。

| 运行层次 | 需要什么 | 代表实验 |
|---|---|---|
| 离线阅读 | 现代浏览器，启用 JavaScript | 首页、随堂题、互动实验室 |
| 纯 Python | 标准库 | 分词、梯度、注意力、规则助手与测试 |
| 数组与深度学习 | NumPy、CPU PyTorch | NumPy 两层解码器、自动微分、Mini-GPT |
| 真实模型，可选 | Transformers、safetensors 和本地模型 | [BGE、Qwen 指南](Experiments/open_models.md) |
| 交互笔记，可选 | 可使用本项目内核的 Jupyter 客户端 | [首讲](Experiments/01-next-token.ipynb)、[注意力](Experiments/07-attention.ipynb)、[训练诊断](Experiments/11-evaluation.ipynb)、[应用课](Experiments/19-rag.ipynb) |

## 3　Notebook 与实验记录

运行笔记前请先在项目环境安装 ipykernel。使用带 Jupyter 支持的编辑器打开 `.ipynb`，内核选项目中的 `.venv/Scripts/python.exe`，按顺序运行。若使用另一台电脑需要安装交互界面，可以运行以下命令。它会在本机启动一个 Jupyter 服务，用完后在终端结束即可。课堂网页能预览 Notebook 的文字和代码，运行单元需要实际内核。

```powershell
.\.venv\Scripts\python.exe -m pip install jupyterlab
.\.venv\Scripts\python.exe -m jupyter lab Experiments
```

训练默认只用内存。加入 `--out .runs/my-first` 保存新结果，已有同名结果时换目录。权重是针对固定教学结构的推理快照。只重载自己生成的文件。`.local/models` 存放固定版本的可选公开模型，约 1.1 GB。不要将下载缓存、虚拟环境或个人记录加入共享包。

## 4　排错小抄

- **找不到脚本**　先用 `Get-Location` 确认当前目录是课程根目录。`Get-ChildItem` 应看到 `Experiments` 和 `run.ps1`。
- **缺少模块**　执行 `.\.venv\Scripts\python.exe -m pip list`，确认是在同一个解释器中安装。运行 Notebook 时用 `import sys` 与 `print(sys.executable)` 核对路径。
- **首讲出现没有见过的窗口**　请按 `"周日 图书馆"` 输入，中间保留空格。`"周五 图书馆"` 在窗口 2 下是故意设计的失败。
- **电脑内存紧张**　先做标准库与 Mini-GPT。真实模型一次只启动一个任务。Qwen 演示用固定的只读权重，模型加载、分词和计算还会占额外内存。可先看[已测结果](Experiments/open_models.md)。
- **进度没有跟随文件**　浏览器可能按本地文件路径隔离存储，隐私模式也可能在关闭后清除。定期导出并保留 Markdown 副本。
- **公式显示不佳**　浏览器版使用原生 MathML。可用较新的 Edge 或 Firefox，源文档保留 LaTeX 与文字推导。

## 5　维护者命令

```powershell
.\.venv\Scripts\python.exe -m pip install -r Tools/requirements.txt
.\run.ps1 Tools/build.py
.\run.ps1 -m unittest discover -s Tests
.\run.ps1 Tools/check.py
```

更新课程元数据时，同时核对 [周计划](ROADMAP.md) 与 `Tutor/course.json`。构建器从 Markdown、源代码、题库、虚构公告和实测 CSV 生成 `Start.html` 和 `docs/index.html`，只收录 `Tools/routes.json` 列出的源文件。只在自己的练习副本中重建。构建前请检查可共享内容，手写的个人记录不宜放进对外发布的网页。测试范围和已知局限见 [验证报告](VERIFICATION.md)。
