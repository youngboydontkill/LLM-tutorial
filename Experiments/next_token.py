"""第 1 讲 · 用七条虚构记录看懂下一词预测。只依赖 Python 标准库。

在项目根目录运行：
python Experiments/next_token.py --prompt "周日 图书馆" --context 1 --temperature 1
python Experiments/next_token.py --prompt "周日 图书馆" --context 2 --trials 10000
"""

import argparse
from collections import Counter, defaultdict
import math
import random

CORPUS = (
    "周二 图书馆 开门 到 五点",
    "周三 图书馆 开门 到 五点",
    "周四 图书馆 开门 到 五点",
    "周六 图书馆 开门 到 八点",
    "周日 图书馆 闭馆",
    "周一 图书馆 闭馆",
    "假日 图书馆 待定",
)
END = "<EOS>"


def fit(sentences=CORPUS, context=1):
    """遍历相邻窗口。例如 ('图书馆',) -> Counter(开门=4, 闭馆=2, 待定=1)。"""
    if context < 1:
        raise ValueError("context 必须至少是 1")
    table = defaultdict(Counter)
    for sentence in sentences:
        tokens = sentence.split() + [END]
        for i in range(context, len(tokens)):
            history = tuple(tokens[i - context:i])
            table[history][tokens[i]] += 1
    return dict(table)


def distribution(counts, temperature=1.0):
    """正计数作对数后当作 logits。T=0 单独约定为贪心，平局取首次出现者。"""
    if not counts or any(n <= 0 for n in counts.values()):
        raise ValueError("计数表必须非空且每个计数都为正")
    if not math.isfinite(temperature) or temperature < 0:
        raise ValueError("温度必须是非负有限数")
    scores = {word: math.log(n) for word, n in counts.items()}
    if temperature == 0:
        best = max(scores, key=scores.get)
        return {word: float(word == best) for word in scores}
    peak = max(scores.values())
    weights = {w: math.exp((z - peak) / temperature) for w, z in scores.items()}
    total = sum(weights.values())
    return {w: value / total for w, value in weights.items()}


def draw(probs, rng):
    """把 [0, 1) 按概率切成几段，一个随机数落在哪一段就选谁。"""
    u = rng.random()
    boundary = 0.0
    for word, prob in probs.items():
        boundary += prob
        if u < boundary:
            return word, u
    return next(w for w in reversed(probs) if probs[w] > 0), u  # 舍入保护


def generate(prompt, context, temperature, seed, limit=12):
    """只观察末尾 context 个词。无匹配时显式报错，不伪造预测。"""
    if context not in (1, 2) or not prompt.split() or limit < 1:
        raise ValueError("请输入非空前缀，窗口选 1 或 2，步数必须为正")
    table = fit(context=context)
    tokens = prompt.split()
    rng = random.Random(seed)
    trace = []
    for _ in range(limit):
        key = tuple(tokens[-context:])
        if key not in table:
            raise ValueError(f"没有见过窗口 {key}。请试“周日 图书馆”，注意中间的空格。")
        probs = distribution(table[key], temperature)
        word, u = draw(probs, rng)
        trace.append((key, table[key], probs, word, u))
        if word == END:
            break
        tokens.append(word)
    return " ".join(tokens), trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", default="周日 图书馆")
    parser.add_argument("--context", type=int, choices=(1, 2), default=1)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--trials", type=int, default=1000)
    args = parser.parse_args()
    if not 0 <= args.trials <= 1_000_000:
        parser.error("trials 应在 0 和 1000000 之间")
    try:
        result, trace = generate(args.prompt, args.context, args.temperature, args.seed)
    except ValueError as err:
        parser.error(str(err))
    print(f"七条虚构记录 | 窗口={args.context} | 温度={args.temperature:g} | 种子={args.seed}")
    for i, (key, counts, probs, word, u) in enumerate(trace, start=1):
        print(f"\n第 {i} 步 · 看到「{' '.join(key)}」")
        for token, prob in probs.items():
            n = counts[token]
            print(f"  {token:<6}  计数 {n}  logit {math.log(n):.4f}  概率 {prob:7.2%}  "
                  + "■" * round(prob * 24))
        print(f"  随机数 {u:.4f} → {word}")
    print(f"\n生成：{result}")
    matching = [row for row in CORPUS if (row + " ").startswith(" ".join(args.prompt.split()) + " ")]
    if matching:
        print("对照记录：" + " / ".join(matching))
    else:
        print("原始记录中没有这条完整前缀。请注意局部窗口的局限。")
    if args.trials:
        first = trace[0][2]
        rng = random.Random(args.seed)
        counts = Counter(draw(first, rng)[0] for _ in range(args.trials))
        print(f"\n每次回到同一个前缀，独立重抽第一个词 {args.trials} 次")
        for word, prob in first.items():
            print(f"  {word}  理论 {prob:.2%}  观察 {counts[word] / args.trials:.2%}")


if __name__ == "__main__":
    main()
