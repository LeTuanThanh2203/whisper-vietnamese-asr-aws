"""Offline regression checks, no weights or cloud credentials needed."""
import unittest
from copy import deepcopy
from pathlib import Path

from eval.benchmark_aws_batch import COUNTS, MODELS, Sample
from eval.benchmark_week4_local import aggregate, evaluate


def fixtures():
    samples = []
    for scenario, count in COUNTS.items():
        for _ in range(count):
            reference = "" if scenario == "non_speech" else "xin chào"
            samples.append(Sample(Path(f"{len(samples)+1:02}.wav"), scenario, reference))
    rows = [evaluate(s, "tiny", s.reference, 5, 1) for s in samples]
    runs = {name: dict(rows=[(dict(r, modelSize=name), ref, hyp) for r, ref, hyp in rows],
                       peak_mib=123, load_s=3) for name in MODELS}
    return runs


class LocalBenchmarkTests(unittest.TestCase):
    def test_silence_has_no_error_rate(self):
        s = Sample(Path("35.wav"), "non_speech", "")
        row, _, _ = evaluate(s, "base", "xin chào", 5, 1)
        self.assertIsNone(row["wer"])
        self.assertIsNone(row["cer"])
        self.assertEqual(row["non_speech_false_positive"], 1)

    def test_normalization(self):
        s = Sample(Path("01.wav"), "read_speech", "xin chào")
        row, _, _ = evaluate(s, "tiny", "XIN, cha\u0300o!", 2, .5)
        self.assertEqual((row["wer"], row["cer"], row["rtf"]), (0, 0, .25))

    def test_weighted_rate_and_isolated_models(self):
        runs = fixtures()
        runs["tiny"]["rows"][0] = evaluate(
            Sample(Path("01.wav"), "read_speech", "a b c d"), "tiny", "a b", 10, 1)
        runs["base"]["rows"][-1] = evaluate(
            Sample(Path("35.wav"), "non_speech", ""), "base", "nhiễu", 5, 1)
        original = deepcopy(runs)
        (tiny, base), groups = aggregate(runs)
        self.assertEqual(original, runs)
        self.assertEqual(len(groups), 10)
        self.assertAlmostEqual(tiny["corpus_wer"], 2/62)
        self.assertAlmostEqual(tiny["overall_rtf"], 35/180, places=6)
        self.assertAlmostEqual(groups[0]["corpus_wer"], 2/22)
        self.assertEqual(base["non_speech_false_positives"], 1)
        self.assertIsNone(groups[-1]["corpus_wer"])
        self.assertEqual(base["speech_files"], 30)
        self.assertEqual(base["corpus_wer"], 0)

    def test_missing_duplicate_or_wrong_model_rejected(self):
        for mode in ("missing", "duplicate", "wrong"):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                runs = fixtures()
                rows = runs["base"]["rows"]
                if mode == "missing":
                    rows.pop()
                elif mode == "duplicate":
                    rows[1] = rows[0]
                else:
                    rows[0][0]["modelSize"] = "tiny"
                aggregate(runs)
