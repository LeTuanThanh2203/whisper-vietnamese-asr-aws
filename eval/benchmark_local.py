import csv
import re
import unicodedata
import wave
from pathlib import Path
from time import perf_counter

import jiwer


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "eval" / "dataset"


def normalize(text):
    text = unicodedata.normalize("NFC", text).lower()
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def main():
    from worker.whisper_engine import load_model, transcribe

    with (DATA / "metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        samples = list(csv.DictReader(stream))
    rows = []
    for name in ("tiny", "base"):
        model = load_model(name)
        references, hypotheses = [], []
        total_audio = total_elapsed = 0.0
        for sample in samples:
            audio = DATA / "audio" / sample["audio_file"]
            with wave.open(str(audio), "rb") as wav:
                duration = wav.getnframes() / wav.getframerate()
            reference = (DATA / "ground_truth" / (audio.stem + ".txt")).read_text(encoding="utf-8-sig").strip()
            start = perf_counter()
            transcript = transcribe(model, audio)
            elapsed = perf_counter() - start
            ref, hyp = normalize(reference), normalize(transcript)
            references.append(ref)
            hypotheses.append(hyp)
            total_audio += duration
            total_elapsed += elapsed
            rows.append(dict(model=name, file=audio.name, audio_sec=duration, processing_sec=elapsed,
                             wer=jiwer.wer(ref, hyp), cer=jiwer.cer(ref, hyp), rtf=elapsed / duration,
                             reference=reference, transcript=transcript))
        rows.append(dict(model=name, file="TOTAL", audio_sec=total_audio, processing_sec=total_elapsed,
                         wer=jiwer.wer(references, hypotheses), cer=jiwer.cer(references, hypotheses),
                         rtf=total_elapsed / total_audio))
    destination = ROOT / "docs" / "evidence" / "week1" / "benchmark-local.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("Model  File       WER     CER     RTF   Seconds")
    for row in rows:
        print("{model:5}  {file:6}  {wer:6.1%}  {cer:6.1%}  {rtf:6.3f}  {processing_sec:7.2f}".format(**row))


if __name__ == "__main__":
    main()
