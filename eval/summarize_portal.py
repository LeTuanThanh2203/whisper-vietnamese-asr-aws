"""Compute report tables from saved Portal outputs only. No AWS or model access."""
import argparse
import csv
import json
import re
import unicodedata
from pathlib import Path
from statistics import mean

import jiwer


BATCH = {
    "tiny": "web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262",
    "base": "web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10",
}
FIELDS = ("jobId", "batchId", "fileName", "audioFormat", "scenario", "modelSize",
          "createdAt", "durationSec", "processingTimeMs", "rtf", "peakMemoryMb",
          "status", "completedAt", "fileSizeBytes")


def normalize(text):
    return " ".join(re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", text).lower()).split())


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def combine(export, txt_dir):
    for row in read_csv(export):
        model = row["modelSize"]
        if model not in BATCH or row["batchId"] != BATCH[model]:
            continue
        job = row["jobId"]
        if not re.fullmatch(r"[a-f0-9-]{36}", job):
            raise ValueError("Unexpected job identifier")
        item = {key: row[key] for key in FIELDS}
        item["text"] = (txt_dir / (job + ".txt")).read_text(encoding="utf-8-sig")
        yield item


def aggregate(model, rows):
    audio = sum(r["durationSec"] for r in rows)
    seconds = sum(r["processingTimeMs"] for r in rows) / 1000
    words = sum(r["words"] for r in rows)
    chars = sum(r["chars"] for r in rows)
    return dict(model=model, files=len(rows), audio_sec=round(audio, 3),
                processing_sec=seconds, mean_rtf=round(mean(r["rtf"] for r in rows), 6),
                overall_rtf=round(seconds / audio, 6),
                peak_ram_mb=max(r["peakMemoryMb"] for r in rows),
                speech_files=sum(bool(r["words"]) for r in rows),
                corpus_wer=round(sum(r["word_errors"] for r in rows) / words, 8) if words else None,
                corpus_cer=round(sum(r["char_errors"] for r in rows) / chars, 8) if chars else None,
                non_speech_false_positives=sum(r["non_speech_false_positive"] or 0 for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Folder for evidence and derived CSVs")
    parser.add_argument("--dataset", type=Path, default=Path(__file__).parent / "dataset")
    parser.add_argument("--export", type=Path, help="DynamoDB CSV, with jobId.txt files alongside")
    args = parser.parse_args()
    folder = args.output
    source = folder / "results.jsonl"
    raw = (list(combine(args.export, args.export.parent)) if args.export else
           [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()])
    meta = {r["audio_file"]: r for r in read_csv(args.dataset / "metadata.csv")}
    keys = {(r["modelSize"], r["fileName"]) for r in raw}
    if (len(meta) != 35 or len(raw) != 70 or len({r["jobId"] for r in raw}) != 70
            or keys != {(m, name) for m in BATCH for name in meta}):
        raise ValueError("Need one saved output per model and WAV")
    metrics, summary, scenarios = [], [], []
    sizes = {}
    raw.sort(key=lambda r: (list(BATCH).index(r["modelSize"]), r["fileName"]))
    for item in raw:
        row = {key: item[key] for key in FIELDS}
        name = row["fileName"]
        for field in ("durationSec", "rtf", "peakMemoryMb"):
            row[field] = float(row[field])
        for field in ("processingTimeMs", "fileSizeBytes"):
            row[field] = int(row[field])
        if (row["batchId"] != BATCH[row["modelSize"]] or row["status"] != "COMPLETED"
                or abs(row["durationSec"] - float(meta[name]["duration_sec"])) > 0.01
                or sizes.setdefault(name, row["fileSizeBytes"]) != row["fileSizeBytes"]):
            raise ValueError(f"Inconsistent source data for {name}")
        row["portal_scenario"] = row["scenario"]
        row["scenario"] = meta[name]["scenario"]
        ref = normalize((args.dataset / "ground_truth" / Path(name).with_suffix(".txt")).read_text(encoding="utf-8-sig"))
        hyp = normalize(item["text"])
        w, c = len(ref.split()), len(ref)
        wer, cer = (jiwer.wer(ref, hyp), jiwer.cer(ref, hyp)) if ref else (None, None)
        row.update(words=w, chars=c, word_errors=round(wer*w) if w else 0,
                   char_errors=round(cer*c) if c else 0, wer=round(wer, 8) if w else None,
                   cer=round(cer, 8) if c else None, non_speech_false_positive=None if w else int(bool(hyp)))
        metrics.append(row)
    for model in BATCH:
        rows = [r for r in metrics if r["modelSize"] == model]
        summary.append(aggregate(model, rows))
        for scenario in dict.fromkeys(r["scenario"] for r in rows):
            subset = [r for r in rows if r["scenario"] == scenario]
            scenarios.append(dict(scenario=scenario, **aggregate(model, subset)))
    folder.mkdir(parents=True, exist_ok=True)
    if args.export:
        with source.open("x", encoding="utf-8", newline="\n") as f:
            for item in raw:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
    save_csv(folder / "metrics.csv", metrics)
    save_csv(folder / "scenarios.csv", scenarios)
    save_csv(folder / "results_summary.csv", summary)


if __name__ == "__main__":
    main()
