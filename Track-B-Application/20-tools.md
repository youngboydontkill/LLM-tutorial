# W20 · 模型提出查余座，谁真正执行了它？

[上一讲](19-rag.md) · [模拟工具](../Experiments/tool_lab.py) · [下一讲](21-agent.md)

**P0 工具，P1 MCP · 75 分钟。** 在动手前先猜。一个助手输出了 `{"branch":"东馆"}`，是否已经查到了余座？还缺哪几步？

## 1　把一次调用拆开

模型可以输出工具名与参数，宿主程序负责解析、验证、确认是否允许、执行并接收结果。结果作为后续输入，模型才可能解释它。也可以不用再次调用模型，直接用模板展示可信数值。先画出这条链，再找出每个环节应该由谁承担责任。

```text
用户意图 → 动作建议 → 宿主核对 → 只读工具 → 结构化结果 → 校验与展示
              ↓           ↓             ↓
            未知动作     参数越界       超时或无数据
```

本项目的 `read_seats` 只接受一个字段 `branch`，值只能是“总馆”或“东馆”。`additionalProperties: false` 表达不接受额外字段的意图，实际还要由执行端校验。若多传 `book: true`，程序拒绝。没有任何预约实现。即使模型生成了更复杂的请求，也不会凭空获得写权限。

**手算一次状态判断**　东馆返回余座 0，结果有效，应显示“剩余 0 席”。如果超时，系统没有证据知道余座数，应显示暂不可用。`if not count` 会把 0 和缺失混淆。用独立的状态和数值字段表达它们。

## 2　MCP 要解决什么？

当很多种客户端都需要接入很多种外部能力，逐对编写接口会产生重复劳动。MCP 约定了宿主内的客户端与服务端如何交换能力与请求。宿主承载应用和权限控制，客户端负责协议交互，服务端提供工具、资源或提示等能力。模型的 Function Calling 是生成调用建议的一种接口，MCP 则组织客户端与能力提供者的通信。它们可以配合使用。

本课固定阅读 [2026-07-28 版规范](https://modelcontextprotocol.io/specification/2026-07-28) 与 [工具章节](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)。该版本强调独立请求与按请求协商能力。使用其他版本的 SDK 时必须核对对应版本的生命周期。这里只演示两类消息的核心字段，省略传输、元数据、版本协商和授权，不宣称实现完整 MCP 服务器。

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {"name":"read_seats","arguments":{"branch":"东馆"}}
}
```

`tools/list` 用于发现可调用的工具及输入约束。调用时请求 ID 要能匹配对应的响应。工具返回成功的结构也要继续检查业务字段，例如数量是否非负以及适用的快照时间。

## 3　动手做三次失败测试

```powershell
.\run.ps1 Experiments/tool_lab.py
.\run.ps1 Experiments/library_agent.py "东馆还有空位吗" --tool-fails
.\run.ps1 Experiments/library_agent.py "帮我预约总馆座位"
```

第一次查看 `tools/list` 和带额外字段的错误响应。第二次观察超时如何落到 `unavailable`。第三次确认 `blocked` 后没有真实操作。工具和网页返回的文本仍可能不可信，不能把其中出现的指令当成执行授权。读 [MCP 安全实践](https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices) 与 [OWASP 的提示注入说明](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) 时，把每条建议对应到宿主或工具边界。

若在其他系统中加入写入能力，要有明确授权、参数复核、操作编号、可查询的最终状态和防止重复写入的机制。一个请求超时后不能据此断言操作未发生。课程保持只读，避免用演示代码预约真实资源。

**自测 B20**　收到带请求 ID 的成功传输响应，工具却报告执行错误，应该展示何种状态？如果工具说明限制了馆名，执行端还要验证吗？[参考答案](Answers.md) · [工具设计经验，2025](https://www.anthropic.com/research/writing-tools-for-agents)
