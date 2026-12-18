"""Offline checks for the archived EC2 results."""
import csv
import json
from pathlib import Path
import unittest

from eval.score_week2 import score


DATA = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "week2" / "ec2"


class ScoreTests(unittest.TestCase):
    def setUp(self):
        lines = (DATA / "results.jsonl").read_text(encoding="utf-8-sig").splitlines()
        self.records = [json.loads(line) for line in lines]

    def test_reproduce_csv_from_unordered_results(self):
        rows, totals = score(reversed(self.records))
        for name, actual in (("metrics", rows), ("summary", totals)):
            with (DATA / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
                expected = list(csv.DictReader(stream))
            self.assertEqual([{k: str(v) for k, v in r.items()} for r in actual], expected)

    def test_reject_incomplete_or_duplicate_jobs(self):
        with self.assertRaises(ValueError):
            score(self.records[:-1])
        for change in ({"status": "FAILED"}, {"text": " "}, {"cues": 0}, self.records[1]):
            with self.subTest(change=change), self.assertRaises(ValueError):
                score([{**self.records[0], **change}, *self.records[1:]])
