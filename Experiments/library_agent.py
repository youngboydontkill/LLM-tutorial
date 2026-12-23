"""W17–24 · 虚构图书馆。离线可审计基线，标准库即可运行。

默认是规则路由和抽取式答案，不调用语言模型。open_models.py 可加入真实向量或模型。
"""
import argparse
from collections import Counter
from datetime import date
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "library_data.json").read_text(encoding="utf-8"))
CASES = json.loads((HERE / "library_cases.json").read_text(encoding="utf-8"))
DEFAULT_DATE = "2026-12-20"  # 固定场景快照，不读取今天的系统日期
BRANCHES = ("总馆", "东馆")
TERMS = {"sunday": ("周日", "星期天", "星期日", "礼拜天"),
         "returns": ("还书", "归还", "退书"),
         "print": ("打印", "印文件"),
         "seats": ("座位", "空位", "余座", "还有几席")}
SEAT_TOOL = {"name": "read_seats", "description": "查询指定馆在演示快照的余座，不预约。",
             "inputSchema": {"type": "object", "properties": {
                 "branch": {"type": "string", "enum": list(BRANCHES)}},
                 "required": ["branch"], "additionalProperties": False}}


def intent(query):
    topics = [topic for topic, words in TERMS.items() if any(w in query for w in words)]
    return topics[0] if len(topics) == 1 else "ambiguous" if topics else "unknown"


def current(doc, at):
    point = date.fromisoformat(at)
    return date.fromisoformat(doc["start"]) <= point < date.fromisoformat(doc["end"])


def visible_docs(branch, at=DEFAULT_DATE, docs=None):
    source = DATA if docs is None else docs
    return [d for d in source if d["branch"] == branch and d.get("trusted", True)
            and current(d, at)]


def grams(text):
    """字符一元、二元组。保留重数。"""
    text = "".join(re.findall(r"[\w]", text.lower()))
    return Counter(list(text) + [text[i:i+2] for i in range(len(text) - 1)])


def lexical(query, docs):
    """基于 IDF 加权字符计数的余弦打分，没有使用语义模型。"""
    rows = [grams(d["text"]) for d in docs]
    df = Counter(g for row in rows for g in row)
    def vector(row):
        raw = {k: n * (1 + math.log((1 + len(rows)) / (1 + df[k]))) for k, n in row.items()}
        size = math.sqrt(sum(v * v for v in raw.values())) or 1.
        return {k: v / size for k, v in raw.items()}
    q = vector(grams(query))
    return [sum(v * q.get(k, 0.) for k, v in vector(row).items()) for row in rows]


def ranking(scores):
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))


def rrf(*orders, k=60):
    """按名次融合不同的完整排序，名次从 1 起算。"""
    fused = Counter()
    for order in orders:
        for position, idx in enumerate(order, 1):
            fused[idx] += 1. / (k + position)
    return sorted(fused, key=lambda i: (-fused[i], i))


def search(query, docs, dense=None):
    if not docs:
        return []
    sparse_order = ranking(lexical(query, docs))
    if dense is None:
        order = sparse_order
    else:
        semantic = ranking(dense(query, [d["text"] for d in docs]))
        order = rrf(sparse_order, semantic)
    return [docs[i] for i in order]


def call_tool(name, args, fail=False):
    """工具入口始终做独立校验，即使上游声称已校验。"""
    if name != SEAT_TOOL["name"] or type(args) is not dict or set(args) != {"branch"}:
        raise ValueError("未知工具或参数")
    if args["branch"] not in BRANCHES:
        raise ValueError("馆名不在演示范围内")
    if fail:
        raise TimeoutError("模拟超时")
    return {"总馆": (3, "TOOL-C"), "东馆": (0, "TOOL-E")}[args["branch"]]


def respond(query, at=DEFAULT_DATE, budget=3, fail=False, docs=None, dense=None, planner=None):
    """三个可记录步骤，返回固定结构。at 是周规则的版本时点，余座只支持默认快照。"""
    trace = []

    def result(status, answer="", source=""):
        return {"status": status, "answer": answer, "source": source, "trace": trace}

    date.fromisoformat(at)
    if budget < 1:
        return result("budget")
    hits = [b for b in BRANCHES if b in query]
    trace.append({"action": "route", "branches": hits})
    if any(word in query for word in ("预约", "预订", "取消", "删除", "修改")):
        return result("blocked")
    if len(hits) != 1:
        return result("clarify")
    branch = hits[0]
    topic = intent(query)
    if topic == "ambiguous":
        return result("clarify")
    if topic == "unknown":
        return result("unknown")
    if budget < 2:
        return result("budget")
    required = "read_seats" if topic == "seats" else "retrieve"
    action = planner(query) if planner else required
    trace[0]["proposed"] = action
    if action != required:
        return result("blocked")  # 模型提议与允许的只读能力不符
    if action == "read_seats":
        if at != DEFAULT_DATE:
            return result("unavailable")
        trace.append({"action": action, "branch": branch})
        try:
            count, source = call_tool(action, {"branch": branch}, fail=fail)
        except TimeoutError:
            return result("unavailable")
        if budget < 3:
            return result("budget")
        trace.append({"action": "verify", "count": count})
        return result("answered", f"剩余 {count} 席", source)
    available = visible_docs(branch, at, docs)
    ordered = search(query, available, dense=dense)
    trace.append({"action": "retrieve", "ids": [d["id"] for d in ordered]})
    if budget < 3:
        return result("budget")
    # 所有可见记录参与冲突检查，候选限制为前 3 条。topic 是人工标注。
    matches = [doc for doc in ordered if doc["topic"] == topic]
    trace.append({"action": "verify", "matched": len(matches)})
    if len({d["answer"] for d in matches}) > 1:
        return result("conflict")
    if not matches or matches[0] not in ordered[:3] or not matches[0]["answer"]:
        return result("unknown")
    doc = matches[0]
    return result("answered", doc["answer"], doc["id"])


def evaluate(dense=None):
    ok = 0
    for i, case in enumerate(CASES, 1):
        reply = respond(case["q"], case.get("at", DEFAULT_DATE), case.get("budget", 3),
                        case.get("fail", False), dense=dense)
        passed = all(reply[k] == case.get(k, "") for k in ("status", "answer", "source"))
        ok += int(passed)
        print(f"{i:02} {'PASS' if passed else 'FAIL'} {case['q']} → "
              f"{reply['status']} {reply['answer']} {reply['source']}")
    print(f"{ok}/{len(CASES)} 教学回归样例通过，不能外推到开放域。")
    return ok == len(CASES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="总馆周日开门吗")
    parser.add_argument("--at", default=DEFAULT_DATE, help="查询周规则的版本日期，YYYY-MM-DD")
    parser.add_argument("--budget", type=int, default=3)
    parser.add_argument("--tool-fails", action="store_true")
    parser.add_argument("--eval", action="store_true")
    args = parser.parse_args()
    if args.eval:
        raise SystemExit(0 if evaluate() else 1)
    try:
        reply = respond(args.query, args.at, args.budget, args.tool_fails)
    except ValueError as err:
        parser.error(str(err))
    print(json.dumps(reply, ensure_ascii=False, indent=2))
