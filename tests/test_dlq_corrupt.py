"""Verify SQS redrive to asr-jobs-dlq after maxReceiveCount=3 (and optional corrupt file handling)."""

import json
import os
import sys
import time
import urllib.request
import uuid

import boto3

AWS_REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
STACK_NAME = os.environ.get("STACK_NAME", "WhisperASRStack")


def get_stack_outputs(cfn, stack_name):
    stacks = cfn.describe_stacks(StackName=stack_name)["Stacks"]
    return {o["OutputKey"]: o["OutputValue"] for o in stacks[0].get("Outputs", [])}


def test_dlq_redrive(sqs, queue_url, dlq_url):
    marker = f"corrupt-json-{uuid.uuid4()}"
    bad_body = "{invalid-json:" + marker
    sqs.send_message(QueueUrl=queue_url, MessageBody=bad_body)
    print(f"[1/3] Sent malformed JSON test message ({marker}) -> {queue_url}")

    # Simulate 3 failed worker attempts quickly by resetting VisibilityTimeout to 0
    attempts = 0
    for _ in range(15):
        resp = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=2,
            AttributeNames=["ApproximateReceiveCount"],
        )
        msgs = resp.get("Messages", [])
        if not msgs:
            if attempts >= 3:
                break
            continue
        msg = msgs[0]
        if marker not in msg.get("Body", ""):
            sqs.change_message_visibility(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"], VisibilityTimeout=0)
            continue
        attempts = int(msg["Attributes"]["ApproximateReceiveCount"])
        print(f"  Attempt #{attempts}: worker fails JSON parse -> NOT deleting receipt, resetting VisibilityTimeout=0")
        sqs.change_message_visibility(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"], VisibilityTimeout=0)
        if attempts >= 3:
            # 4th poll triggers SQS maxReceiveCount=3 redrive to DLQ
            time.sleep(1)
            sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=1, WaitTimeSeconds=1)
            break

    print(f"[2/3] Checking DLQ ({dlq_url}) for redriven message...")
    dlq_msg = None
    for _ in range(10):
        resp = sqs.receive_message(QueueUrl=dlq_url, MaxNumberOfMessages=1, WaitTimeSeconds=2)
        for candidate in resp.get("Messages", []):
            if marker in candidate.get("Body", ""):
                dlq_msg = candidate
                break
        if dlq_msg:
            break

    assert dlq_msg is not None, "Message did not appear in asr-jobs-dlq!"
    sqs.change_message_visibility(QueueUrl=dlq_url, ReceiptHandle=dlq_msg["ReceiptHandle"], VisibilityTimeout=0)
    print(f"PASS: Malformed message landed in asr-jobs-dlq -> {dlq_msg['Body']}")

    if os.environ.get("PAUSE_FOR_SCREENSHOT", "1") == "1":
        input("\n>>> [CHỤP ẢNH] Mở SQS Console -> asr-jobs-dlq thấy Messages available = 1, chụp xong nhấn Enter để dọn sạch DLQ... ")

    deleted = 0
    for _ in range(5):
        resp = sqs.receive_message(QueueUrl=dlq_url, MaxNumberOfMessages=10, WaitTimeSeconds=2)
        for candidate in resp.get("Messages", []):
            if marker in candidate.get("Body", ""):
                sqs.delete_message(QueueUrl=dlq_url, ReceiptHandle=candidate["ReceiptHandle"])
                deleted += 1
        if deleted:
            break
    print(f"[3/3] Cleaned up {deleted} test message(s) from asr-jobs-dlq.")


def test_corrupt_audio_optional(endpoint, api_key):
    """Optional live E2E check: upload junk bytes as .mp3 -> EC2 worker marks FAILED without looping."""
    junk = b"NOT_A_REAL_MP3_FILE_FOR_W3_DLQ_TEST"
    batch_id = f"batch-w3-corrupt-{int(time.time())}"
    req = urllib.request.Request(
        f"{endpoint.rstrip('/')}/jobs/presign",
        data=json.dumps({"batchId": batch_id, "fileName": "corrupt_test.mp3", "fileSize": len(junk), "contentType": "audio/mpeg"}).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "x-api-key": api_key},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        presign = json.loads(r.read().decode())

    put_req = urllib.request.Request(presign["uploadUrl"], data=junk, method="PUT", headers={"Content-Type": "audio/mpeg"})
    with urllib.request.urlopen(put_req, timeout=15) as r:
        assert r.status == 200

    sub_req = urllib.request.Request(
        f"{endpoint.rstrip('/')}/jobs/batch",
        data=json.dumps({
            "batchId": batch_id,
            "modelSize": "tiny",
            "scenario": "w3_corrupt_test",
            "jobs": [{"jobId": presign["jobId"], "s3Key": presign["s3Key"], "fileName": "corrupt_test.mp3"}],
        }).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "x-api-key": api_key},
    )
    with urllib.request.urlopen(sub_req, timeout=15) as r:
        print(f"Submitted corrupt_test.mp3 (batchId={batch_id}) -> {r.read().decode()}")


def main():
    cfn = boto3.client("cloudformation", region_name=AWS_REGION)
    sqs = boto3.client("sqs", region_name=AWS_REGION)
    outputs = get_stack_outputs(cfn, STACK_NAME)

    test_dlq_redrive(sqs, outputs["QueueUrl"], outputs["DlqUrl"])

    if "--test-corrupt-audio" in sys.argv:
        endpoint = outputs["ApiEndpoint"]
        api_key = os.environ.get("API_KEY", "").strip()
        if not api_key:
            print("Set API_KEY env var when using --test-corrupt-audio.")
            sys.exit(2)
        test_corrupt_audio_optional(endpoint, api_key)


if __name__ == "__main__":
    main()
