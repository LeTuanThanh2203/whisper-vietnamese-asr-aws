"""Rebuild the 35 WAV fixtures and references using Python 3 (standard library)."""
import csv
import math
import random
import subprocess
import tempfile
import wave
from array import array
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "dataset"
BASE = "https://huggingface.co/datasets/FluidInference/fleurs-full/resolve/main/vi_vn/"
RATE = 16000


def fetch(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "10", "--retry-delay", "1",
                                    "--retry-all-errors", "--max-time", "90", url])


@lru_cache(None)
def speech(i):
    cache = Path(tempfile.gettempdir()) / "whisper-fleurs-vi"
    cache.mkdir(exist_ok=True)
    path = cache / f"vi_vn_{i:04}.wav"
    if not path.exists():
        path.write_bytes(fetch(BASE + path.name + "?download=true"))
    with wave.open(str(path)) as wav:
        assert (wav.getframerate(), wav.getsampwidth(), wav.getnchannels()) == (RATE, 2, 1)
        return array("h", wav.readframes(wav.getnframes()))


def build():
    refs = dict(line.split(maxsplit=1) for line in
                fetch(BASE + "vi_vn.trans.txt").decode("utf-8-sig").splitlines() if line.strip())
    rows = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(speech, sorted(set(range(10)) | set(range(20, 50)) |
                                     set(range(100, 106)) | {13, 60, 254, 311, 557})))
    with tempfile.TemporaryDirectory(dir=DATA) as folder:
        stage = Path(folder)

        def save(ids, scenario, samples, method):
            number = f"{len(rows) + 1:02}"
            keys = [f"vi_vn_{i:04}" for i in ids]
            with wave.open(str(stage / (number + ".wav")), "wb") as wav:
                wav.setparams((1, 2, RATE, 0, "NONE", ""))
                wav.writeframes(samples.tobytes())
            (stage / (number + ".txt")).write_text(" ".join(refs[k] for k in keys), encoding="utf-8")
            rows.append(dict(id=number, audio_file=number + ".wav", duration_sec=round(len(samples)/RATE, 3),
                             scenario=scenario, source_id="|".join(keys), source_url="|".join(BASE+k+".wav" for k in keys),
                             transcript_source=BASE+"vi_vn.trans.txt" if keys else "", dataset="Google FLEURS vi_vn test" if keys else "Generated",
                             license="CC BY 4.0" if keys else "", preparation=method))

        for i in range(10):
            save([i], "read_speech", speech(i), "original")
        cursor = 20
        for _ in range(8):
            ids, audio = [], array("h")
            while len(audio) < RATE * 30:
                if cursor != 27:
                    ids.append(cursor)
                    audio.extend(speech(cursor))
                cursor += 1
            save(ids, "long_speech", audio, "concatenated read speech")
        for i in range(6):
            rng = random.Random(i)
            audio = speech(100+i)
            rms = math.sqrt(sum(x*x for x in audio)/len(audio))
            noisy = array("h", (max(-32768, min(32767, round(x+rng.gauss(0, rms/3.1623)))) for x in audio))
            save([100+i], "background_noise", noisy, "synthetic white noise at 10 dB SNR")
        for i in (13, 27, 60, 254, 311, 557):
            save([i], "english_terms", speech(i), "original")
        for frequency in (0, 220, 330, 440, 550):
            audio = array("h", (round(2500*math.sin(2*math.pi*frequency*t/RATE)) for t in range(5*RATE)))
            save([], "non_speech", audio, f"5 seconds, {frequency} Hz")
        with (stage/"metadata.csv").open("w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        for sub, suffix in (("audio", "*.wav"), ("ground_truth", "*.txt")):
            (DATA/sub).mkdir(exist_ok=True)
            for path in stage.glob(suffix):
                path.replace(DATA/sub/path.name)
        (stage/"metadata.csv").replace(DATA/"metadata.csv")


if __name__ == "__main__":
    build()
