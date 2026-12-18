"""Score the week 2 EC2 smoke test using the same normalization as the local benchmark."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

import jiwer

from eval.benchmark_local import DATA, normalize


def score(records):
    records = list(records)
    if len(records) != 10:
        raise ValueError("Expected exactly 10 jobs for two models")
    rows = []
    summary = []
    for model in ("tiny", "base"):
        jobs = sorted((j for j in records if j["modelSize"] == model), key=lambda j: j["fileName"])
        if [j["fileName"] for j in jobs] != [f"{i:02}.wav" for i in range(1, 6)]:
            raise ValueError(f"{model}: expected one result per file 01.wav through 05.wav")
        refs, hyps = [], []
        for j in jobs:
            if j["status"] != "COMPLETED" or not j["text"].strip() or j["cues"] < 1:
                raise ValueError(f"Incomplete output for {j['fileName']}")
            ref_path = DATA / "ground_truth" / Path(j["fileName"]).with_suffix(".txt")
            ref, hyp = normalize(ref_path.read_text(encoding="utf-8-sig")), normalize(j["text"])
            refs.append(ref)
            hyps.append(hyp)
            rows.append(dict(model=model, file=j["fileName"], audio_sec=j["durationSec"],
                             processing_ms=j["processingTimeMs"], rtf=j["rtf"], rss_mb=j["peakMemoryMb"],
                             srt_cues=j["cues"], wer=round(jiwer.wer(ref, hyp), 6),
                             cer=round(jiwer.cer(ref, hyp), 6)))
        seconds = sum(j["durationSec"] for j in jobs)
        elapsed = sum(j["processingTimeMs"] for j in jobs) / 1000
        summary.append(dict(model=model, files=len(jobs), audio_sec=round(seconds, 3),
                            processing_sec=elapsed, mean_rtf=round(mean(j["rtf"] for j in jobs), 6),
                            overall_rtf=round(elapsed / seconds, 6),
                            wer=round(jiwer.wer(refs, hyps), 6), cer=round(jiwer.cer(refs, hyps), 6)))
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="UTF-8 JSONL with job metrics, text and SRT cue count")
    parser.add_argument("out", type=Path, help="Output directory for per-file and corpus metrics")
    args = parser.parse_args()
    with args.results.open(encoding="utf-8-sig") as stream:
        rows, summary = score([json.loads(line) for line in stream if line.strip()])
    args.out.mkdir(exist_ok=True, parents=True)
    for name, values in (("metrics", rows), ("summary", summary)):
        with (args.out / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(values[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(values)


if __name__ == "__main__":
    main()
