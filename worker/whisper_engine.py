from pathlib import Path

from faster_whisper import WhisperModel


def load_model(name):
    local = Path(__file__).resolve().parents[1] / "models" / name
    return WhisperModel(str(local) if local.is_dir() else name,
                        device="cpu", compute_type="int8", cpu_threads=4)


def transcribe(model, audio):
    segments, _ = model.transcribe(str(audio), language="vi", beam_size=5, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments)
