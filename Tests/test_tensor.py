"""Optional numeric tests. They run in the course CPU environment without downloading models."""
import csv
from contextlib import redirect_stdout
import io
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Experiments"))
sys.path.insert(0, str(ROOT / "Track-A-Model"))
HAS_NUMPY = importlib.util.find_spec("numpy") is not None
HAS_TORCH = importlib.util.find_spec("torch") is not None
if HAS_NUMPY:
    import numpy as np
    import decoder_lab as decoder
    import objectives_lab as objectives
if HAS_TORCH:
    import torch
    import mini_gpt as gpt
    import torch_bridge
    import attention
    torch.set_num_threads(1)


@unittest.skipUnless(HAS_NUMPY, "requires NumPy")
class NumpyLabs(unittest.TestCase):
    def test_counts(self):
        emb, layers = decoder.make_weights()
        self.assertEqual(emb.size + sum(x.size for p in layers for x in p.values()), 1160)
        for ids in ([[0, 1, 2, 9]], [[-1]], [[1.2]], [[]]):
            with self.assertRaises(ValueError):
                decoder.forward(ids, (emb, layers))

    def test_cache(self):
        with redirect_stdout(io.StringIO()):
            decoder.demo()
        params = decoder.make_weights(seed=2)
        ids = np.array([[2, 5, 2, 8, 4, 0, 0]])
        ref, _ = decoder.forward(ids, params)
        for split in range(1, ids.size):
            y0, kv = decoder.forward(ids[:, :split], params)
            y1, _ = decoder.forward(ids[:, split:], params, past=kv)
            np.testing.assert_allclose(np.concatenate([y0, y1], axis=1), ref, atol=1e-12, rtol=0)

    def test_objectives(self):
        with redirect_stdout(io.StringIO()):
            objectives.demo()
        self.assertAlmostEqual(objectives.kv_mib(16, 2, 2048, 4, 64, 2), 64.)
        self.assertAlmostEqual(objectives.preference_loss([.3, .1], [.4, .4]), np.log(4/3))
        with self.assertRaises(ValueError):
            objectives.mean_nll([0])

    def test_metrics(self):
        with (ROOT / "Experiments/results/seed07.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        pre = {int(r["step"]): r for r in rows if r["phase"] == "pretrain"}
        for row in pre.values():
            self.assertAlmostEqual(float(row["valid_nll"]),
                                   (float(row["valid_prompt_nll"]) + float(row["valid_answer_nll"]))/2,
                                   delta=1e-5)
        self.assertLess(float(pre[50]["valid_nll"]), float(pre[100]["valid_nll"]))
        self.assertGreater(float(pre[50]["valid_answer_nll"]), float(pre[100]["valid_answer_nll"]))


@unittest.skipUnless(HAS_NUMPY and HAS_TORCH, "requires CPU PyTorch and NumPy")
class TorchLabs(unittest.TestCase):
    def test_torch_bridge(self):
        with redirect_stdout(io.StringIO()):
            torch_bridge.verify()
            attention.compare()

    def test_split_and_mask(self):
        qs = set()
        for split, count in (("train", 35), ("valid", 7)):
            examples = gpt.records(split)
            self.assertEqual(len(examples), count)
            for q, _ in examples:
                self.assertNotIn(q, qs)
                qs.add(q)
            x, y = gpt.batch(examples)
            self.assertTrue(torch.all(y[:, :-5] == x[:, 1:8]))
            self.assertTrue(torch.all((y != -100).sum(1) == 8))
            x, y = gpt.batch(gpt.records(split, True), True)
            self.assertTrue(torch.all((y != -100).sum(1) == 3))
            self.assertTrue(torch.all(y[:, :4] == -100))
            self.assertTrue(torch.all(y[:, 6] == gpt.EOS))
        self.assertEqual(len(qs), 42)

    def test_forward(self):
        model = gpt.MiniGPT().eval()
        self.assertEqual(sum(p.numel() for p in model.parameters()), 27136)
        x, _ = gpt.batch([("东馆周日", "闭馆。"), ("东馆周三", "开门。")])
        pred = model(x)
        self.assertEqual(tuple(pred.shape), (2, 12, 24))
        torch.testing.assert_close(pred[0, :4], pred[1, :4])
        model.attach_adapter()
        self.assertEqual(sum(p.numel() for p in model.parameters() if p.requires_grad), 224)
        torch.testing.assert_close(pred, model(x))
        with self.assertRaises(ValueError):
            model.attach_adapter()

    def test_train_load(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            model, records = gpt.run(out=Path(tmp))
            base = gpt.reload_model(Path(tmp)/"base.pt")
            self.assertEqual(gpt.exact(base, gpt.records("valid")), 7)
            self.assertEqual(gpt.exact(model, gpt.records("valid", True)), 7)
            self.assertEqual(gpt.exact(model, gpt.records("valid")), 0)
            self.assertEqual(gpt.generate(model, "东馆周日"), "否。")
            self.assertTrue(records[0][2] > records[-1][2])
            with self.assertRaises(FileExistsError):
                gpt.run(out=Path(tmp))


if __name__ == "__main__":
    unittest.main()
