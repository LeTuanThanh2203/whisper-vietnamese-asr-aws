#!/usr/bin/env bash
set -euo pipefail
# Run with sudo from a checkout on the Ubuntu 24.04 worker.
src=$(cd "$(dirname "$0")" && pwd)
app=/opt/whisper-worker
models=/opt/whisper-models
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv ffmpeg
id whisper-worker >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin whisper-worker
install -d "$app" "$models"
install -m 0644 "$src"/{worker.py,whisper_engine.py,requirements.txt} "$app/"
python3 -m venv "$app/venv"
"$app/venv/bin/pip" install -r "$app/requirements.txt" boto3 psutil
for size in tiny base; do
    "$app/venv/bin/python" -c 'from faster_whisper.utils import download_model; import sys; download_model(sys.argv[1], output_dir=sys.argv[2])' "$size" "$models/$size"
done
shutdown_bin=$(command -v shutdown)
rule=$(mktemp)
trap 'rm -f "$rule"' EXIT
printf 'whisper-worker ALL=(root) NOPASSWD: %s -h now\n' "$shutdown_bin" > "$rule"
visudo -cf "$rule"
install -m 0440 "$rule" /etc/sudoers.d/whisper-worker
install -m 0644 "$src/whisper-worker.service" /etc/systemd/system/
systemctl daemon-reload
sudo -u whisper-worker "$app/venv/bin/python" "$app/worker.py" --check-models
