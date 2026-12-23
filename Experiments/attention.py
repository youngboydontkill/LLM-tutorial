"""W07–08 · 因果注意力的小数值示例，默认只用标准库。--compare 开启 NumPy 与 PyTorch 对照。"""
import argparse
import math

from foundations import dot, matmul

# 从 Q、K、V 投影的结果开始。前两行为手算例子，第三行用来测试未来泄漏。
Q = [[1., 0.], [math.sqrt(2), 0.], [1., 1.]]
K = [[math.log(2), 0.], [0., 1.], [4., 2.]]
V = [[3., 0.], [0., 3.], [9., 9.]]


def attention(q, k, v, causal=True):
    if not q or len(q) != len(k) or len(k) != len(v) or not q[0]:
        raise ValueError("本例要求 Q、K、V 的位置数相同且非空")
    d = len(q[0])
    weights = []
    for i, query in enumerate(q):
        scores = [dot(query, key) / math.sqrt(d) if not causal or j <= i else -math.inf
                  for j, key in enumerate(k)]
        peak = max(scores)
        exp = [math.exp(z - peak) for z in scores]
        weights.append([x / sum(exp) for x in exp])
    return weights, matmul(weights, v)


def compare():
    import numpy as np
    import torch
    import torch.nn.functional as F
    q, k, v = (np.array(a, dtype=np.float64) for a in (Q, K, V))
    scores = q @ k.T / math.sqrt(q.shape[-1])
    visible = np.tri(len(q), dtype=bool)
    scores = np.where(visible, scores, -np.inf)
    probs = np.exp(scores - scores.max(axis=-1, keepdims=True))
    probs /= probs.sum(axis=-1, keepdims=True)
    _, answer = attention(Q, K, V)
    np.testing.assert_allclose(probs @ v, answer, atol=1e-12, rtol=0)
    # 在前面增加 batch=1 与 heads=1 两个轴。
    tensors = [torch.tensor(a)[None, None] for a in (q, k, v)]
    result = F.scaled_dot_product_attention(*tensors, is_causal=True, dropout_p=0.)
    np.testing.assert_allclose(result[0, 0].numpy(), answer, atol=1e-12, rtol=0)
    print("通过：纯 Python、NumPy 和 PyTorch 三种因果注意力输出一致")


def demo():
    weights, out = attention(Q, K, V)
    for i, (row, vec) in enumerate(zip(weights, out)):
        print(f"位置 {i+1}", "权重", [round(w, 5) for w in row],
              "输出", [round(y, 5) for y in vec])
        assert abs(sum(row) - 1) < 1e-12 and all(w == 0 for w in row[i+1:])
    assert math.isclose(out[1][0], 2.) and math.isclose(out[1][1], 1.)
    other = V[:2] + [[99., -99.]]
    assert attention(Q, K, other)[1][:2] == out[:2]
    leaking = attention(Q, K, V, causal=False)[1][1]
    print("关掉掩码后，第 2 个位置的输出", [round(y, 5) for y in leaking])
    assert leaking != attention(Q, K, other, causal=False)[1][1]
    print("通过：改变未来 V，开启因果掩码时前两行不变，关闭后受到影响")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    demo()
    if args.compare:
        compare()
