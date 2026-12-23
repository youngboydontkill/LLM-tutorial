"""Validate local course links and metadata. Add --external to check reference URLs too."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json
import time

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
md = MarkdownIt("commonmark", {"html": False}).enable("table")


def documents():
    for item in sorted(ROOT.iterdir()):
        if item.name.startswith(".") or item.name in ("Tests", "Tools", "docs"):
            continue
        if item.is_dir():
            yield from sorted(item.rglob("*.md"))
        elif item.suffix == ".md":
            yield item


def local_check():
    missing, external = [], set()
    internal = 0
    docs = list(documents())
    for p in docs:
        if p.name == "check.md" or any(t.startswith(".") for t in p.relative_to(ROOT).parts):
            continue
        raw = p.read_text(encoding="utf-8-sig")
        if not raw.startswith("# ") or raw.count("\x60\x60\x60") % 2:
            missing.append((p.name, "heading or code fence"))
        if "§" in raw or "\ufffd" in raw:
            missing.append((p.name, "encoding"))
        for block in md.parse(raw):
            for token in block.children or []:
                if token.type not in ("link_open", "image"):
                    continue
                dest = token.attrGet("href") or token.attrGet("src")
                u = urlparse(dest)
                if u.scheme in ("http", "https"):
                    external.add(dest)
                    continue
                target = (p.parent / unquote(u.path)).resolve() if u.path else p
                internal += 1
                if (not target.is_relative_to(ROOT)) or not target.is_file():
                    missing.append((p.relative_to(ROOT).as_posix(), dest))
    course = json.loads((ROOT / "Tutor/course.json").read_text(encoding="utf-8"))
    assert [r["n"] for r in course] == list(range(1, 25))
    assert len({r["path"] for r in course}) == len(course)
    assert sum(r["hours"] for r in course) == 203
    for row in course:
        assert (ROOT / row["path"]).is_file()
        q = row["quiz"]
        assert q["answer"] in range(3) and len(set(q["choices"])) == 3 and q["why"]
    print("Markdown:", len(docs), "links:", internal, "external URLs:", len(external))
    for err in missing:
        print("CHECK", *err)
    return missing, external


def check_host(urls):
    for url in sorted(urls):
        msg = ""
        for method in ("HEAD", "GET"):
            try:
                request = Request(url, method=method, headers={"User-Agent": "LLM-teaching-link-check/1.0"})
                with urlopen(request, timeout=18) as response:
                    msg = str(response.status)
                    break
            except HTTPError as exc:
                msg = "HTTP "+str(exc.code)
            except OSError as exc:
                msg = str(exc)[:100]
        print(msg, url, flush=True)
        time.sleep(0.35)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--external", action="store_true")
    options = args.parse_args()
    missing, external = local_check()
    if options.external:
        groups = defaultdict(list)
        for url in external:
            groups[urlparse(url).netloc].append(url)
        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(check_host, groups.values()))
    raise SystemExit(bool(missing))
