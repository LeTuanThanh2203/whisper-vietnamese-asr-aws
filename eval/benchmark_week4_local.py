"""Offline Whisper comparison. Run from the repository root with python -m eval.benchmark_week4_local."""
import argparse
import json
import platform
import sys
import wave
from datetime import datetime, timezone
from importlib.metadata import version
from multiprocessing import get_context
from pathlib import Path
from time import perf_counter

import jiwer

from .benchmark_aws_batch import COUNTS, MODELS, dataset, summarize, write_csv
from .benchmark_local import ROOT, normalize


def evaluate(sample, model, text, duration, seconds):
    ref, hyp = sample.reference, normalize(text)
    if seconds <= 0 or duration <= 0:
        raise ValueError("Timing must be positive")
    metrics = dict(modelSize=model, fileName=sample.audio.name, scenario=sample.scenario,
                   durationSec=duration, processingTimeMs=round(1000 * seconds, 3),
                   rtf=round(seconds / duration, 7),
                   wer=round(jiwer.wer(ref, hyp), 8) if ref else None,
                   cer=round(jiwer.cer(ref, hyp), 8) if ref else None,
                   non_speech_false_positive=None if ref else int(bool(hyp)))
    return metrics, ref, hyp


def measure(model, model_dir, scratch):
    # Each model runs in a fresh process. Do not include loading in per-file latency.
    import psutil
    from faster_whisper import WhisperModel
    from worker.whisper_engine import transcribe

    samples = dataset()
    start = perf_counter()
    engine = WhisperModel(str(model_dir / model), device="cpu", cpu_threads=2,
                          compute_type="int8", local_files_only=True)
    load_s = perf_counter() - start
    rows = []
    for sample in samples:
        with wave.open(str(sample.audio), "rb") as wav:
            duration = wav.getnframes() / wav.getframerate()
        start = perf_counter()
        text = transcribe(engine, sample.audio)
        elapsed = perf_counter() - start
        rows.append(evaluate(sample, model, text, duration, elapsed))
        print(model, sample.audio.name, f"{elapsed:.3f}s", flush=True)
    if sys.platform == "win32":
        peak = psutil.Process().memory_info().peak_wset / 2**20
    else:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == "darwin" else 1024)
    # Keep normalized transcripts in the private run directory only.
    (scratch / f"{model}.json").write_text(
        json.dumps(dict(rows=rows, load_s=load_s, peak_mib=round(peak, 2)), ensure_ascii=False),
        encoding="utf-8")


def aggregate(measurements):
    results, scenarios = [], []
    for name in MODELS:
        run = measurements[name]
        rows = run["rows"]
        if any(r["modelSize"] != name for r, _, _ in rows):
            raise ValueError("Model mismatch")
        results.extend((dict(r, peakMemoryMb=run["peak_mib"]), ref, hyp) for r, ref, hyp in rows)
    totals = summarize(results)
    for t in totals:
        t["peak_process_mib"] = t.pop("peak_ram_mb")
        t["model_load_sec"] = round(measurements[t["model"]]["load_s"], 3)
        t["processing_sec"] = round(t["processing_sec"], 6)
    for name in MODELS:
        for scenario in COUNTS:
            group = [(r, ref, hyp) for r, ref, hyp in results
                     if r["modelSize"] == name and r["scenario"] == scenario]
            refs = [ref for _, ref, _ in group if ref]
            hyps = [hyp for _, ref, hyp in group if ref]
            duration = sum(r["durationSec"] for r, _, _ in group)
            elapsed = sum(r["processingTimeMs"] for r, _, _ in group) / 1000
            scenarios.append(dict(
                model=name, scenario=scenario, files=len(group), audio_sec=round(duration, 4),
                processing_sec=round(elapsed, 6), overall_rtf=round(elapsed / duration, 6),
                corpus_wer=round(jiwer.wer(refs, hyps), 8) if refs else None,
                corpus_cer=round(jiwer.cer(refs, hyps), 8) if refs else None,
                non_speech_false_positives=None if refs else sum(bool(hyp) for _, _, hyp in group)))
    return totals, scenarios


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, default=ROOT / "models")
    parser.add_argument("--out", type=Path, default=ROOT / "eval" / "runs" / "week4-local")
    args = parser.parse_args()
    for name in MODELS:
        for file in ("model.bin", "config.json", "tokenizer.json", "vocabulary.txt"):
            if not (args.models / name / file).is_file():
                parser.error(f"Missing local {name}/{file}")
    dataset()
    if args.out.exists():
        parser.error("Use a new --out directory to preserve earlier results")
    args.out.mkdir(parents=True)
    info = dict(environment="local", started_utc=datetime.now(timezone.utc).isoformat(),
                os=platform.system(), architecture=platform.machine(), python=platform.python_version(),
                packages={n: version(n) for n in ("faster-whisper", "ctranslate2", "av", "jiwer", "psutil")},
                device="cpu", compute_type="int8", cpu_threads=2, language="vi",
                beam_size=5, vad_filter=True, model_load_in_rtf=False)
    runs = {}
    for name in MODELS:
        process = get_context("spawn").Process(target=measure, args=(name, args.models, args.out))
        process.start()
        process.join()
        if process.exitcode:
            raise RuntimeError(f"{name} exited with code {process.exitcode}")
        runs[name] = json.loads((args.out / f"{name}.json").read_text(encoding="utf-8"))
    totals, scenarios = aggregate(runs)
    public = args.out / "local"
    public.mkdir()
    write_csv(public / "metrics.csv", [r for name in MODELS for r, _, _ in runs[name]["rows"]])
    write_csv(public / "summary.csv", totals)
    write_csv(public / "scenarios.csv", scenarios)
    (public / "environment.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print("70 local measurements complete:", public)


if __name__ == "__main__":
    main()
