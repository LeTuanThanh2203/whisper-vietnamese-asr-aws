"""Process Vietnamese transcription jobs on the EC2 worker."""
import argparse
import io
import json
import logging
import os
import subprocess
import tempfile
import time
import wave
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache
from http.client import HTTPConnection
from pathlib import Path

import boto3
import psutil
from botocore.exceptions import ClientError
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio


LOG = logging.getLogger("whisper-worker")
LEASE_SECONDS = 240
VISIBILITY_SECONDS = 300
RENEW_SECONDS = 90
IDLE_SECONDS = 180
MAX_RECEIVES = 3
QUEUE_COUNTS = [
    "ApproximateNumberOfMessages",
    "ApproximateNumberOfMessagesNotVisible",
    "ApproximateNumberOfMessagesDelayed",
]


@lru_cache(maxsize=2)
def load_model(size):
    if size not in ("tiny", "base"):
        raise ValueError("Unsupported model size")
    directory = Path(os.getenv("MODEL_CACHE_DIR", "/opt/whisper-models"))
    model = WhisperModel(
        str(directory / size), device="cpu", compute_type="int8",
        cpu_threads=2, local_files_only=True,
    )
    LOG.info("Loaded %s", size)
    return model


def srt_timestamp(seconds):
    minutes, milliseconds = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def transcribe(s3, bucket, job):
    started = time.perf_counter()
    process = psutil.Process()
    peak_rss = process.memory_info().rss
    with tempfile.TemporaryDirectory() as folder:
        source = str(Path(folder) / "input")
        audio = str(Path(folder) / "audio.wav")
        s3.download_file(bucket, job["s3Key"], source)
        LOG.info("%s ffmpeg: convert to 16 kHz mono", job["jobId"])
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe",
             "-i", source, "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", audio],
            check=True, timeout=120,
        )
        LOG.info("%s faster-whisper: %s", job["jobId"], job["modelSize"])
        model = load_model(job["modelSize"])
        segments, info = model.transcribe(audio, language="vi", beam_size=5, vad_filter=True)
        lines, cues = [], []
        for segment in segments:
            peak_rss = max(peak_rss, process.memory_info().rss)
            line = segment.text.strip()
            if line:
                lines.append(line)
                times = f"{srt_timestamp(segment.start)} --> {srt_timestamp(segment.end)}"
                cues.append(f"{len(lines)}\n{times}\n{line}\n\n")

    elapsed = time.perf_counter() - started
    duration = float(info.duration)
    if duration <= 0:
        raise ValueError("Invalid audio duration")
    stats = {
        "durationSec": round(duration, 3),
        "processingTimeMs": round(elapsed * 1000),
        "rtf": round(elapsed / duration, 5),
        "peakMemoryMb": round(max(peak_rss, process.memory_info().rss) / 1048576, 2),
    }
    return " ".join(lines), "".join(cues), stats


def claim_job(table, payload):
    now = int(time.time())
    result = table.update_item(
        Key={"jobId": payload["jobId"]},
        UpdateExpression="SET #st = :proc, startedAt = :now, leaseExpiresAt = :lease",
        ConditionExpression=(
            "batchId = :batch AND s3Key = :key AND "
            "(#st = :queued OR (#st = :proc AND leaseExpiresAt < :now))"
        ),
        ExpressionAttributeNames={"#st": "status"},
        ExpressionAttributeValues={
            ":batch": payload["batchId"], ":key": payload["s3Key"],
            ":queued": "QUEUED", ":proc": "PROCESSING",
            ":now": now, ":lease": now + LEASE_SECONDS,
        },
        ReturnValues="ALL_NEW",
    )
    return result["Attributes"]


def update_owned_job(table, job, **fields):
    # A new claim after expiry has a different startedAt. A stale worker must
    # never finish a job that has been reclaimed or timed out by get_jobs.
    names = {"#status": "status"}
    values = {
        ":proc": "PROCESSING", ":started": job["startedAt"], ":now": int(time.time()),
    }
    assignments = []
    for key, value in fields.items():
        names["#" + key] = key
        values[":" + key] = Decimal(str(value)) if isinstance(value, float) else value
        assignments.append(f"#{key} = :{key}")
    expression = "SET " + ", ".join(assignments)
    if "status" in fields:
        expression += " REMOVE leaseExpiresAt"
    table.update_item(
        Key={"jobId": job["jobId"]},
        UpdateExpression=expression,
        ConditionExpression="#status = :proc AND startedAt = :started AND leaseExpiresAt > :now",
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
    )


def stop_instance():
    LOG.info("Auto-Stop: queue empty after %s idle seconds", IDLE_SECONDS)
    try:
        subprocess.run(["sudo", "-n", "shutdown", "-h", "now"], check=True)
        return
    except (OSError, subprocess.CalledProcessError):
        LOG.exception("Local shutdown failed, attempting StopInstances")

    # Use IMDSv2 so the fallback only targets the machine running the worker.
    metadata = HTTPConnection("169.254.169.254", timeout=3)
    try:
        metadata.request("PUT", "/latest/api/token", headers={
            "X-aws-ec2-metadata-token-ttl-seconds": "60",
        })
        response = metadata.getresponse()
        if response.status != 200:
            raise RuntimeError("Could not acquire an IMDSv2 token")
        token = response.read().decode()
        metadata.request("GET", "/latest/meta-data/instance-id", headers={
            "X-aws-ec2-metadata-token": token,
        })
        response = metadata.getresponse()
        if response.status != 200:
            raise RuntimeError("Could not determine the worker instance ID")
        instance_id = response.read().decode().strip()
    finally:
        metadata.close()
    boto3.client("ec2").stop_instances(InstanceIds=[instance_id])


class Worker:
    def __init__(self):
        self.bucket = os.environ["BUCKET_NAME"]
        self.queue = os.environ["QUEUE_URL"]
        self.table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
        self.sqs = boto3.client("sqs")
        self.s3 = boto3.client("s3")
        self.auto_stop = os.getenv("AUTO_STOP") == "1"

    def process(self, job, receipt):
        # Keep DynamoDB calls on the polling thread while Whisper runs.
        with ThreadPoolExecutor(max_workers=1) as executor:
            task = executor.submit(transcribe, self.s3, self.bucket, job)
            while not wait([task], timeout=RENEW_SECONDS).done:
                self.sqs.change_message_visibility(
                    QueueUrl=self.queue, ReceiptHandle=receipt, VisibilityTimeout=VISIBILITY_SECONDS,
                )
                expires = int(time.time()) + LEASE_SECONDS
                update_owned_job(self.table, job, leaseExpiresAt=expires)
                job["leaseExpiresAt"] = expires
                LOG.info("%s renewed lease", job["jobId"])
            text, subtitles, stats = task.result()

        job_id = job["jobId"]
        prefix = f"transcripts/{job['batchId']}/{job_id}"
        txt_key = prefix + ".txt"
        srt_key = prefix + ".srt"
        completed = datetime.now(timezone.utc).isoformat()
        analytics = {key: job[key] for key in (
            "jobId", "batchId", "fileName", "audioFormat", "scenario", "modelSize", "createdAt",
        )}
        analytics.update(stats, status="COMPLETED", completedAt=completed, wer=None, cer=None)
        outputs = [
            (txt_key, text, "text/plain; charset=utf-8"),
            (srt_key, subtitles, "application/x-subrip"),
            (f"analytics-data/{job_id}.json", json.dumps(analytics, ensure_ascii=False), "application/json"),
        ]
        for key, content, mime in outputs:
            if int(time.time()) >= job["leaseExpiresAt"]:
                raise TimeoutError("Lease expired before upload")
            self.s3.put_object(
                Bucket=self.bucket, Key=key, Body=content.encode("utf-8"), ContentType=mime,
            )
        update_owned_job(
            self.table, job, status="COMPLETED", completedAt=completed,
            transcriptTxtKey=txt_key, transcriptSrtKey=srt_key, **stats,
        )
        LOG.info("%s COMPLETED %s ms rtf=%s", job_id, stats["processingTimeMs"], stats["rtf"])

    def handle(self, message):
        """Return True only when the SQS receipt can be deleted."""
        try:
            payload = json.loads(message["Body"])
        except json.JSONDecodeError:
            LOG.error("Invalid JSON in SQS message")
            return False
        required = ("jobId", "batchId", "s3Key", "modelSize")
        if not isinstance(payload, dict) or not all(
            isinstance(payload.get(key), str) and payload[key].strip() for key in required
        ):
            LOG.error("Invalid job fields in SQS message")
            return False

        job_id = payload["jobId"]
        attempts = int(message["Attributes"]["ApproximateReceiveCount"])
        LOG.info("SQS job=%s attempt=%s", job_id, attempts)
        try:
            job = claim_job(self.table, payload)
        except ClientError as error:
            if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            result = self.table.get_item(Key={"jobId": job_id}, ConsistentRead=True)
            return result.get("Item", {}).get("status") in ("COMPLETED", "FAILED")

        try:
            self.process(job, message["ReceiptHandle"])
        except subprocess.CalledProcessError:
            update_owned_job(self.table, job, status="FAILED", errorMessage="ffmpeg conversion failed")
            LOG.error("%s FAILED: ffmpeg conversion failed", job_id)
        except Exception as error:
            LOG.exception("%s processing failed", job_id)
            if attempts >= MAX_RECEIVES:
                update_owned_job(self.table, job, status="FAILED", errorMessage=type(error).__name__)
            # Leave the receipt for retry or redrive to the dead-letter queue.
            return False
        return True

    def run(self):
        idle_since = time.monotonic()
        LOG.info("Polling SQS, auto_stop=%s", self.auto_stop)
        while True:
            result = self.sqs.receive_message(
                QueueUrl=self.queue, MaxNumberOfMessages=1, WaitTimeSeconds=20,
                VisibilityTimeout=VISIBILITY_SECONDS,
                MessageSystemAttributeNames=["ApproximateReceiveCount"],
            )
            if result.get("Messages"):
                message = result["Messages"][0]
                if self.handle(message):
                    self.sqs.delete_message(QueueUrl=self.queue, ReceiptHandle=message["ReceiptHandle"])
                idle_since = time.monotonic()
            elif self.auto_stop and time.monotonic() - idle_since >= IDLE_SECONDS:
                result = self.sqs.get_queue_attributes(QueueUrl=self.queue, AttributeNames=QUEUE_COUNTS)
                if all(int(result["Attributes"][name]) == 0 for name in QUEUE_COUNTS):
                    stop_instance()
                    return
                idle_since = time.monotonic()


def check_audio_decoder():
    """Exercise the same PyAV path as model.transcribe before polling SQS."""
    audio = io.BytesIO()
    with wave.open(audio, "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        wav.writeframes(bytes(32000))
    audio.seek(0)
    if len(decode_audio(audio, sampling_rate=16000)) != 16000:
        raise RuntimeError("Expected one second of decoded mono audio")
    LOG.info("Decoded test WAV at 16 kHz")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-models", action="store_true")
    args = parser.parse_args()
    if args.check_models:
        check_audio_decoder()
        for size in ("tiny", "base"):
            load_model(size)
    else:
        Worker().run()


if __name__ == "__main__":
    main()
