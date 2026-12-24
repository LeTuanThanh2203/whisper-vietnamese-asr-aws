"""Offline tests. Both the fake worker and the SQL fixtures stay in memory."""
from contextlib import redirect_stdout
import csv
import io
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import wave

from eval import benchmark_aws_batch as bm

DATA = Path(os.getenv("ASR_TEST_DATA", bm.DATA))
W2 = bm.HERE.parent / "docs" / "evidence" / "week2" / "ec2"


class OfflineLab:
    bucket = "example"
    collect = bm.Lab.collect

    def __init__(self):
        self.s3 = self
        self.objects = {}
        self.batches = {}
        self.writes = 0

    def upload(self, batch, sample):
        return dict(jobId=batch + sample.audio.stem, fileName=sample.audio.name, s3Key="raw-audio/fixture")

    def api(self, path, payload):
        assert path == "/batch"
        batch = payload["batchId"]
        self.batches[batch] = []
        for item in payload["jobs"]:
            key = item["jobId"]
            record = dict(jobId=key, batchId=batch, fileName=item["fileName"], audioFormat="wav",
                          scenario=payload["scenario"], modelSize=payload["modelSize"], createdAt="start",
                          durationSec=10, processingTimeMs=2500, rtf=.25, peakMemoryMb=512,
                          status="COMPLETED", completedAt="end", wer=None, cer=None)
            txt = f"transcripts/{batch}/{key}.txt"
            self.objects[txt] = b"" if record["scenario"] == "non_speech" else "bản thử".encode()
            self.objects["analytics-data/" + key + ".json"] = json.dumps(record).encode()
            self.batches[batch].append(dict(record, transcriptTxtKey=txt))
        return {"jobIds": [j["jobId"] for j in self.batches[batch]]}

    def jobs(self, batch):
        return list(reversed(self.batches.get(batch, [])))

    def get_object(self, Bucket, Key):
        assert Bucket == self.bucket
        return {"Body": io.BytesIO(self.objects[Key]), "ETag": "fixture"}

    def put_object(self, Bucket, Key, Body, IfMatch, ContentType):
        assert Bucket == self.bucket and IfMatch == "fixture" and ContentType == "application/json"
        assert len(Body.splitlines()) == 1 and set(json.loads(Body)) == set(bm.FIELDS)
        self.writes += 1
        self.objects[Key] = Body


class Week3Tests(unittest.TestCase):
    def setUp(self):
        self.samples = bm.dataset(DATA, check_audio=False)
        self.plan = list(bm.batches(self.samples, "test1"))

    def test_plan_and_execution_guard(self):
        self.assertEqual(len(self.plan), 10)
        self.assertEqual([len(p[3]) for p in self.plan], [10, 8, 6, 6, 5] * 2)
        with self.assertRaises(ValueError):
            list(bm.batches(self.samples, "../test"))
        with patch.object(bm, "Lab") as lab, patch("sys.argv", ["run", "--metadata-only", "--dataset", str(DATA)]):
            bm.main()
            lab.assert_not_called()

    def test_check_wav_and_truncation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "ground_truth").mkdir()
            (root / "audio").mkdir()
            with (root / "metadata.csv").open("w", newline="") as f:
                out = csv.writer(f)
                out.writerow(["audio_file", "duration_sec", "scenario"])
                for s in self.samples:
                    out.writerow([s.audio.name, 0.1, s.scenario])
                    (root / "ground_truth" / (s.audio.stem + ".txt")).write_text(s.reference, encoding="utf-8")
                    with wave.open(str(root / "audio" / s.audio.name), "wb") as w:
                        w.setparams((1, 2, 16000, 0, "NONE", ""))
                        w.writeframes(bytes(3200))
            self.assertEqual(len(bm.dataset(root)), 35)
            wav = root / "audio" / "01.wav"
            wav.write_bytes(wav.read_bytes()[:-5])
            with self.assertRaisesRegex(ValueError, "truncated"):
                bm.dataset(root)

    def test_metrics_against_archived_ec2_jobs(self):
        results = [json.loads(line) for line in (W2 / "results.jsonl").read_text(encoding="utf-8-sig").splitlines()]
        with (W2 / "metrics.csv").open(encoding="utf-8-sig") as stream:
            expected = {(r["model"], r["file"]): r for r in csv.DictReader(stream)}
        for result in results:
            record = {k: result.get(k) for k in bm.FIELDS}
            sample = next(s for s in self.samples if s.audio.name == result["fileName"])
            row, _ = bm.score(sample, record, record, result["text"])
            target = expected[(row["modelSize"], row["fileName"])]
            for field in ("wer", "cer"):
                self.assertAlmostEqual(float(target[field]), row[field], delta=.00000051)

    def test_70_jobs_resume_and_queries(self):
        lab = OfflineLab()
        results = []
        with patch.object(bm.time, "sleep"):
            for group in self.plan:
                results.extend(bm.run_batch(lab, *group))
            self.assertEqual(lab.writes, 60)  # 10 silent references stay null
            self.assertEqual(len(results), 70)
            self.assertEqual(bm.run_batch(lab, *self.plan[0]), results[:10])
            self.assertEqual(lab.writes, 60)
        results[-1] = (results[-1][0], "", "lời ngoài dự kiến")
        summary = bm.summarize(results)
        self.assertEqual([row["non_speech_false_positives"] for row in summary], [0, 1])
        self.assertGreater(summary[0]["corpus_wer"], 0)
        with self.assertRaises(ValueError):
            bm.summarize(results[:-1])
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            bm.execute(lab, self.plan, Path(folder), "test1")
            self.assertEqual(len((Path(folder) / "metrics.csv").read_text().splitlines()), 71)
            self.assertEqual(len((Path(folder) / "results_summary.csv").read_text().splitlines()), 3)
        # Only the five SELECTs are portable. This does not check Athena DDL or permissions.
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.create_function("concat", -1, lambda *args: "".join(args))
        db.execute("ATTACH ':memory:' AS whisper_asr_db")
        table = "whisper_asr_db.asr_jobs_analytics"
        db.execute(f"CREATE TABLE {table} (" + ",".join(bm.FIELDS) + ")")
        for record, _, _ in results + [(dict(results[0][0], batchId="week2"), "", "")]:
            db.execute(f"INSERT INTO {table} VALUES (" + ",".join("?" for _ in bm.FIELDS) + ")",
                       tuple(record[k] for k in bm.FIELDS))
        sql = bm.render_sql("example", "test1")
        sections = [line for line in sql.splitlines() if not line.startswith("--")]
        queries = [s.strip() for s in "\n".join(sections).split(";") if s.strip().startswith("SELECT")]
        self.assertEqual(len(queries), 5)
        rows = [db.execute(q).fetchall() for q in queries]
        self.assertEqual(rows[0][0][:2], (70, 35))
        self.assertEqual([r[1:5] for r in rows[1]], [(35, 35, 5, 30)] * 2)
        self.assertEqual(len(rows[2]), 10)
        self.assertEqual(rows[3], [("COMPLETED", 70, 100.0)])
        self.assertEqual(rows[4][0][:2], ("wav", 70))

    def test_http_retries_and_upload_headers(self):
        def response():
            resource = io.BytesIO(b"done")
            return resource

        req = bm.Request("https://storage.invalid/demo", method="PUT")
        with patch.object(bm.time, "sleep") as wait, patch.object(bm, "urlopen") as send:
            errors = [bm.HTTPError(req.full_url, code, "", {}, None) for code in (429, 503)]
            send.side_effect = [*errors, response()]
            self.assertEqual(bm.http(req), b"done")
            self.assertEqual([int(c.args[0]) for c in wait.call_args_list], [1, 2])

        with tempfile.TemporaryDirectory() as folder, patch.object(bm, "http") as http:
            lab = bm.Lab.__new__(bm.Lab)
            sample = bm.Sample(Path(folder) / "sample.wav", "read_speech", "test")
            sample.audio.write_bytes(b"demo")
            with patch.object(lab, "api", return_value=dict(batchId="demo", jobId="1", s3Key="raw-audio/1",
                                                          uploadUrl=req.full_url)) as api:
                lab.upload("demo", sample)
            request = http.call_args.args[0]
            self.assertEqual(request.method, "PUT")
            self.assertEqual(request.headers, {"Content-type": api.call_args.args[1]["contentType"]})
            self.assertEqual(request.data, b"demo")

    def test_failed_or_wrong_jobs_never_rewrite_s3(self):
        lab = OfflineLab()
        group = self.plan[0]
        lab.batches[group[0]] = [{"status": "FAILED"}]
        with self.assertRaises(RuntimeError):
            bm.run_batch(lab, *group)
        lab.batches[group[0]] = [{"status": "PENDING_UPLOAD"}]
        with self.assertRaises(RuntimeError):
            bm.run_batch(lab, *group)
        with self.assertRaises(ValueError):
            bm.score(self.samples[0], {}, {"wrong": True}, "test")
        self.assertEqual(lab.writes, 0)


if __name__ == "__main__":
    unittest.main()
