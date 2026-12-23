"""W09–12 · 真正用 CPU 训练一个小型因果语言模型，再只更新低秩输出头。

只使用本地合成数据。运行：python Experiments/mini_gpt.py --out .runs/demo
重载：python Experiments/mini_gpt.py --load .runs/demo/adapted.pt --prompt 北馆周日
"""
import argparse
import csv
from pathlib import Path

import torch
from torch import nn
import torch.nn.functional as F

BRANCHES = "东南西北新老"
DAYS = "一二三四五六日"
TEXT = "馆周开门闭。是否"
VOCAB = ["<pad>", "<bos>", "<eos>"] + sorted(set(BRANCHES + DAYS + TEXT))
INDEX = {s: i for i, s in enumerate(VOCAB)}
PAD, BOS, EOS = range(3)
CONTEXT, WIDTH, HEADS, RANK = 12, 32, 4, 4


def records(split, adapted=False):
    """固定留出 7 个馆名和星期的组合，模型从未看到这些整句。"""
    result = []
    for d, day in enumerate(DAYS):
        for b, branch in enumerate(BRANCHES):
            held_out = (d % len(BRANCHES) == b)
            if held_out != (split == "valid"):
                continue
            prompt = f"{branch}馆周{day}"
            closed = day in "一日"
            answer = ("否" if closed else "是") if adapted else ("闭馆" if closed else "开门")
            result.append((prompt, answer + "。"))
    return result


def encode(s):
    try:
        return [INDEX[ch] for ch in s]
    except KeyError as err:
        raise ValueError(f"词表不含 {err.args[0]!r}，可输入“北馆周日”") from err


def batch(examples, answer_only=False):
    """输入、标签错一位。标签中 -100 的位置不计入平均交叉熵。"""
    xs, ys = [], []
    for question, answer in examples:
        ids = [BOS] + encode(question + answer) + [EOS]
        x, y = ids[:-1], ids[1:]
        if len(x) > CONTEXT:
            raise ValueError("样本超出位置表")
        if answer_only:
            # 标签从问题的首字符开始。索引 len(question) 恰好是第一个回答字符。
            y[:len(question)] = [-100] * len(question)
        xs.append(x + [PAD] * (CONTEXT - len(x)))
        ys.append(y + [-100] * (CONTEXT - len(y)))
    return torch.tensor(xs), torch.tensor(ys)


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(WIDTH), nn.LayerNorm(WIDTH)
        self.qkv = nn.Linear(WIDTH, WIDTH * 3, bias=False)
        self.proj = nn.Linear(WIDTH, WIDTH, bias=False)
        self.ff = nn.Sequential(nn.Linear(WIDTH, 4 * WIDTH), nn.GELU(),
                                nn.Linear(4 * WIDTH, WIDTH))

    def forward(self, x):
        b, t, d = x.shape
        q, k, v = (z.reshape(b, t, HEADS, d // HEADS).transpose(1, 2)
                   for z in self.qkv(self.ln1(x)).chunk(3, dim=-1))
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True, dropout_p=0.)
        x = x + self.proj(a.transpose(1, 2).reshape(b, t, d))
        return x + self.ff(self.ln2(x))


class LowRankHead(nn.Module):
    """冻结原线性头，增加 B(A(x))。本例 alpha/r=1。"""
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.a = nn.Linear(WIDTH, RANK, bias=False)
        self.b = nn.Linear(RANK, len(VOCAB), bias=False)
        nn.init.zeros_(self.b.weight)

    def forward(self, x):
        return self.base(x) + self.b(self.a(x))


class MiniGPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(len(VOCAB), WIDTH)
        self.pos = nn.Embedding(CONTEXT, WIDTH)
        self.blocks = nn.Sequential(Block(), Block(), nn.LayerNorm(WIDTH))
        self.head = nn.Linear(WIDTH, len(VOCAB), bias=False)

    def forward(self, ids):
        if ids.size(1) > CONTEXT:
            raise ValueError("序列太长")
        x = self.tok(ids) + self.pos(torch.arange(ids.size(1), device=ids.device))
        return self.head(self.blocks(x))

    def attach_adapter(self):
        if isinstance(self.head, LowRankHead):
            raise ValueError("已经安装了适配器")
        self.requires_grad_(False)
        self.head = LowRankHead(self.head)


def loss_of(model, xy):
    x, y = xy
    return F.cross_entropy(model(x).flatten(0, 1), y.flatten(), ignore_index=-100)


@torch.inference_mode()
def loss_parts(model, examples):
    """同一批整句分别测提示与回答。推理时只提供提示，评测时不泄露答案。"""
    x, y = batch(examples)
    _, answer = batch(examples, answer_only=True)
    prompt = y.masked_fill(answer != -100, -100)
    logits = model(x).flatten(0, 1)
    return tuple(F.cross_entropy(logits, t.flatten()).item() for t in (prompt, answer))


@torch.inference_mode()
def generate(model, prompt, limit=6):
    model.eval()
    ids = [BOS] + encode(prompt)
    if len(ids) > CONTEXT:
        raise ValueError("提示超出本实验位置表")
    pieces = []
    for _ in range(limit):
        if len(ids) > CONTEXT:
            break
        next_id = int(model(torch.tensor([ids]))[0, -1].argmax())
        if next_id == EOS:
            break
        pieces.append(VOCAB[next_id])
        ids.append(next_id)
    return "".join(pieces)


@torch.inference_mode()
def exact(model, examples):
    return sum(generate(model, prompt) == answer for prompt, answer in examples)


def fit_stage(model, adapted, steps, history):
    train, valid = records("train", adapted), records("valid", adapted)
    train_xy, valid_xy = batch(train, adapted), batch(valid, adapted)
    params = [p for p in model.parameters() if p.requires_grad]
    phase = "adapter" if adapted else "pretrain"
    print(f"{phase} | 训练 {len(train)} 条，验证 {len(valid)} 条，可训练参数 {sum(p.numel() for p in params):,}")
    opt = torch.optim.AdamW(params, lr=.03 if adapted else .005, weight_decay=.01)
    for step in range(steps + 1):
        if step in {0, 1, steps} or step % 10 == 0:
            model.eval()
            with torch.no_grad():
                tr = loss_of(model, train_xy).item()
                val = loss_of(model, valid_xy).item()
                correct = exact(model, valid)
            p_loss, a_loss = loss_parts(model, valid)
            history.append([phase, step, tr, val, correct, len(valid), p_loss, a_loss])
            if step in {0, 1, steps // 2, steps}:
                print(f"  step={step:3d} 训练={tr:.4f} 验证={val:.4f} "
                      f"整句匹配={correct}/{len(valid)}  东馆周日 → {generate(model, '东馆周日')}")
        if step == steps:
            break
        model.train()
        opt.zero_grad(set_to_none=True)
        loss = loss_of(model, train_xy)
        if not torch.isfinite(loss):
            raise ArithmeticError("出现非有限损失")
        loss.backward()
        nn.utils.clip_grad_norm_(params, max_norm=1.)
        opt.step()


def save(model, path):
    torch.save({"vocab": VOCAB, "adapted": isinstance(model.head, LowRankHead),
                "weights": model.state_dict()}, path)


def reload_model(path):
    saved = torch.load(path, map_location="cpu", weights_only=True)
    if saved["vocab"] != VOCAB:
        raise ValueError("本地权重词表与当前词表不一致")
    model = MiniGPT()
    if saved["adapted"]:
        model.attach_adapter()
    model.load_state_dict(saved["weights"])
    return model.eval()


def run(seed=7, steps=100, adapt_steps=80, out=None):
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    if out:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        if any((out / name).exists() for name in ("base.pt", "adapted.pt", "metrics.csv")):
            raise FileExistsError("已有实验记录，请改用新的 --out 路径，或省略 --out 只在内存训练")
    history = []
    model = MiniGPT()
    fit_stage(model, False, steps, history)
    if out:
        save(model, out / "base.pt")
    if adapt_steps:
        base = [(p, p.detach().clone()) for p in model.parameters()]
        query, _ = batch(records("valid"))
        before = model(query).detach()
        model.attach_adapter()
        torch.testing.assert_close(before, model(query))
        fit_stage(model, True, adapt_steps, history)
        assert all(torch.equal(p, old) for p, old in base)
        print("通过：原权重逐项未变。适配后的旧格式匹配", exact(model, records("valid")), "/ 7")
        if out:
            save(model, out / "adapted.pt")
    if out:
        with (out / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["phase", "step", "train_nll", "valid_nll", "exact", "n",
                             "valid_prompt_nll", "valid_answer_nll"])
            writer.writerows(history)
        path = out / ("adapted.pt" if adapt_steps else "base.pt")
        clone = reload_model(path)
        x, _ = batch(records("valid"))
        torch.testing.assert_close(clone(x), model(x))
        print(f"重载通过。推理权重与记录位于 {out}。")
    print("数据为虚构的同规则组合，不能据此推断现实问答能力。")
    return model, history


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default=7, type=int)
    parser.add_argument("--steps", default=100, type=int)
    parser.add_argument("--adapt-steps", default=80, type=int)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--load", type=Path)
    parser.add_argument("--prompt", default="北馆周日")
    args = parser.parse_args()
    if args.steps < 0 or args.adapt_steps < 0:
        parser.error("训练步数不能为负")
    try:
        if args.load:
            torch.set_num_threads(1)
            print(args.prompt, "→", generate(reload_model(args.load), args.prompt))
        else:
            run(args.seed, args.steps, args.adapt_steps, args.out)
    except (ValueError, FileExistsError, FileNotFoundError) as err:
        parser.error(str(err))
