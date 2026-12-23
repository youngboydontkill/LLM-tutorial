"""W21 · 演示观察如何改变下一步行动。仅读取虚构的周日规则与同一日的余座快照。"""
from library_agent import DEFAULT_DATE, respond


def visit(branch, limit=2, fail=False):
    if branch not in ("东馆", "总馆"):
        return "clarify", []
    history = []
    for _ in range(limit):
        if not history:
            reply = respond(branch + "周日开门吗", at=DEFAULT_DATE)
            history.append(reply)
            if reply["status"] != "answered":
                return reply["status"], history
            if reply["answer"] == "闭馆":
                return "closed", history
            if not reply["answer"].startswith("开放 "):
                return "unknown", history
        else:
            reply = respond(branch + "还有座位吗", at=DEFAULT_DATE, fail=fail)
            history.append(reply)
            if reply["status"] != "answered":
                return "open_seats_unknown", history
            return "open_checked", history
    return "budget", history


if __name__ == "__main__":
    for name, limit, fail, status, calls in (
        ("总馆", 2, False, "open_checked", 2),
        ("东馆", 2, False, "closed", 1),
        ("总馆", 2, True, "open_seats_unknown", 2),
        ("总馆", 1, False, "budget", 1),
    ):
        got, events = visit(name, limit, fail)
        assert got == status and len(events) == calls
        print(name, "→", got, [(e["source"], e["answer"] or e["status"]) for e in events])
    print("一个高层动作调用一次三步基线。余座是固定快照，不承诺预约或实时可用性。")
