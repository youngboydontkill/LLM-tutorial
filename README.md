# 从零学习大语言模型 · 双线实践课

**[打开离线课堂](Start.html)**　·　[入学自测](Exercises/diagnostic.md)　·　[第一讲](00-Overview/01-first-token.md)　·　[24 周计划](ROADMAP.md)　·　[学习进度](PROGRESS.md)

你问“周日，图书馆开门吗？”一个词频模型会很自然地续写出错误的答案。接下来，你会亲手训练一个小型 GPT，让模型读到足够的信息，再构建一个能查阅新公告、核对证据、调用只读工具的助手。所有馆名、时刻表和余座均为教学虚构数据。

课程面向会一点 Python、尚未系统学过深度学习的人。每周 7–10 小时，共约 203 小时。**24 周是建议节奏**。可以按实际掌握情况伸缩，核心是能解释、能实现、会查错。

## 访问方式

下载仓库并解压后，双击 `Start.html` 即可使用完整课堂。网站入口为 `docs/index.html`，可在 GitHub 的 Settings → Pages 中选择 Deploy from a branch，指定 `main` 分支和 `/docs` 目录。两种入口都支持章节链接、搜索、互动实验和学习记录。跨设备或跨入口时，请在“我的记录”中导出再导入 JSON 备份。

## 今天只有一小时

| 时间 | 行动 | 最小成果 |
|---|---|---|
| 0–12 分钟 | 做[入学自测](Exercises/diagnostic.md)，先别看答案 | 记下编程与概念两组分数 |
| 12–32 分钟 | 阅读[第一讲](00-Overview/01-first-token.md)前四节 | 画出从文字到下一词的流程 |
| 32–50 分钟 | 打开离线课堂，或运行下方两条命令 | 比较两个窗口和两种温度 |
| 50–60 分钟 | 做[课后题](Exercises/week01.md)第 2、3 题，记录薄弱点 | 能解释为什么降温也会答错 |

若今天在第一道切片题卡住，先做 [Python 热身](01-Foundations/README.md)，实验可顺延。完整第一讲约 60 分钟，另留约 20 分钟完成余下课后题。

在项目目录打开 PowerShell，运行：

```powershell
.\run.ps1 Experiments/next_token.py
.\run.ps1 Experiments/next_token.py --context 2
```

第一次默认会生成“周日 图书馆 开门 到 五点”，第二次为“周日 图书馆 闭馆”。[运行环境、Notebook 和排错](SETUP.md)。如果只想看课和操作六个可视化实验，双击 `Start.html` 即可。在[首讲实验](Start.html#demo0)里还可以逐步续写一句、固定种子重抽首词一万次，把结果追加到第一讲笔记。网页在本机运行，联网仅用于你主动打开外部阅读材料。

## 两条路线怎样汇合？

| 阶段 | 核心挑战 | 主要成果 |
|---|---|---|
| [01–08 共同基础](KNOWLEDGE_MAP.md) | 一次预测如何变成可训练的程序？ | 词频模型、手写神经网络、分词器、注意力 |
| [09–16 模型原理](Track-A-Model/README.md) | 模型如何学到规律，怎样判断改进有效？ | Mini-GPT 训练、低秩适配、缓存等价测试、论文对照 |
| [17–24 应用系统](Track-B-Application/README.md) | 系统如何获得证据并安全地使用工具？ | 检索、问答、只读工具、受限行动循环、回归报告 |

希望先看全貌时，读[技术全景与逆向设计](00-Overview/landscape.md)，再对照[前沿观察](Frontier/README.md)。课程选取技术以可解释、可复现为标准。2026-12-23 核对的资料是一份有日期的快照，不能代替后续更新。

## 常用入口

- [十个实践项目](Projects/README.md) · [代码与 Notebook](Experiments/README.md) · [真实本地小模型实验](Experiments/open_models.md) · [检索讲义和个人笔记](Experiments/course_search.md)
- [课后练习与独立解析](Exercises/README.md) · [三个阶段验收](Exercises/checkpoints.md) · [实验报告模板](Projects/report.md)
- [中英文术语表](GLOSSARY.md) · [分层论文阅读](Papers/README.md) · [教材与官方教程](Resources/README.md)
- [可复制的建课与续课提示词](Tutor/BUILD_PROMPT.md) · [导师使用说明](Tutor/TUTOR.md) · [学习记录页](PROGRESS.md) · [验证与交付报告](VERIFICATION.md)

**保存进度**　入学自测可逐题写下理由、展开解析并自评。课程按 A、B 两组的具体错题推荐起点。离线课堂的答案与笔记保存在当前浏览器。“我的记录”可以导出 Markdown 给导师，也可以备份 JSON，在其他设备导入，补齐空白记录。浏览器不会直接改写项目文件。也可持续维护 `PROGRESS.md`。以后把最新记录与 `Tutor/TUTOR.md` 交给任意能读取本项目的 Agent，让它从上次的薄弱点开始教学。

**教学边界**　基础与核心训练均可在 CPU 上做。课程实际训练小型教学模型，演示偏好损失和组内奖励计算，未运行大规模强化学习。MCP 示例是消息子集模拟，余座是固定快照，系统不会执行真实预约。真实开源模型实验和纯规则对照分别记录结果。
