"""W20–W23 · 内存内模拟能力发现与调用，再验证冲突、版本、预算和跨轮偏好。

只演示 tools/list 与 tools/call 的核心字段，完整的 MCP 服务端还需要实现传输与协议协商等机制。
"""
from dataclasses import dataclass
from datetime import date
import json
from library_agent import (BRANCHES, DATA, DEFAULT_DATE, SEAT_TOOL, call_tool,
                           respond)


def exchange(request):
    """只接受本课演示的请求子集。没有网络、真实预约、认证或外部服务。"""
    reply = {"jsonrpc": "2.0", "id": request.get("id")}
    method = request.get("method")
    if method == "tools/list":
        reply["result"] = {"tools": [SEAT_TOOL]}
    elif method == "tools/call":
        try:
            params = request.get("params")
            if not isinstance(params, dict):
                raise ValueError()
            count, source = call_tool(params.get("name"), params.get("arguments"))
            text = json.dumps({"remaining": count, "source": source}, ensure_ascii=False)
            reply["result"] = {"content": [{"type": "text", "text": text}], "isError": False}
        except ValueError:
            reply["error"] = {"code": -32602, "message": "Invalid params"}
    else:
        reply["error"] = {"code": -32601, "message": "Method not found"}
    return reply


@dataclass
class Session:
    """偏好只在本次进程内生效，不保存余座或公告正文。"""
    branch: str = ""
    until: str = ""

    def remember(self, branch, until):
        if branch not in BRANCHES:
            raise ValueError("未知分馆")
        date.fromisoformat(until)
        self.branch, self.until = branch, until

    def clear(self):
        self.branch, self.until = "", ""

    def ask(self, question, at=DEFAULT_DATE):
        if self.branch and date.fromisoformat(at) >= date.fromisoformat(self.until):
            self.clear()
        if self.branch and not any(b in question for b in BRANCHES):
            question = self.branch + question
        return respond(question, at=at)


def demo():
    print("一、发现、调用、拒绝越界")
    listing = exchange({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    print(json.dumps(listing, ensure_ascii=False))
    name = listing["result"]["tools"][0]["name"]
    for idx, argument in enumerate(({"branch": "东馆"}, {"branch": "东馆", "book": True}), 2):
        response = exchange({"jsonrpc": "2.0", "id": idx, "method": "tools/call",
                             "params": {"name": name, "arguments": argument}})
        print(json.dumps(response, ensure_ascii=False))
        assert ("error" in response) == ("book" in argument)
    print("二、记住偏好，不复用可能已经过时的答案")
    session = Session()
    assert session.ask("周日开门吗")["status"] == "clarify"
    session.remember("总馆", "2027-01-01")
    old = session.ask("周日开门吗", "2026-06-28")
    new = session.ask("周日开门吗", "2026-07-01")
    print(old["source"], old["answer"], "→", new["source"], new["answer"])
    assert old["source"] == "C-OLD" and new["source"] == "C-NEW"
    assert session.ask("东馆周日开门吗")["source"] == "E-SUN"
    assert session.ask("周日开门吗", "2027-01-01")["status"] == "clarify"
    print("三、冲突、预算和不允许的模型动作")
    counter = dict(DATA[1], id="C-ALT", text="总馆周日闭馆。", answer="闭馆")
    checks = [
        (respond("总馆周日开门吗", docs=DATA + [counter]), "conflict"),
        (respond("总馆周日开门吗", budget=2), "budget"),
        (respond("总馆周日开门吗", planner=lambda _: "book"), "blocked"),
        (respond("东馆还有空位吗", fail=True), "unavailable"),
    ]
    for got, expected in checks:
        assert got["status"] == expected and not got["answer"] and not got["source"]
        print(expected, [e["action"] for e in got["trace"]])


if __name__ == "__main__":
    demo()
