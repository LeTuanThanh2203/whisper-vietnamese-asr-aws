"""Plan or execute the two-model Whisper benchmark. Offline unless --execute is set."""
import argparse
import csv
import json
import math
import os
import random
import re
import time
import wave
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from urllib.error import HTTPError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

import jiwer

if __package__:
    from .benchmark_local import DATA, normalize
else:
    from benchmark_local import DATA, normalize

HERE = Path(__file__).resolve().parent
COUNTS = {"read_speech": 10, "long_speech": 8, "background_noise": 6,
          "english_terms": 6, "non_speech": 5}
MODELS = ("tiny", "base")
FIELDS = ("jobId", "batchId", "fileName", "audioFormat", "scenario", "modelSize",
          "createdAt", "durationSec", "processingTimeMs", "rtf", "peakMemoryMb",
          "status", "completedAt", "wer", "cer")


@dataclass(frozen=True)
class Sample:
    audio: Path
    scenario: str
    reference: str


def dataset(root=DATA, *, check_audio=True):
    with (root / "metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if Counter(r["scenario"] for r in rows) != COUNTS:
        raise ValueError("Expected 35 samples across the five week 3 scenarios")
    if sorted(r["audio_file"] for r in rows) != [f"{i:02}.wav" for i in range(1, 36)]:
        raise ValueError("Expected exactly one file for every ID from 01 to 35")
    samples = []
    for row in rows:
        audio = root / "audio" / row["audio_file"]
        ref = normalize((root / "ground_truth" / (audio.stem + ".txt")).read_text(encoding="utf-8-sig"))
        if bool(ref) == (row["scenario"] == "non_speech"):
            raise ValueError(f"{audio.name}: unexpected reference for scenario")
        if check_audio:
            with wave.open(str(audio), "rb") as f:
                if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (16000, 1, 2):
                    raise ValueError(f"{audio.name}: expected 16 kHz mono PCM16")
                frames = f.getnframes()
                if abs(frames / 16000 - float(row["duration_sec"])) > .002 or frames <= 0:
                    raise ValueError(f"{audio.name}: duration does not match metadata")
                if len(f.readframes(frames)) != frames * 2:
                    raise ValueError(f"{audio.name}: truncated WAV")
        samples.append(Sample(audio, row["scenario"], ref))
    return samples


def batches(samples, run_id):
    if not re.fullmatch(r"[a-z0-9]{1,32}", run_id):
        raise ValueError("Use 1-32 lowercase letters or digits for --run-id")
    for model in MODELS:
        for scenario in COUNTS:
            group = [s for s in samples if s.scenario == scenario]
            yield f"w3-{run_id}-{model}-{scenario}", model, scenario, group


def score(sample, job, record, text):
    if set(record) != set(FIELDS):
        raise ValueError("Unexpected analytics schema. Refusing to overwrite the worker output")
    if any(record[k] != job[k] for k in ("jobId", "batchId", "fileName", "modelSize", "scenario", "status")):
        raise ValueError("Worker and API job identities differ")
    if (record["fileName"] != sample.audio.name or record["scenario"] != sample.scenario
            or record["status"] != "COMPLETED" or record["modelSize"] not in MODELS):
        raise ValueError("Unexpected sample or unfinished job")
    for key in ("durationSec", "processingTimeMs", "rtf", "peakMemoryMb"):
        if not math.isfinite(record[key]) or record[key] < 0 or record[key] != job[key]:
            raise ValueError("Invalid or inconsistent metric: " + key)
    if not record["durationSec"]:
        raise ValueError("Invalid duration")
    hyp = normalize(text)
    ref = sample.reference
    # A silent reference has no denominator. Track false positives separately.
    wer = round(jiwer.wer(ref, hyp), 8) if ref else None
    cer = round(jiwer.cer(ref, hyp), 8) if ref else None
    if record["wer"] not in (None, wer) or record["cer"] not in (None, cer):
        raise ValueError("Existing scores differ. Use a fresh run ID")
    return dict(record, wer=wer, cer=cer), hyp


def summarize(results):
    output = []
    for model in MODELS:
        subset = [(r, ref, hyp) for r, ref, hyp in results if r["modelSize"] == model]
        if Counter(r["scenario"] for r, _, _ in subset) != COUNTS or len({r["fileName"] for r, _, _ in subset}) != 35:
            raise ValueError(f"Incomplete or duplicate results for {model}")
        refs = [ref for _, ref, _ in subset if ref]
        hyps = [hyp for _, ref, hyp in subset if ref]
        records = [r for r, _, _ in subset]
        seconds = sum(r["durationSec"] for r in records)
        elapsed = sum(r["processingTimeMs"] for r in records) / 1000
        output.append(dict(model=model, files=len(records), audio_sec=round(seconds, 3),
                           processing_sec=elapsed, mean_rtf=round(mean(r["rtf"] for r in records), 6),
                           overall_rtf=round(elapsed / seconds, 6),
                           peak_ram_mb=max(r["peakMemoryMb"] for r in records),
                           speech_files=len(refs), corpus_wer=round(jiwer.wer(refs, hyps), 8),
                           corpus_cer=round(jiwer.cer(refs, hyps), 8),
                           non_speech_false_positives=sum(bool(hyp) for _, ref, hyp in subset if not ref)))
    return output


def http(request, retries=3):
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=90) as res:
                return res.read()
        except HTTPError as exc:
            if attempt == retries or (exc.code != 429 and exc.code < 500):
                raise RuntimeError(f"{request.method} returned HTTP {exc.code}") from None
            time.sleep(2 ** attempt + random.random() / 3)


class Lab:
    """Use the project's existing stack and API. Never put signed links or keys in files."""

    def __init__(self, stack):
        import boto3
        self.session = boto3.Session(region_name="us-east-1")
        cf = self.session.client("cloudformation")
        resources = cf.describe_stacks(StackName=stack)["Stacks"][0]["Outputs"]
        outputs = {r["OutputKey"]: r["OutputValue"] for r in resources}
        self.bucket = outputs["AudioBucketName"]
        self.endpoint = outputs["ApiEndpoint"].rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9]+\.execute-api\.us-east-1\.amazonaws\.com/dev", self.endpoint):
            raise ValueError("Expected the us-east-1 API Gateway dev stage")
        self.key = os.getenv("ASR_API_KEY") or self.session.client("apigateway").get_api_key(
            apiKey=outputs["ApiKeyId"], includeValue=True)["value"]
        self.s3 = self.session.client("s3")

    def api(self, path, body=None):
        headers = {"x-api-key": self.key}
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode()
        req = Request(self.endpoint + "/jobs" + path, data, headers,
                      method="POST" if data else "GET")
        return json.loads(http(req, retries=0 if path == "/batch" else 3))

    def upload(self, batch, sample):
        audio = sample.audio
        data = audio.read_bytes()
        signed = self.api("/presign", dict(batchId=batch, fileName=audio.name,
                                           contentType="audio/wav", fileSize=len(data)))
        if signed["batchId"] != batch or urlparse(signed["uploadUrl"]).scheme != "https":
            raise ValueError("Unexpected presigned response")
        http(Request(signed["uploadUrl"], data, {"Content-Type": "audio/wav"}, method="PUT"))
        return dict(jobId=signed["jobId"], s3Key=signed["s3Key"], fileName=audio.name)

    def jobs(self, batch):
        result = self.api("?" + urlencode({"batchId": batch}))
        if result["batchId"] != batch:
            raise ValueError("Unexpected batch ID")
        return result["jobs"]

    def collect(self, sample, job):
        key = "analytics-data/" + job["jobId"] + ".json"
        txt = f"transcripts/{job['batchId']}/{job['jobId']}.txt"
        if job["transcriptTxtKey"] != txt:
            raise ValueError("Unexpected transcript location")
        text = self.s3.get_object(Bucket=self.bucket, Key=txt)["Body"].read().decode("utf-8-sig")
        source = self.s3.get_object(Bucket=self.bucket, Key=key)
        original = json.loads(source["Body"].read())
        scored, hyp = score(sample, job, original, text)
        if scored != original:
            data = json.dumps(scored, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
            self.s3.put_object(Bucket=self.bucket, Key=key, Body=data,
                               IfMatch=source["ETag"], ContentType="application/json")
        return scored, sample.reference, hyp

def run_batch(lab, batch, model, scenario, samples, timeout=1800, interval=4):
    # One scenario per submit: submit_batch/handler.py only reads a batch-level scenario.
    expected = {s.audio.name: s for s in samples}
    jobs = lab.jobs(batch)
    sent_ids = None
    if not jobs:
        with ThreadPoolExecutor(max_workers=4) as pool:
            sent = list(pool.map(lambda sample: lab.upload(batch, sample), samples))
        sent_ids = {j["jobId"] for j in sent}
        response = lab.api("/batch", dict(batchId=batch, modelSize=model, scenario=scenario, jobs=sent))
        if set(response["jobIds"]) != sent_ids or len(sent_ids) != len(samples):
            raise RuntimeError(f"{batch}: incomplete submit. Inspect GET /jobs before retrying")
    elif any(j["status"] == "PENDING_UPLOAD" for j in jobs):
        raise RuntimeError(f"{batch}: unfinished upload. Inspect the batch and use a new run ID if needed")
    deadline = time.monotonic() + timeout
    while True:
        if any(j["status"] == "FAILED" for j in jobs):
            raise RuntimeError(f"{batch}: failed jobs, no full benchmark reported")
        if len(jobs) > len(samples) or len({j["fileName"] for j in jobs}) != len(jobs):
            raise ValueError(f"{batch}: unexpected or duplicate files")
        if len(jobs) == len(samples) and all(j["status"] == "COMPLETED" for j in jobs):
            break
        if time.monotonic() >= deadline:
            raise TimeoutError(f"{batch}: check the EC2 worker and use the same run ID to resume")
        time.sleep(interval)
        jobs = lab.jobs(batch)
    ids = {j["jobId"] for j in jobs}
    if (len(ids) != len(samples) or (sent_ids is not None and sent_ids != ids)
            or {j["fileName"] for j in jobs} != set(expected)
            or any((j["batchId"], j["modelSize"], j["scenario"]) != (batch, model, scenario) for j in jobs)):
        raise ValueError(f"{batch}: files or model differ from the planned run")
    return [lab.collect(expected[j["fileName"]], j) for j in sorted(jobs, key=lambda job: job["fileName"])]


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def render_sql(bucket, run_id):
    sql = (HERE / "athena_queries.sql").read_text(encoding="utf-8")
    return sql.replace("<bucket>", bucket).replace("<run-id>", run_id)


def execute(lab, plan, out, run_id):
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for batch, model, scenario, group in plan:
        print(f"{batch}   {len(group)} files", flush=True)
        results.extend(run_batch(lab, batch, model, scenario, group))
    summary = summarize(results)
    write_csv(out / "results_summary.csv", summary)
    write_csv(out / "metrics.csv", [dict(record, non_speech_false_positive=int(bool(hyp)) if not ref else None)
                                    for record, ref, hyp in results])
    (out / "athena_queries.sql").write_text(render_sql(lab.bucket, run_id), encoding="utf-8")
    print(f"70/70 results verified. Review {out} before publishing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DATA)
    parser.add_argument("--run-id", help="Unique lowercase identifier. Repeat to resume the same dataset only")
    parser.add_argument("--execute", action="store_true", help="Send real requests and update worker JSON in S3")
    parser.add_argument("--metadata-only", action="store_true", help="Check references without local WAV files")
    parser.add_argument("--stack", default="WhisperASRStack")
    parser.add_argument("--out", type=Path, default=HERE / "runs")
    args = parser.parse_args()
    if args.execute and (args.metadata_only or not args.run_id):
        parser.error("--execute requires --run-id and the full dataset")
    run_id = args.run_id or "preview"
    samples = dataset(args.dataset, check_audio=not args.metadata_only)
    plan = list(batches(samples, run_id))
    if not args.execute:
        for batch, _, _, group in plan:
            print(batch, len(group))
        print("Offline: 35 references,", "WAV not checked" if args.metadata_only else "35 WAV checked",
              "/ 10 batches / 70 planned jobs. No AWS calls.")
        return
    execute(Lab(args.stack), plan, args.out / run_id, run_id)


if __name__ == "__main__":
    main()
