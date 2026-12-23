"""W05 · 用 PyTorch 对照第 4 周自己写的梯度，观察梯度如何累加。"""
import torch
from torch.nn import functional as F

from foundations import XOR, initial, loss_and_grad


def objective(params):
    data = torch.tensor(XOR, dtype=params.dtype)
    x, labels = data[:, :2], data[:, 2]
    layer = params[:9].view(3, 3)  # 每一行对应一个隐藏单元
    h = torch.tanh(x @ layer[:, :2].T + layer[:, 2])
    logits = h @ params[9:12] + params[12]
    return F.binary_cross_entropy_with_logits(logits, labels)


def verify():
    torch.set_num_threads(1)
    p = torch.tensor(initial(), dtype=torch.float64, requires_grad=True)
    loss, manual = loss_and_grad(p.tolist())
    y = objective(p)
    assert abs(loss - y.item()) < 1e-12
    y.backward()
    expected = torch.tensor(manual, dtype=p.dtype)
    torch.testing.assert_close(p.grad, expected, rtol=0, atol=1e-12)
    print("手算与自动微分的最大差", (p.grad - expected).abs().max().item())
    # 新的前向产生新的计算图，同一个参数的梯度缓冲区仍然存在。
    objective(p).backward()
    torch.testing.assert_close(p.grad, 2 * expected)
    print("第二次反传且未清零，梯度变为原先的两倍")
    opt = torch.optim.SGD([p], lr=.5)
    for _ in range(500):
        opt.zero_grad(set_to_none=True)
        loss_tensor = objective(p)
        loss_tensor.backward()
        opt.step()
    final = objective(p).item()
    print(f"初始损失 {loss:.6f} → 训练 500 步后 {final:.6f}")
    assert final < 0.05


if __name__ == "__main__":
    verify()
