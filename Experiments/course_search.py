"""W18–19 · 搜索课程或自己明确选定的 Markdown 笔记。全程本地，结果显示原文和行号。

python Experiments/course_search.py "如何计算KV缓存的字节数"
python Experiments/course_search.py "我想理解因果掩码" --folder .runs/notes
python Experiments/course_search.py "温度能改变什么" --dense
"""
import argparse
from dataclasses import dataclass
from pathlib import Path
import json
import re

from library_agent import grams, lexical, ranking

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Passage:
    file: str
    line: int
    section: str
    text: str


def sources(folder=None):
    if folder is None:
        for row in json.loads((ROOT / "Tutor/course.json").read_text(encoding="utf-8")):
            yield ROOT / row["path"], row["path"]
        return
    folder = Path(folder).resolve()
    if not folder.is_dir():
        raise ValueError("请指定存放 Markdown 笔记的文件夹")
    for path in sorted(folder.iterdir()):
        if (path.suffix.lower() == ".md" and not path.name.startswith(".")
                and not path.is_symlink() and path.is_file()
                and path.resolve().is_relative_to(folder)):
            yield path, path.name


def clean(line):
    line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    line = re.sub(r"^\s*>\s?", "", line)
    if line.lstrip().startswith("|"):
        line = line.replace("|", " ")
    return line.replace("\x60", "").replace("**", "").strip()


def sections(path, name, limit=360):
    """按标题与自然段合并小片段，记录原文起始行。代码块单独跳过。"""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    title, block, start, fenced = path.stem, "", 1, False
    for index, raw in enumerate(lines, start=1):
        if raw.lstrip().startswith(("\x60\x60\x60", "~~~")):
            fenced = not fenced
            continue
        if fenced:
            continue
        # 目录、上下一讲与直达实验的链接不提供原理。只含链接和分隔符时跳过。
        if not re.sub(r"\[[^\]]+\]\([^)]+\)", "", raw).strip(" ·　"):
            continue
        heading = re.match(r"^#{1,6}\s+(.+)", raw)
        line = clean(raw)
        if heading or (line and len(block) + 1 + len(line) > limit):
            if block:
                yield Passage(name, start, title, block)
            block = ""
        if heading:
            title = clean(heading[1])
            continue
        if not line or len(line.strip(" -:")) == 0:
            continue
        while len(line) > limit:
            yield Passage(name, index, title, line[:limit])
            line = line[limit:]
        if not block:
            start = index
        block = (block + " " + line).strip()
    if block:
        yield Passage(name, start, title, block)


def corpus(folder=None):
    return [part for path, name in sources(folder) for part in sections(path, name)]


def retrieve(question, items, k=3, dense=None, shortlist=12):
    if not grams(question) or not items:
        return []
    docs = [{"text": x.section + " " + x.text} for x in items]
    scores = lexical(question, docs)
    # 连续多字短语对中文术语尤为有用。短问题仍可退回一元、二元字符。
    normalized = "".join(re.findall(r"\w", question.lower()))
    phrases = {normalized[i:i+k] for k in (3, 4) for i in range(len(normalized)-k+1)}
    if phrases:
        for i, doc in enumerate(docs):
            body = "".join(re.findall(r"\w", doc["text"].lower()))
            scores[i] += .45 * sum(s in body for s in phrases) / len(phrases)
    order = [i for i in ranking(scores) if scores[i] > 0]
    if dense is not None:
        # 二阶段检索，仅重排字符检索取回的候选。首轮漏召回在这里无法修复。
        order = order[:max(shortlist, k)]
        if not order:
            return []
        texts = [docs[i]["text"] for i in order]
        reranked = dense(question, texts)
        return [(items[order[j]], reranked[j]) for j in ranking(reranked)[:k]]
    return [(items[i], scores[i]) for i in order[:k]]


QUESTIONS = [
    ("因果掩码为什么把未来位置的分数改成负无穷", (7, 9)),
    ("两个权重矩阵的低秩适配器如何减少训练参数", (12,)),
    ("KV 缓存占用的字节数怎么估算", (15,)),
    ("倒数排名融合如何合并多个检索名次", (18,)),
    ("同一主题的新旧公告如何处理冲突", (19, 24)),
    ("余座为零和工具超时如何区分", (20, 21, 24)),
    ("输出分数转为概率的温度是什么", (1,)),
    ("为什么验证损失会反而升高", (11,)),
]

# 人工选定的证据锚点，独立于排序。须在命中的讲义正文里找到，不只核对文件名。
# 它们只是回归检查，不是事实正确性的自动证明。
ANCHORS = [
    ("负无穷", "指数"), ("r(i+o)",), ("512 MiB", "字节数"), ("1/(k+r)",),
    ("冲突", "有效"), ("超时", "0", "暂不可用"), ("温度", "分数", "放大"),
    ("提示", "预测", "损失"),
]


def evaluate(items, encoder=None):
    course = json.loads((ROOT / "Tutor/course.json").read_text(encoding="utf-8"))
    weeks = {r["path"]:r["n"] for r in course}
    total = [0, 0, 0]
    for (question, expected), anchors in zip(QUESTIONS, ANCHORS):
        rows = retrieve(question, items, dense=encoder)
        result = [weeks[p.file] for p, _ in rows]
        total[0] += int(bool(result) and result[0] in expected)
        total[1] += int(any(i in expected for i in result))
        support = any(weeks[p.file] in expected and all(a in p.text for a in anchors)
                      for p, _score in rows)
        total[2] += int(support)
        print(question, "预期周次", list(expected), "返回", result, "含锚点", support)
    print(f"{len(QUESTIONS)} 条已知例题，首位周次命中 {total[0]}，前三周次命中 {total[1]}，"
          f"前三正文同时包含指定证据词 {total[2]}。仍需人工核对。")
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("question", nargs="?", default="KV 缓存占用的字节数怎么估算")
    ap.add_argument("--folder", type=Path, help="只读指定文件夹顶层 Markdown，自行确认有权使用")
    ap.add_argument("--dense", action="store_true", help="用本地 BGE 重排前 12 个候选")
    ap.add_argument("--top", type=int, choices=range(1, 11), default=3)
    ap.add_argument("--eval", action="store_true", help="使用课程讲义的 8 条检索练习")
    args = ap.parse_args()
    if args.folder and args.eval:
        ap.error("给定评价题只对应课程讲义，不能用于其他文件夹")
    try:
        parts = corpus(args.folder)
    except (OSError, ValueError) as err:
        ap.error(str(err))
    encoder = None
    if args.dense:
        import torch
        from open_models import Dense
        torch.set_num_threads(3)
        encoder = Dense()
    print(f"{len(parts)} 个片段，{'字符与短语召回 + BGE 重排' if encoder else '字符 TF-IDF + 短语加分'}")
    if args.eval:
        evaluate(parts, encoder)
        return
    hits = retrieve(args.question, parts, args.top, encoder)
    if not hits:
        print("未找到含有查询片段的资料。请尝试同义表达，或检查笔记目录。")
    for i, (part, score) in enumerate(hits, start=1):
        print(f"\n[{i}] {part.file} 第 {part.line} 行附近 · {part.section} · 相似度 {score:.4f}")
        print(part.text)
    print("\n结果是候选原文片段。分数只表示相关性，请回到来源检查语境。")


if __name__ == "__main__":
    main()
