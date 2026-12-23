"""W23 · 把任务结果、引用、停止状态与耗时拆开报告。标准库。"""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from math import ceil

from library_agent import CASES, DEFAULT_DATE, respond


def run_suite(cases, repeats=20):
    if not cases or not 1 <= repeats <= 1000:
        raise ValueError("用例不能为空，重复次数在 1 到 1000 之间")
    successful = sources = relevant = safe_stop = 0
    delays, errors, states = [], [], Counter()
    for i, row in enumerate(cases, 1):
        args = (row["q"], row.get("at", DEFAULT_DATE), row.get("budget", 3), row.get("fail", False))
        got = respond(*args)
        states[got["status"]] += 1
        match = all(got[k] == row.get(k, "") for k in ("status", "answer", "source"))
        successful += match
        if not match:
            errors.append({"case": i, "expected": row["status"], "observed": got["status"],
                           "source": got["source"], "answer": got["answer"]})
        if row["status"] == "answered":
            relevant += 1
            sources += bool(got["source"] and got["source"] == row.get("source"))
        else:
            safe_stop += match
        for _ in range(repeats):
            before = perf_counter_ns()
            respond(*args)
            delays.append((perf_counter_ns() - before) / 1e6)
    delays.sort()
    return {"exact": [successful, len(cases)], "source_match": [sources, relevant],
            "stop_match": [safe_stop, len(cases) - relevant], "observed_status": dict(states),
            "latency_ms_baseline_only": {"calls": len(delays), "median": round(median(delays), 5),
                                         "p95": round(delays[ceil(.95 * len(delays)) - 1], 5)},
            "errors": errors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="可选，传入自己的 JSON 用例列表")
    parser.add_argument("--repeats", type=int, default=20)
    args = parser.parse_args()
    data = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else CASES
    metrics = run_suite(data, args.repeats)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(metrics["errors"])))
