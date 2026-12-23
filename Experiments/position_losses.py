"""W11 · 逐位置定位验证损失的反弹。CPU 重训两个种子，不保存权重。"""
from contextlib import redirect_stdout
import io

import torch
from torch.nn.functional import cross_entropy
from mini_gpt import run, records, batch


@torch.inference_mode()
def losses(model):
    x, y = batch(records("valid"))
    positions = cross_entropy(model(x).transpose(1, 2), y, reduction="none",
                              ignore_index=-100)
    n = (y != -100).sum(0)
    return (positions.sum(0)[n > 0] / n[n > 0]).tolist()


def compare(seed):
    print(f"种子 {seed} | 馆名首字、馆、周、星期、状态1、状态2、句号、EOS")
    result = []
    for step in (50, 100):
        with redirect_stdout(io.StringIO()):
            model, rows = run(seed, step, 0)
        parts = losses(model)
        assert len(parts) == 8
        assert abs(sum(parts)/8 - rows[-1][3]) < 1e-5
        print(f"{step:3d} 步", " ".join(f"{x:.5f}" for x in parts))
        result.append(parts)
    delta = [b-a for a, b in zip(*result)]
    print("各位置对整句平均 NLL 变化量的贡献", [round(d/8, 5) for d in delta])
    return delta


if __name__ == "__main__":
    for seed in (7, 11):
        compare(seed)
