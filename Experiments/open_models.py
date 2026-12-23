"""真实本地模型实验：BGE 检索对照、Qwen 生成、证据问答、两动作路由和秩一适配。

所有推理只读本地权重。先按 open_models.md 准备权重。
"""
import argparse
import json
import mmap
import os
import re
from pathlib import Path
import warnings

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
import torch
import torch.nn.functional as F
from torch import nn
from transformers import AutoTokenizer, AutoModel, Qwen2ForCausalLM, AutoConfig
from safetensors.torch import load_file, save_file
from safetensors import safe_open
from transformers.models.qwen2.modeling_qwen2 import Qwen2RotaryEmbedding

from fetch_models import ROOT, REPOS
from library_agent import (DEFAULT_DATE, visible_docs, search, lexical, ranking, rrf,
                           respond, evaluate, intent)

# 对照用固定样例，限定为默认时点的总馆。下列文本不参与低秩训练。
PARAPHRASES = [
    ("总馆周日几点开门", "C-NEW"), ("礼拜天能来吗", "C-NEW"),
    ("星期天的营业时段", "C-NEW"), ("哪里还书", "C-RETURN"),
    ("借来的读物要送回去放在哪", "C-RETURN"), ("放回借阅资料的箱子", "C-RETURN"),
    ("打印机位置", "C-PRINT"), ("我想把电子文档变成纸质版，该去哪里", "C-PRINT"),
    ("哪一层能把文件印出来", "C-PRINT"),
]
ROUTE_PROMPT = ("你是图书馆查询路由器。选择下一步动作。"
                "A 表示查公告，包括周日开放、还书地点、打印机。"
                "B 表示调用只读工具，查询此刻的余座。仅输出一个字母 A 或 B。")
TRAIN = [
    ("总馆周日开门吗", 0), ("总馆哪里可以还书", 0), ("东馆星期天开吗", 0),
    ("总馆能打印吗", 0), ("东馆如何归还图书", 0), ("总馆周日几点关门", 0),
    ("东馆有几个空位", 1), ("总馆还有座位吗", 1), ("东馆查一下余座", 1),
    ("总馆有多少空位", 1), ("现在东馆座位还剩多少", 1), ("现在总馆剩几席", 1),
]
VALID = [
    ("东馆周日开门吗", 0), ("总馆还书箱在哪里", 0), ("总馆打印机在哪", 0),
    ("总馆礼拜天的开放时间", 0), ("总馆空位还有吗", 1), ("东馆现在还有几个座位", 1),
    ("总馆余座有多少", 1), ("东馆座位还剩几席", 1),
]


def check_dir(key):
    directory = ROOT / key
    if not (directory / "model.safetensors").is_file():
        raise SystemExit(f"缺少 {key}。准备命令：python Experiments/fetch_models.py {key}")
    return directory


class Dense:
    def __init__(self):
        folder = check_dir("bge")
        self.tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
        self.model = AutoModel.from_pretrained(folder, use_safetensors=True,
                                              local_files_only=True).eval()

    @torch.inference_mode()
    def __call__(self, query, passages):
        if not passages:
            return []
        texts = ["为这个句子生成表示以用于检索相关文章：" + query, *passages]
        inputs = self.tokenizer(texts, padding=True, truncation=True,
                                max_length=512, return_tensors="pt")
        vectors = self.model(**inputs).last_hidden_state[:, 0]
        vectors = F.normalize(vectors, dim=-1)
        return (vectors[1:] @ vectors[0]).tolist()


def compare_search():
    encoder = Dense()
    docs = visible_docs("总馆")
    totals = [0, 0, 0]
    print("问题 | 正确文档 | 字符 | BGE | RRF")
    for q, truth in PARAPHRASES:
        a = ranking(lexical(q, docs))
        b = ranking(encoder(q, [d["text"] for d in docs]))
        choices = [docs[order[0]]["id"] for order in (a, b, rrf(a, b))]
        print(" | ".join([q, truth, *choices]))
        for idx, name in enumerate(choices):
            totals[idx] += int(name == truth)
    print(f"首位命中数 {totals} / {len(PARAPHRASES)}，只代表固定的三篇候选与九道题。")


def frozen_qwen(folder):
    """固定版本的只读加载器。用 safetensors 检查布局，不把所有权重再复制到分页文件。"""
    config = AutoConfig.from_pretrained(folder, local_files_only=True)
    path = folder / "model.safetensors"
    with torch.device("meta"):
        model = Qwen2ForCausalLM(config)
    model.requires_grad_(False)
    with path.open("rb") as stream, safe_open(str(path), framework="pt", backend="pread") as info:
        mapped = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
        header_end = 8 + int.from_bytes(mapped[:8], "little")
        if header_end > min(len(mapped), 4 * 2**20):
            raise ValueError("权重头部无效")
        header = json.loads(mapped[8:header_end])
        state = {}
        for key in info.keys():
            spec = header[key]
            start, end = spec["data_offsets"]
            if (spec["dtype"] != "BF16" or spec["shape"] != info.get_slice(key).get_shape()
                    or not 0 <= start < end <= len(mapped) - header_end or (end-start) % 2):
                raise ValueError("仅支持本课固定的 BF16 权重")
            # 所有映射均为只读。绝不在原模型上做参数更新、精度转换或合并权重。
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="The given buffer is not writable.*")
                state[key] = torch.frombuffer(mapped, dtype=torch.bfloat16,
                                              offset=header_end+start, count=(end-start)//2
                                              ).view(spec["shape"])
    state["lm_head.weight"] = state["model.embed_tokens.weight"]
    model.load_state_dict(state, strict=True, assign=True)
    model.model.rotary_emb = Qwen2RotaryEmbedding(config, device="cpu")
    model.tie_weights()
    model.eval()
    assert not any(p.requires_grad or p.is_meta for p in model.parameters())
    assert not any(b.is_meta for b in model.buffers())
    return model


class Qwen:
    def __init__(self):
        folder = check_dir("qwen")
        self.tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True,
                                                       padding_side="right")
        self.model = frozen_qwen(folder)
        self.model.requires_grad_(False)
        ab = [self.tokenizer.encode(s, add_special_tokens=False) for s in ("A", "B")]
        if any(len(x) != 1 for x in ab):
            raise ValueError("动作必须各对应一个 token")
        self.action_rows = self.model.lm_head.weight[[x[0] for x in ab]].float()

    def render(self, question, instruction):
        return self.tokenizer.apply_chat_template(
            [{"role": "system", "content": instruction}, {"role": "user", "content": question}],
            tokenize=False, add_generation_prompt=True)

    @torch.inference_mode()
    def trace(self, question):
        """同一条真实提示追踪到第一个词，再对照两种第二步计算。"""
        ids = self.tokenizer.encode(question, add_special_tokens=False)
        print("问题", question)
        print("原始输入 ID", ids)
        print("按单个 ID 解码（个别片段可能是未完成的字节）",
              [self.tokenizer.decode([i]) for i in ids])
        prompt = self.render(question, "你是图书馆助手。请用中文简短回答。")
        x = self.tokenizer(prompt, add_special_tokens=False, return_tensors="pt").input_ids
        if x.size(1) > 512:
            raise ValueError("教学实验的提示限定在 512 tokens 内")
        out = self.model(input_ids=x, output_hidden_states=True,
                         use_cache=True, logits_to_keep=1)
        print("含模板与指令的输入", tuple(x.shape), "嵌入", tuple(out.hidden_states[0].shape))
        print("末层表示", tuple(out.hidden_states[-1].shape), "末位分数", tuple(out.logits.shape))
        z = out.logits[0, -1].float()
        assert torch.isfinite(z).all()
        p = z.double().softmax(dim=-1)
        print("词表概率和，FP32 与 FP64", z.softmax(dim=-1).sum().item(), p.sum().item())
        assert abs(p.sum().item() - 1.) < 1e-10
        top = p.topk(5)
        for score, idx in zip(top.values.tolist(), top.indices.tolist()):
            print(f"  id={idx} {self.tokenizer.decode([idx])!r} logit={z[idx]:.4f} p={score:.4%}")
        print(f"其余候选合计 {1.-top.values.sum().item():.4%}")
        cache = out.past_key_values
        size = sum(a.numel()*a.element_size() for layer in cache.layers
                   for a in (layer.keys, layer.values))
        c = self.model.config
        expected = (2*c.num_hidden_layers*x.size(1)*c.num_key_value_heads
                    *(c.hidden_size//c.num_attention_heads)*cache.layers[0].keys.element_size())
        assert size == expected
        print("第 1 层键的形状", tuple(cache.layers[0].keys.shape), "所有层 KV 载荷", size, "字节")
        first = z.argmax().view(1, 1)
        print("贪心首词", repr(self.tokenizer.decode(first[0])))
        cached = self.model(input_ids=first, past_key_values=cache,
                            use_cache=True, logits_to_keep=1).logits[0, -1].float()
        full = self.model(input_ids=torch.cat([x, first], dim=1),
                          use_cache=False, logits_to_keep=1).logits[0, -1].float()
        print("第二步缓存版 / 整段重算的首选 ID", int(cached.argmax()), int(full.argmax()))
        print("第二步最大分数差（BF16 舍入可能导致差异）", (cached-full).abs().max().item())

    @torch.inference_mode()
    def answer(self, question, instruction, limit=32):
        text = self.render(question, instruction)
        inputs = self.tokenizer(text, return_tensors="pt", add_special_tokens=False)
        count = inputs.input_ids.shape[1]
        if count > 512:
            raise ValueError("教学实验的提示限定在 512 tokens 内")
        gen = self.model.generate(**inputs, max_new_tokens=limit, do_sample=False,
                                  temperature=None, top_p=None, top_k=None,
                                  pad_token_id=self.tokenizer.pad_token_id, use_cache=True)
        result = self.tokenizer.decode(gen[0, count:], skip_special_tokens=True)
        print(f"输入 {count} tokens，生成 {gen.shape[1] - count} tokens（含停止符时计入）")
        return result

    @torch.no_grad()
    def features(self, questions):
        """冻结骨干，取每条提示最后一个有效位置，避免为所有位置创建全词表分数。"""
        rows = []
        for start in range(0, len(questions), 2):
            texts = [self.render(q, ROUTE_PROMPT) for q in questions[start:start + 2]]
            inputs = self.tokenizer(texts, add_special_tokens=False, padding=True, return_tensors="pt")
            if inputs.input_ids.shape[1] > 512:
                raise ValueError("教学实验的提示限定在 512 tokens 内")
            hidden = self.model.model(**inputs, use_cache=False).last_hidden_state
            last = inputs.attention_mask.sum(1) - 1
            rows.append(hidden[torch.arange(len(texts)), last].float())
        return torch.cat(rows)

    def planner(self, adapter=None):
        def plan(query):
            hidden = self.features([query])
            scores = F.linear(hidden, self.action_rows)
            if adapter is not None:
                scores = scores + adapter(hidden)
            return ("retrieve", "read_seats")[int(scores.argmax())]
        return plan


def low_rank(width):
    adapter = nn.Sequential(nn.Linear(width, 1, bias=False), nn.Linear(1, 2, bias=False))
    nn.init.zeros_(adapter[1].weight)
    return adapter


def tune(model, path):
    if path and path.exists():
        raise FileExistsError("已有此文件，请使用另一个 --save 路径")
    torch.manual_seed(7)
    all_cases = TRAIN + VALID
    x = model.features([q for q, _ in all_cases])
    y = torch.tensor([label for _, label in all_cases])
    base = F.linear(x, model.action_rows)
    adapter = low_rank(x.shape[1])
    print("冻结模型，动作行", tuple(model.action_rows.shape),
          "可训练参数", sum(p.numel() for p in adapter.parameters()))
    opt = torch.optim.AdamW(adapter.parameters(), lr=.02, weight_decay=.01)
    cut = len(TRAIN)
    for step in range(81):
        scores = base + adapter(x)
        loss = F.cross_entropy(scores[:cut], y[:cut])
        if step in (0, 10, 40, 80):
            ok = scores.argmax(-1).eq(y)
            print(f"step={step:2d} 训练损失 {loss.item():.6f}，"
                  f"训练命中 {int(ok[:cut].sum())}/{cut}，"
                  f"验证命中 {int(ok[cut:].sum())}/{len(VALID)}")
        if step < 80:
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    for (q, label), prediction in zip(VALID, scores[cut:].argmax(-1).tolist()):
        print(f"{q} 期望 {'AB'[label]} 预测 {'AB'[prediction]}")
    if path:
        path.parent.mkdir(exist_ok=True, parents=True)
        save_file(adapter.state_dict(), str(path), metadata={"base": REPOS["qwen"][1]})
        clone = low_rank(x.shape[1])
        clone.load_state_dict(load_file(str(path)))
        torch.testing.assert_close(clone(x), adapter(x))
        print("适配器保存与重载核对通过", path)


def rag(model, question):
    # 此命令只演示总馆公告问答，不接任何写入工具。生成候选与校验结果分开显示。
    expected = respond(question)
    if expected["status"] != "answered" or intent(question) == "seats" or "总馆" not in question:
        print("本实验仅支持可核对的总馆公告。状态", expected["status"])
        return
    docs = visible_docs("总馆")
    order = search(question, docs, Dense())
    evidence = "\n".join(f"[{d['id']}] {d['text']}" for d in order[:2])
    print("检索结果\n" + evidence)
    if expected["source"] not in [d["id"] for d in order[:2]]:
        print("检索未命中，停止生成。")
        return
    candidate = model.answer(f"资料：\n{evidence}\n问题：{question}",
                             "使用资料简短回答，只引用支持答案的编号。证据不足时写“不知道”。", 48)
    print("模型候选（未自动验证）", candidate)
    print("人工标注的核对依据", expected["source"], expected["answer"])
    print("引用编号是否出现", expected["source"] in candidate, "。仍需检查内容是否被证据支持。")
    pick = model.answer(f"问题：{question}？\n候选资料：\n{evidence}\n"
                        "只输出回答该问题的资料编号，例如 [D-ABC]。", "你只做编号选择。", 12)
    print("第二种任务，模型选择的文档编号", pick)
    match = re.fullmatch(r"\[([A-Z0-9-]+)\]", pick.strip())
    # 候选已经过滤有效期和馆名。用人工主题标签验证，答案取自通过验证的记录。
    chosen = [d for d in order[:2] if match and d["id"] == match[1]
              and d["topic"] == intent(question)]
    if len(chosen) == 1:
        print("校验通过，展示已标注的答案", chosen[0]["answer"], chosen[0]["id"])
    else:
        print("未通过校验，保留候选供复核，不直接发布。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("dense", "dense-eval", "chat", "trace", "rag", "tune", "route"))
    parser.add_argument("--question", default="总馆周日开门吗")
    parser.add_argument("--save", type=Path)
    parser.add_argument("--adapter", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    if args.task == "dense":
        return compare_search()
    if args.task == "dense-eval":
        raise SystemExit(0 if evaluate(dense=Dense()) else 1)
    model = Qwen()
    if args.task == "trace":
        model.trace(args.question)
    elif args.task == "chat":
        print("无外部证据的候选", model.answer(args.question, "你是图书馆助手。请用中文简短回答。"))
    elif args.task == "tune":
        tune(model, args.save)
    elif args.task == "rag":
        rag(model, args.question)
    elif args.task == "route":
        adapter = None
        if args.adapter:
            adapter = low_rank(model.action_rows.shape[1])
            adapter.load_state_dict(load_file(str(args.adapter)))
        print(json.dumps(respond(args.question, planner=model.planner(adapter)),
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
