"""End-to-end tests for the generated offline reader in a fresh, isolated Edge context."""
from pathlib import Path
from collections import Counter
import json
import random
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FILE = (ROOT / "Start.html").as_uri()
COURSE = json.loads((ROOT / "Tutor/course.json").read_text(encoding="utf-8"))


def check_predictions(page):
    """Cross-check all 8 days, both contexts and every slider position against Python."""
    sys.path.insert(0, str(ROOT / "Experiments"))
    import next_token as nt
    actual = page.evaluate("""()=> {
      const tests=[];
      for(const c of ['one','two']){
        $('#'+c).click();
        for(const opt of $('#chooseDay').options){
          $('#chooseDay').value=opt.value;
          $('#chooseDay').onchange();
          for(let i=0;i<=20;i++){
            $('#temp').value=i/10;
            $('#temp').oninput();
            if($('#traceOne').disabled){
              tests.push([c,opt.value,i,null,null]);continue
            }
            $('#traceOne').click();
            $('#trialMany').click();
            const stats=$$('.trialTable span').filter((s,i)=>i%4===2).map(s=>Number(s.textContent));
            tests.push([c,opt.value,i,$('#trialTrace p b').textContent,stats]);
          }
        }
      }
      return tests;
    }""")
    assert len(actual) == 336
    known = {}
    for label, day, i, text, counts in actual:
        window = 1 if label == "one" else 2
        if day == "周五" and window == 2:
            assert text is None and counts is None
            continue
        sentence, trace = nt.generate(day+" 图书馆", window, i/10, seed=7)
        assert text.startswith("生成「"+sentence+"」"), (text, sentence)
        scores = trace[0][2]
        key = tuple(scores.items())
        if key not in known:
            rng = random.Random(7)
            hist = Counter(nt.draw(scores, rng)[0] for _ in range(10000))
            known[key] = [hist[w] for w in ["开门", "闭馆", "待定"]]
        assert counts == known[key], (day, i, counts, known[key])
    print("PASS 336 combinations of day, context and temperature against the Python model")


def check(page):
    errors, web_requests = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: web_requests.append(r.url) if r.url.startswith("http") else None)
    page.set_default_timeout(4500)
    page.goto(FILE)

    def jump(route):
        page.evaluate("(path) => location.hash=path", route)
        page.wait_for_function("(path)=>current===path", arg=route)

    def input_value(id, value):
        page.locator(id).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", str(value))

    def no_overflow(route):
        width = page.evaluate("()=>[document.documentElement.scrollWidth, innerWidth]")
        assert width[0] <= width[1]+1, (route, width)

    def verify_links():
        return page.evaluate("""()=>Array.from(document.querySelectorAll("article a, .entry a, .entryReport a, .pager a, #menu a"))
        .map(a=>a.getAttribute("href")).filter(h=> {
          if (h.startsWith("https:") || h.startsWith("http:")) return false;
          if (!h.startsWith("#")) return !["Tools/","Tests/"].some(t=>h.startsWith(t));
          const p=decodeURI(h.slice(1));
          return !docs[p]&&!["home","labs","progress"].includes(p)&&!/^demo[0-5]$/.test(p);
        })""")

    assert "57.14%" in page.locator("#bars").inner_text()
    page.click("#two")
    assert "100.00%" in page.locator("#bars").inner_text()
    page.click("#draw")
    assert "符合记录" in page.locator("#sample").inner_text()
    page.click("#one")
    input_value("#temp", .5)
    assert "19.05%" in page.locator("#bars").inner_text()
    page.locator('.hero a[href="#Exercises/diagnostic.md"]').click()
    page.wait_for_selector("#entryAnswer")
    assert page.locator(".entryKeyText").is_hidden()
    page.fill("#entryAnswer", "待核对 <切片> & 结果")
    page.click("#entryKey summary")
    assert "倒数第二" in page.locator(".entryKeyText").inner_text()
    page.click('[data-grade="0"]')
    page.click("#nextEntry")
    page.reload()
    page.wait_for_selector("#entryAnswer")
    assert "d.get" in page.locator("#entryQ").inner_text()
    for i in range(1, 12):
        page.click("#entryKey summary")
        grade = int(i not in (2, 3, 8))
        page.click(f'[data-grade="{grade}"]')
        page.click("#nextEntry")
    page.fill("#entryGoal", "在自己的笔记里找解释")
    report = page.locator("#entrySummary").inner_text()
    assert all(s in report for s in ("A 组 3 / 6", "B 组 5 / 6", "Python 热身", "第二讲", "加快阅读")), report
    page.click('[data-at="0"]')
    assert "待核对 <切片>" in page.input_value("#entryAnswer")
    page.fill("#entryAnswer", "重做 <切片>")
    assert "尚未核对" in page.locator("#entryMark").inner_text()
    page.click('[data-at="12"]')
    page.click("#entrySummary .primary")
    assert "xs[-2:]" in page.locator("#entryQ").inner_text()
    page.click("#entryKey summary")
    page.click('[data-grade="0"]')
    jump("home")
    page.locator(".hero a.primary").click()
    page.locator('[data-opt="1"]').click()
    assert "再试" in page.locator("#feedback").inner_text()
    page.locator('[data-opt="0"]').click()
    assert "答对" in page.locator("#feedback").inner_text()
    page.fill("#note", "本地测试 1 <数据> & 记录")
    page.click("#complete")
    page.reload()
    page.wait_for_selector("#note")
    assert "<数据>" in page.input_value("#note")
    assert "1 / 24" in page.locator("#progressTitle").inner_text()
    jump("progress")
    assert "<数据>" in page.locator(".progressList").inner_text()
    with TemporaryDirectory() as td:
        with page.expect_download() as dl:
            page.click("#export")
        path = Path(td) / "progress.md"
        dl.value.save_as(path)
        exported = path.read_text(encoding="utf-8-sig")
        assert "<数据> & 记录" in exported and "重做 <切片>" in exported
        assert "在自己的笔记里找解释" in exported and "A 组 3 / 6" in exported
        with page.expect_download() as backup:
            page.click("#backup")
        saved = Path(td) / "record.json"
        backup.value.save_as(saved)
        record = json.loads(saved.read_text(encoding="utf-8"))
        assert record["entry"]["marks"]["A1"] == 0
        page.evaluate("()=>{delete state.entry.marks.B1;state.entry.goal=''}")
        record["entry"]["marks"]["A1"] = 1
        record["notes"]["1"] = "old"
        record["notes"]["2"] = "imported"
        saved.write_text(json.dumps(record), encoding="utf-8")
        page.set_input_files("#restoreFile", str(saved))
        page.wait_for_function("()=>state.notes[2]==='imported'")
        assert page.evaluate("()=>state.entry.marks.B1===1 && state.entry.marks.A1===0")
        assert "在自己的笔记里找解释" in page.locator(".entryReport").inner_text()
        assert "<数据> & 记录" in page.locator(".progressList").inner_text()
        jump("Experiments/next_token.py")
        with page.expect_download() as source:
            page.click(".reading a[download]")
        py = Path(td) / "next_token.py"
        source.value.save_as(py)
        assert py.read_text(encoding="utf-8") == (ROOT/"Experiments/next_token.py").read_text(encoding="utf-8")
    jump("labs")
    assert page.locator("#corpusRows .activeRow").count() == 7
    page.click("#trialMany")
    assert "28.15%" in page.inner_text("#trialResult")
    input_value("#temp", 0.5)
    page.click("#trialMany")
    assert "19.00%" in page.inner_text("#trialResult")
    page.click("#recordRun")
    page.click("#recordRun")
    note = page.evaluate("()=>state.notes[1]")
    assert "<数据>" in note and note.count("1900 次") == 1
    input_value("#temp", 1)
    page.click("#two")
    assert page.locator("#corpusRows .activeRow").count() == 1
    page.select_option("#chooseDay", "周六")
    page.click("#traceOne")
    assert "状态正确" in page.inner_text("#trialTrace")
    page.select_option("#chooseDay", "周五")
    assert page.locator("#trialMany").is_disabled()
    assert page.locator("#corpusRows .activeRow").count() == 0
    check_predictions(page)
    assert "0.6931" in page.locator("#gradStats").inner_text()
    page.click("#trainOne")
    assert "0.3750" in page.locator("#gradStats").inner_text()
    page.click("#resetTrain")
    input_value("#rate", 0)
    page.click("#trainTen")
    assert "0.6931" in page.locator("#gradStats").inner_text()
    assert "2.000, 1.000" in page.locator("#avec").inner_text()
    page.uncheck("#mask")
    assert "8.635" in page.locator("#avec").inner_text()
    input_value("#future", 1)
    assert "8.635" not in page.locator("#avec").inner_text()
    page.check("#mask")
    assert "2.000, 1.000" in page.locator("#avec").inner_text()
    assert "0.7876" in page.locator("#summary").inner_text()
    input_value("#step", 6)
    assert "0.5476" in page.locator("#summary").inner_text()
    page.select_option("#seedChoice", "11")
    assert "0.5445" in page.locator("#summary").inner_text()
    assert "512 MiB" in page.locator("#kv").inner_text()
    page.select_option("#batch", "4")
    page.select_option("#len", "8192")
    assert "4,096 MiB" in page.locator("#kv").inner_text()
    assert "C-NEW" in page.locator("#evidence").inner_text()
    page.select_option("#asof", "2026-06-30")
    assert "C-OLD" in page.locator("#evidence").inner_text()
    page.select_option("#asof", "2027-01-01")
    assert "暂无法" in page.locator("#evidence").inner_text()
    page.fill("#search", "RoPE")
    assert page.locator("#menu a").count() >= 3
    page.keyboard.press("Escape")
    assert page.input_value("#search") == ""
    pages = page.evaluate("()=>Object.keys(docs)")
    all_md = [p for p in pages if p.endswith(".md")]
    failures = []
    for path in all_md:
        jump(path)
        assert page.locator(".reading h1").count() > 0, path
        assert page.locator("merror").count() == 0, path
        if path == "KNOWLEDGE_MAP.md":
            assert page.locator(".map").count() == 1
        if path == COURSE[6]["path"]:
            assert page.locator("math").count() > 0
        bad_links = verify_links()
        if bad_links:
            failures.append((path, bad_links))
        no_overflow(path)
    for row in COURSE:
        jump(row["path"])
        opt = row["quiz"]["answer"]
        page.locator(f'[data-opt="{opt}"]').click()
        assert "答对" in page.locator("#feedback").inner_text()
    page.set_viewport_size({"width": 390, "height": 844})
    for path in ["home", "labs", "progress", *all_md]:
        jump(path)
        no_overflow(path)
    page.click("#open")
    page.fill("#search", "训练")
    page.keyboard.press("Enter")
    page.wait_for_function("()=>!document.body.classList.contains('navopen')")
    assert not errors, errors
    assert not web_requests, web_requests
    assert not failures, failures
    print(f"PASS {len(all_md)} Markdown pages × desktop and mobile, 24 quizzes, "
          "12 diagnostic items, 6 labs, search, notes, reload, export/import, source download, zero external requests")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        try:
            page = browser.new_page(viewport={"width": 1366, "height": 900})
            check(page)
        finally:
            browser.close()
