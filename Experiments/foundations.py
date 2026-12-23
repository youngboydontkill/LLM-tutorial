"""W02–04 · 纯 Python，先用数值实验确认链式法则，再训练一个异或网络。"""
import argparse
import math
import random


def dot(a, b):
    if len(a) != len(b):
        raise ValueError("点积需要等长向量")
    return sum(x * y for x, y in zip(a, b))


def matmul(a, b):
    if not a or not b or not b[0] or any(len(row) != len(b) for row in a):
        raise ValueError("形状应为 [m,k] 与 [k,n]")
    if any(len(row) != len(b[0]) for row in b):
        raise ValueError("矩阵每一行应等长")
    return [[dot(row, col) for col in zip(*b)] for row in a]


def basics():
    x = [[1, 2], [0, 1]]
    w = [[2, 0, 1], [-1, 3, 2]]
    y = matmul(x, w)
    assert y == [[0, 6, 5], [-1, 3, 2]]
    print("X @ W =", y, "形状 2 × 3")
    print("方向对比：与 [3,4] 的余弦分别为")
    for v in ([6, 8], [4, -3], [-3, -4]):
        print(v, dot([3, 4], v) / (5 * math.sqrt(dot(v, v))))
    print("真实目标概率由 1/2 降到 1/4，负对数损失为",
          round(-math.log(.5), 4), "→", round(-math.log(.25), 4))


def sigmoid(z):
    # 两个等价写法，避免 exp 的正指数过大。
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1 + exp_z)


def bce(z, y):
    """二分类的负对数似然。输入是 logit 而非概率。"""
    return max(z, 0.0) - z * y + math.log1p(math.exp(-abs(z)))


def logistic(lr=.5, epochs=30, verbose=True):
    # 负值表示离闭馆尚早，正值表示已经过了闭馆时刻。仅为演示。
    train = [(-2., 0), (-1., 0), (1., 1), (2., 1)]
    valid = [(-.5, 0), (.5, 1)]
    w = 0.
    history = []
    for step in range(epochs + 1):
        loss = sum(bce(w * x, y) for x, y in train) / len(train)
        val_loss = sum(bce(w * x, y) for x, y in valid) / len(valid)
        grad = sum((sigmoid(w * x) - y) * x for x, y in train) / len(train)
        history.append((w, grad, loss, val_loss))
        if verbose and step in {0, 1, 2, 10, epochs}:
            print(f"step={step:3d} w={w:.5f} 梯度={grad:.5f} "
                  f"训练={loss:.5f} 验证={val_loss:.5f}")
        w -= lr * grad
    return history


XOR = [(0., 0., 0.), (0., 1., 1.), (1., 0., 1.), (1., 1., 0.)]


def initial(seed=7):
    # 参数排布：[u1,v1,b1,u2,v2,b2,u3,v3,b3, a1,a2,a3,c]。
    rng = random.Random(seed)
    return [rng.uniform(-1, 1) for _ in range(13)]


def forward(params, x1, x2):
    hidden = [math.tanh(params[i] * x1 + params[i + 1] * x2 + params[i + 2])
              for i in (0, 3, 6)]
    z = dot(hidden, params[9:12]) + params[12]
    return hidden, z


def loss_and_grad(params):
    """四个样本共享同一组参数。先累加梯度，再除以样本数。"""
    loss = 0.
    g = [0.] * len(params)
    for x1, x2, y in XOR:
        h, z = forward(params, x1, x2)
        loss += bce(z, y)
        dz = sigmoid(z) - y
        for j in range(3):
            g[9 + j] += dz * h[j]                      # 输出权重
            da = dz * params[9 + j] * (1 - h[j]**2)  # tanh 之前
            g[3 * j] += da * x1
            g[3 * j + 1] += da * x2
            g[3 * j + 2] += da
        g[12] += dz
    return loss / len(XOR), [v / len(XOR) for v in g]


def gradient_check(params, eps=1e-5):
    _, grad = loss_and_grad(params)
    errors = []
    for i, analytic in enumerate(grad):
        left, right = params.copy(), params.copy()
        left[i] -= eps
        right[i] += eps
        numeric = (loss_and_grad(right)[0] - loss_and_grad(left)[0]) / (2 * eps)
        errors.append(abs(numeric - analytic))
    return max(errors)


def train_xor(lr=.5, epochs=500, seed=7, verbose=True):
    params = initial(seed)
    error = gradient_check(params)
    if verbose:
        print(f"13 个参数的最大梯度误差 {error:.3e}")
    assert error < 1e-6
    for step in range(epochs + 1):
        loss, grad = loss_and_grad(params)
        if verbose and step in {0, 1, 50, 100, epochs}:
            print(f"step={step:4d} 交叉熵={loss:.6f}")
        if step < epochs:
            params = [p - lr * d for p, d in zip(params, grad)]
    probs = [sigmoid(forward(params, x, y)[1]) for x, y, _ in XOR]
    if verbose:
        print("顺序 00、01、10、11，预测为 1 的概率", [round(p, 4) for p in probs])
        print("只检验了四个训练点的拟合能力。")
    return params, probs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", nargs="?", choices=["math", "linear", "xor", "all"], default="all")
    parser.add_argument("--lr", type=float, default=.5)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if not math.isfinite(args.lr) or not 0 <= args.lr <= 100:
        parser.error("学习率应在 0 到 100 之间")
    if args.lab in ("math", "all"):
        basics()
    if args.lab in ("linear", "all"):
        logistic(lr=args.lr)
    if args.lab in ("xor", "all"):
        train_xor(lr=args.lr, seed=args.seed)
