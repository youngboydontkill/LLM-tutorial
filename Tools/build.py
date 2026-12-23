"""Rebuild Start.html from Markdown, quizzes and local teaching examples. No remote resources."""
from pathlib import Path
import ast
import random
import csv
import html
import json
import re

from latex2mathml.converter import convert
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import highlight
from pygments.lexers import PythonLexer, JsonLexer, PowerShellLexer
from pygments.formatters import HtmlFormatter

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent


def formula(tex, options):
    return convert(tex, display="block" if options["display_mode"] else "inline")


def code(text, lang, _attrs):
    if lang not in {"python", "json", "powershell"}:
        return html.escape(text)
    lexer = {"python": PythonLexer, "json": JsonLexer, "powershell": PowerShellLexer}[lang]
    return highlight(text, lexer(), HtmlFormatter(nowrap=True, classprefix="hl-"))


md = MarkdownIt("commonmark", {"html": False, "highlight": code}).enable("table")
md.use(dollarmath_plugin, renderer=formula)
# Both outputs use this explicit list. Local notes and arbitrary files are not published.
routes = json.loads((TOOLS / "routes.json").read_text(encoding="utf-8"))
assert len(set(routes.values())) == len(routes)
source = {}
for key, public_path in routes.items():
    p = ROOT / key
    if p.is_symlink() or not p.resolve().is_relative_to(ROOT) or not p.is_file():
        raise ValueError(f"Expected an ordinary project file for {key}")
    if not re.fullmatch(r"(?:[a-z0-9-]+/)+", public_path):
        raise ValueError(f"Unsafe address: {public_path}")
    raw = p.read_text(encoding="utf-8-sig")
    if p.suffix == ".md":
        title = raw.splitlines()[0].lstrip("# ").strip()
        article = md.render(raw)
        search_text = re.sub(r"https?://[^)\s]+", "", raw)
    elif p.suffix == ".ipynb":
        title = p.name
        blocks = ["# " + title]
        for cell in json.loads(raw)["cells"]:
            value = "".join(cell["source"])
            blocks.append(value if cell["cell_type"] == "markdown"
                          else "\x60\x60\x60python\n" + value + "\n\x60\x60\x60")
        article = md.render("\n\n".join(blocks))
        search_text = title
    else:
        title = p.name
        lang = {".py": "python", ".ps1": "powershell", ".json": "json"}.get(p.suffix, "text")
        article = f"<h1>{html.escape(title)}</h1><pre><code>{code(raw, lang, '')}</code></pre>"
        search_text = title
    source[key] = {"title": title, "html": article, "search": search_text}
    if p.suffix != ".md":
        source[key]["raw"] = raw

course = json.loads((ROOT / "Tutor/course.json").read_text(encoding="utf-8"))
assert len(course) == 24 and all(row["path"] in source for row in course)
with (ROOT / "Experiments/results/seed07.csv").open(encoding="utf-8") as f:
    curve = [r for r in csv.DictReader(f) if r["phase"] == "pretrain"]
with (ROOT / "Experiments/results/seed11.csv").open(encoding="utf-8") as f:
    other = [r for r in csv.DictReader(f) if r["phase"] == "pretrain"]
notices = json.loads((ROOT / "Experiments/library_data.json").read_text(encoding="utf-8"))
# Share the actual examples with the Python lesson without executing any source file.
syntax = ast.parse(source["Experiments/next_token.py"]["raw"])
corpus = next(ast.literal_eval(s.value) for s in syntax.body if isinstance(s, ast.Assign)
              and isinstance(s.targets[0], ast.Name) and s.targets[0].id == "CORPUS")
rng = random.Random(7)
trial = {"rows": [line.split() for line in corpus], "draws": [rng.random() for _ in range(10_000)]}
data = json.dumps({"docs": source, "course": course, "curve": curve, "other": other,
                   "notices": notices, "trial": trial},
                  ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
template = (TOOLS / "reader.html").read_text(encoding="utf-8")
output = template.replace("/*READER_CSS*/", (TOOLS / "reader.css").read_text(encoding="utf-8"))
script = (TOOLS / "reader.js").read_text(encoding="utf-8")
fragments = "\n".join((TOOLS / name).read_text(encoding="utf-8") for name in ["entry.js", "token.js"])
script = script.replace("'use strict';", "'use strict';\n" + fragments + "\n", 1)
output = output.replace("/*READER_JS*/", script)
output = output.replace("/*COURSE_DATA*/", data)
(ROOT / "Start.html").write_text(output, encoding="utf-8", newline="\n")
print(f"Start.html rebuilt | {len(course)} lessons | {len(source)} resources | {len(output.encode())} bytes")
# The same standalone classroom is the entry point for GitHub Pages.
pages_dir = ROOT / "docs"
pages_dir.mkdir(exist_ok=True)
(pages_dir / "index.html").write_text(output, encoding="utf-8", newline="\n")
