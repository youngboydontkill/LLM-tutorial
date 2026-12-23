# 路线 B · 从一句回答追到证据与执行结果

[全程安排](../ROADMAP.md) · [知识地图](../KNOWLEDGE_MAP.md) · [实验索引](../Experiments/README.md) · [论文导读](../Papers/Application.md)

> “周日能进总馆吗？现在有座位吗？能帮我订一个吗？”看起来是一个问题，其实需要三个不同的判断。先查在指定日期有效的公告，再读余座快照，最后判断系统是否有权预约。学完本路线，你要能用一份记录证明每一步做了什么。

## 从前沿能力倒推

| 到达的能力 | 真实材料提出的问题 | 回溯到课程 |
|---|---|---|
| 长任务和跨会话记忆 | [Agent 记忆的组成，2026-11-06](https://www.anthropic.com/research/components-of-agent-memory) 引出什么时候保留、整理、找回信息 | W22 记忆 ← W19 证据与版本 ← W18 表示和排序 ← W02 点积 |
| 跨工具行动 | [MCP 2026-07-28 版](https://modelcontextprotocol.io/specification/2026-07-28) 定义能力怎样被发现和调用 | W21 行动回路 ← W20 工具契约 ← W17 结构化输入输出 ← W01 生成与采样 |
| 代码助手、多角色协作 | [SWE-agent，2024](https://arxiv.org/abs/2405.15793) 和[多 Agent 系统实践，2025](https://www.anthropic.com/research/multi-agent-research-system) 把环境接口和任务拆分带进评测 | W22 可执行验收 ← W21 停止条件 ← W20 工具约束 |
| 能量化的可靠性 | [Agent 评测指南，2026-01-09](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 讨论多次尝试和结果评判 | W24 交付 ← W23 评测集 ← W11 指标 ← W03 留出样本 |

## 先跑一个完整例子

```powershell
.\run.ps1 Experiments/library_agent.py "总馆周日开门吗" --at 2026-06-28
.\run.ps1 Experiments/library_agent.py "总馆周日开门吗" --at 2026-07-01
.\run.ps1 Experiments/library_agent.py "东馆空位还有吗"
.\run.ps1 Experiments/library_agent.py --eval
```

以 `--at` 指定**查询规则版本的时间点**。例子是虚构的，默认快照固定在 2026-12-20。周日规则会从 C-OLD 的闭馆改为 C-NEW 的 10:00–16:00 开放。东馆余座为 0，这是一次成功查询。跨馆问题先澄清，写入预约会被阻止。

| 周次 | 一次交付 | 验收问题 |
|---|---|---|
| [W17 接口与上下文](17-interface.md) | 一份请求和结构化响应 | 语法正确能否证明事实可靠？ |
| [W18 向量与检索](18-search.md) | 三种排序的失败对照 | 召回是在哪个环节丢的？ |
| [W19 RAG](19-rag.md) | 带版本证据的回答 | 能否发现失效与冲突？ |
| [W20 工具与 MCP](20-tools.md) | 只读工具及异常处理 | 空结果与失败能区分吗？ |
| [W21 Agent](21-agent.md) | 动作记录和预算限制 | 何时拒绝、澄清或结束？ |
| [W22 记忆、编程与协作](22-memory.md) | 一份跨会话交接记录 | 怎样避免带入过期事实？ |
| [W23 评测与部署](23-eval.md) | 回归测试与运行报告 | 如何发现版本退化？ |
| [W24 毕业项目](24-capstone.md) | 能演示、能复核的助手 | 新题上有哪些已知局限？ |

**边界说明**　[基础脚本](../Experiments/library_agent.py) 用明确规则路由，字符检索、人工主题标注及预先整理的答案。它适合查错。教学数据只有少量虚构公告和静态余座，无法处理任意问题。要观察真实生成和模型选工具的表现，请运行 [BGE 与 Qwen 对照](../Experiments/open_models.md)。两版都不会执行真实预约。先做每课末尾的题，再读 [解析](Answers.md)。
