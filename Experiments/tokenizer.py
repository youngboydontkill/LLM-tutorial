"""W06 · 字符级 BPE 教学版。保留空白，训练合并表后再按原顺序应用。"""
from collections import Counter
from next_token import CORPUS

TRAIN = tuple(s.replace(" ", "") for s in CORPUS)


def merge(tokens, pair):
    result = []
    i = 0
    while i < len(tokens):
        if i + 1 < len(tokens) and (tokens[i], tokens[i+1]) == pair:
            result.append("".join(pair))
            i += 2
        else:
            result.append(tokens[i])
            i += 1
    return result


def fit(sentences=TRAIN, steps=6):
    rows = [list(s) for s in sentences]
    vocab = sorted({ch for row in rows for ch in row})
    pairs = []
    for _ in range(steps):
        counts = Counter(pair for row in rows for pair in zip(row, row[1:]))
        if not counts:
            break
        pair, n = counts.most_common(1)[0]  # 同频时按语料首次出现的顺序
        if n < 2:
            break
        pairs.append(pair)
        piece = "".join(pair)
        if piece not in vocab:
            vocab.append(piece)
        rows = [merge(row, pair) for row in rows]
    return vocab, pairs


def tokenize(text, pairs):
    tokens = list(text)
    for pair in pairs:
        tokens = merge(tokens, pair)
    return tokens


def encode(text, vocab, pairs):
    ids = {s: i for i, s in enumerate(vocab)}
    tokens = tokenize(text, pairs)
    unknown = [s for s in tokens if s not in ids]
    if unknown:
        raise ValueError(f"未登录片段 {unknown}。这是按已知字符建表的教学版。")
    return [ids[t] for t in tokens]


def decode(ids, vocab):
    if any(i < 0 or i >= len(vocab) for i in ids):
        raise ValueError("ID 超出词表")
    return "".join(vocab[i] for i in ids)


def demo():
    for steps in (0, 2, 6):
        vocab, pairs = fit(steps=steps)
        total = sum(len(encode(row, vocab, pairs)) for row in TRAIN)
        print(f"合并 {steps} 轮，词表 {len(vocab)}，语料共 {total} 个 token")
        print("规则", pairs)
        sentence = "周日图书馆闭馆"
        ids = encode(sentence, vocab, pairs)
        print(tokenize(sentence, pairs), ids, "还原", decode(ids, vocab))
        assert all(decode(encode(row, vocab, pairs), vocab) == row for row in TRAIN)
    try:
        encode("周五图书馆休息", vocab, pairs)
    except ValueError as err:
        print("预期边界：", err)
    # 同一个字符在后面的影响随着距离发生怎样的变化？
    for steps in (1, 4, 8):
        print(f"简化循环状态乘 0.5 传递 {steps} 步，起始差异变为 {0.5**steps:.6f}")


if __name__ == "__main__":
    demo()
