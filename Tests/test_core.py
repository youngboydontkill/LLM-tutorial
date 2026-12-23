"""Check the examples and edge cases without model weights."""
from pathlib import Path
import math
import random
import sys
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Experiments"))
import next_token as nt
import foundations as f
import tokenizer as bpe
import attention as att
import library_agent as lib
from tool_lab import exchange, Session
from agent_loop import visit
from evaluate import run_suite
import course_search


class Prediction(unittest.TestCase):
    def test_distribution(self):
        counts = nt.fit()[("图书馆",)]
        self.assertEqual(list(counts.values()), [4, 2, 1])
        for temp, answer in [(1, 2/7), (.5, 4/21), (2, 2**.5/(3+2**.5)), (0, 0)]:
            probs = nt.distribution(counts, temp)
            self.assertAlmostEqual(sum(probs.values()), 1.)
            self.assertAlmostEqual(probs["闭馆"], answer)

    def test_invalid(self):
        for counts, value in [({}, 1), ({"A": 0}, 1), ({"A": 1}, -1),
                              ({"A": 1}, math.nan), ({"A": 1}, math.inf)]:
            with self.assertRaises(ValueError):
                nt.distribution(counts, value)
        with self.assertRaises(ValueError):
            nt.generate("周五 图书馆", 2, 1, 7)

    def test_context(self):
        self.assertEqual(nt.generate("周日 图书馆", 1, 1, 7)[0], "周日 图书馆 开门 到 五点")
        sentence, trace = nt.generate("周日 图书馆", 2, 1, 7)
        self.assertEqual(sentence, "周日 图书馆 闭馆")
        self.assertEqual(trace[-1][-2], nt.END)

    def test_draw_consistency(self):
        dist = nt.distribution(nt.fit()[("图书馆",)])
        rng = random.Random(7)
        n = sum(nt.draw(dist, rng)[0] == "闭馆" for _ in range(10000))
        self.assertEqual(n, 2815)
        self.assertEqual(nt.distribution({"a": 1, "b": 1}, 0)["a"], 1.)


class Foundation(unittest.TestCase):
    def test_shape(self):
        self.assertEqual(f.matmul([[1, 2]], [[2, 0, 1], [-1, 3, 2]]), [[0, 6, 5]])
        with self.assertRaises(ValueError):
            f.dot([1], [1, 2])
        with self.assertRaises(ValueError):
            f.matmul([[1, 2]], [[1, 2]])

    def test_sigmoid(self):
        self.assertAlmostEqual(f.sigmoid(-1000), 0)
        self.assertAlmostEqual(f.sigmoid(1000), 1)
        self.assertAlmostEqual(f.bce(-1000, 1), 1000)
        self.assertAlmostEqual(f.bce(1000, 1), 0)

    def test_logistic(self):
        hist = f.logistic(verbose=False)
        self.assertEqual(hist[0][1], -.75)
        self.assertEqual(hist[1][0], .375)
        self.assertLess(hist[-1][2], hist[0][2])
        self.assertEqual(f.logistic(lr=0, verbose=False)[-1][0], 0)

    def test_chain_rule(self):
        for seed in (0, 7, 17):
            self.assertLess(f.gradient_check(f.initial(seed)), 1e-6)
        p, prob = f.train_xor(verbose=False)
        self.assertEqual([round(v) for v in prob], [0, 1, 1, 0])
        self.assertLess(f.loss_and_grad(p)[0], .02)

    def test_tokenizer(self):
        for steps, total in [(0, 61), (2, 47), (6, 32)]:
            vocab, rules = bpe.fit(steps=steps)
            rows = [bpe.encode(row, vocab, rules) for row in bpe.TRAIN]
            self.assertEqual(sum(map(len, rows)), total)
            self.assertEqual([bpe.decode(row, vocab) for row in rows], list(bpe.TRAIN))
        self.assertEqual(bpe.merge(list("aaaa"), ("a", "a")), ["aa", "aa"])
        with self.assertRaises(ValueError):
            bpe.encode("休息", vocab, rules)
        with self.assertRaises(ValueError):
            bpe.decode([-1], vocab)

    def test_attention(self):
        w, y = att.attention(att.Q, att.K, att.V)
        self.assertAlmostEqual(w[1][0], 2/3)
        self.assertAlmostEqual(y[1][0], 2)
        for i in range(3):
            self.assertAlmostEqual(sum(w[i]), 1.)
            self.assertTrue(all(p == 0 for p in w[i][i+1:]))
        altered_k = att.K[:2] + [[-1000., 1000.]]
        self.assertEqual(att.attention(att.Q, altered_k, att.V)[1][:2], y[:2])
        self.assertNotEqual(att.attention(att.Q, att.K, att.V, False)[1][:2], y[:2])


class Application(unittest.TestCase):
    def test_regression(self):
        scores = run_suite(lib.CASES, 1)
        self.assertEqual(scores["exact"], [18, 18])
        self.assertEqual(scores["source_match"], [10, 10])
        self.assertEqual(scores["stop_match"], [8, 8])
        self.assertFalse(scores["errors"])

    def test_versions(self):
        for at, expected in (("2026-06-30", "C-OLD"), ("2026-07-01", "C-NEW"),
                             ("2027-01-01", "")):
            self.assertEqual(lib.respond("总馆周日开门吗", at)["source"], expected)
        with self.assertRaises(ValueError):
            lib.respond("总馆周日开门吗", "2026-02-30")

    def test_ambiguity(self):
        self.assertEqual(lib.respond("总馆周日还有座位吗")["status"], "clarify")
        docs = lib.DATA + [dict(lib.DATA[1], id="C-X", text="闭馆", answer="闭馆")]
        self.assertEqual(lib.respond("总馆周日开门吗", docs=docs)["status"], "conflict")
        self.assertNotIn("C-NOTE", [r["id"] for r in lib.visible_docs("总馆")])

    def test_tool_boundary(self):
        for args in (None, {}, {"branch": "南"}, {"branch": "总馆", "book": 1}):
            with self.assertRaises(ValueError):
                lib.call_tool("read_seats", args)
        self.assertEqual(lib.call_tool("read_seats", {"branch": "东馆"})[0], 0)
        self.assertEqual(exchange({"method": "unknown"})["error"]["code"], -32601)
        with self.assertRaises(TimeoutError):
            lib.call_tool("read_seats", {"branch": "东馆"}, True)

    def test_unpermitted(self):
        got = lib.respond("总馆余座", planner=lambda q: "write")
        self.assertEqual((got["status"], got["answer"], len(got["trace"])), ("blocked", "", 1))

    def test_history(self):
        session = Session()
        session.remember("东馆", "2027-01-01")
        self.assertEqual(session.ask("周日开门吗")["source"], "E-SUN")
        self.assertEqual(session.ask("总馆周日开门吗")["source"], "C-NEW")
        self.assertEqual(session.ask("周日开门吗", "2027-01-01")["status"], "clarify")

    def test_budget(self):
        for n in (0, 1, 2):
            reply = lib.respond("总馆周日开门吗", budget=n)
            self.assertLessEqual(len(reply["trace"]), n)
            self.assertEqual(reply["status"], "budget")
        self.assertEqual(visit("总馆", fail=True)[0], "open_seats_unknown")
        self.assertEqual(visit("东馆")[0], "closed")
        self.assertEqual(visit("总馆")[0], "open_checked")
        self.assertEqual(visit("总馆", 1)[0], "budget")

    def test_retrieval(self):
        self.assertEqual(lib.search("", []), [])
        self.assertEqual(lib.rrf([1, 0], [0, 1]), [0, 1])
        self.assertEqual(lib.rrf([0, 1, 2], [2, 1, 0]), [0, 2, 1])
        self.assertEqual(lib.lexical("", lib.DATA), [0.] * len(lib.DATA))
        self.assertEqual(lib.search("打印机", lib.visible_docs("总馆"))[0]["id"], "C-PRINT")


class Notes(unittest.TestCase):
    def test_anchors(self):
        parts = course_search.corpus()
        self.assertEqual(len({p.file for p in parts}), 24)
        self.assertEqual(len(course_search.QUESTIONS), len(course_search.ANCHORS))
        for (_question, weeks), anchors in zip(course_search.QUESTIONS, course_search.ANCHORS):
            allowed = {f"{n:02d}-" for n in weeks}
            self.assertTrue(any(Path(p.file).name[:3] in allowed
                                and all(s in p.text for s in anchors) for p in parts), anchors)
        best = course_search.retrieve("KV 缓存占用的字节数怎么估算", parts, k=1)
        self.assertIn("512 MiB", best[0][0].text)

    def test_custom_notes(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "notes.md").write_text("# 测验\n\n温度 T>0\n", encoding="utf-8")
            (d / ".hidden.md").write_text("不应读取", encoding="utf-8")
            (d / "nested").mkdir()
            (d / "nested" / "other.md").write_text("不应读取", encoding="utf-8")
            parts = course_search.corpus(d)
            self.assertEqual(len(parts), 1)
            self.assertEqual(parts[0].line, 3)
            self.assertIn("T>0", parts[0].text)
            self.assertFalse(course_search.retrieve("！", parts))
            self.assertFalse(course_search.retrieve("架构", parts))


if __name__ == "__main__":
    unittest.main()
