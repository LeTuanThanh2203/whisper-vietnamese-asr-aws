"""Day-one worker scaffold. Verify the offline models before SQS integration."""
import argparse
from pathlib import Path

from faster_whisper import WhisperModel


def check_models():
    for size in ("tiny", "base"):
        model = WhisperModel(str(Path("/opt/whisper-models") / size),
                             device="cpu", compute_type="int8", local_files_only=True)
        print(f"Loaded {size}", flush=True)
        del model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-models", action="store_true")
    args = parser.parse_args()
    if args.check_models:
        check_models()
    else:
        parser.exit(2, "SQS processing is pending day-two integration.\n")


if __name__ == "__main__":
    main()
