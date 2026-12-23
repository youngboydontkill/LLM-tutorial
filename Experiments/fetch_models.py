"""可选。按固定版本下载两个公开模型的配置、词表及 safetensors。无账号、无遥测。

python Experiments/fetch_models.py bge
python Experiments/fetch_models.py qwen
本脚本不在其他实验中自动执行。下载写入项目下的 .local/models。
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / ".local" / "models"
REPOS = {
    "bge": ("BAAI/bge-small-zh-v1.5", "7999e1d3359715c523056ef9478215996d62a620"),
    "qwen": ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"),
}
ALLOWED = {"config.json", "tokenizer_config.json", "special_tokens_map.json",
           "vocab.txt", "tokenizer.json", "merges.txt", "vocab.json", "generation_config.json",
           "model.safetensors", "README.md", "LICENSE"}


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            result.update(chunk)
    return result.hexdigest()


def fetch(key):
    repo, revision = REPOS[key]
    dest = ROOT / key
    dest.mkdir(parents=True, exist_ok=True)
    with urlopen(f"https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true",
                 timeout=60) as r:
        info = json.load(r)
    if info["sha"] != revision:
        raise ValueError("仓库版本与指定版本不一致")
    for meta in info["siblings"]:
        name = meta["rfilename"]
        if name not in ALLOWED:
            continue
        size = meta["size"]
        expected = meta.get("lfs", {}).get("sha256")
        if name == "model.safetensors" and not expected:
            raise ValueError("未得到权重校验信息")
        final = dest / name
        if final.exists():
            if final.stat().st_size == size and (not expected or digest(final) == expected):
                continue
            raise FileExistsError(f"现有文件与指定版本不同，请另存后再试：{final}")
        temp = dest / (name + ".part")
        print(f"{repo} / {name}  {size/1e6:.2f} MB", flush=True)
        for attempt in range(3):
            try:
                with urlopen(f"https://huggingface.co/{repo}/resolve/{revision}/{name}",
                             timeout=120) as response, temp.open("wb") as out:
                    for chunk in iter(lambda: response.read(2**20), b""):
                        out.write(chunk)
                if temp.stat().st_size != size or (expected and digest(temp) != expected):
                    raise OSError("下载文件不完整或校验失败")
                temp.rename(final)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    print(f"已确认 {repo}@{revision}，目录 {dest}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=REPOS, nargs="+")
    for item in parser.parse_args().model:
        fetch(item)
