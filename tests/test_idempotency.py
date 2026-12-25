"""Verify DynamoDB Atomic Conditional Write & 240s lease recovery against live TranscriptionJobs."""

from concurrent.futures import ThreadPoolExecutor
import os
import time
import uuid

import boto3
from botocore.exceptions import ClientError

AWS_REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
TABLE_NAME = os.environ.get("TABLE_NAME", "TranscriptionJobs")
LEASE_SECONDS = 240


def claim_job_conditional(table, job_id, batch_id, s3_key):
    """Exact ConditionalExpression used by worker/worker.py claim_job()."""
    now = int(time.time())
    resp = table.update_item(
        Key={"jobId": job_id},
        UpdateExpression="SET #st = :proc, startedAt = :now, leaseExpiresAt = :lease",
        ConditionExpression=(
            "batchId = :batch AND s3Key = :key AND "
            "(#st = :queued OR (#st = :proc AND leaseExpiresAt < :now))"
        ),
        ExpressionAttributeNames={"#st": "status"},
        ExpressionAttributeValues={
            ":batch": batch_id,
            ":key": s3_key,
            ":queued": "QUEUED",
            ":proc": "PROCESSING",
            ":now": now,
            ":lease": now + LEASE_SECONDS,
        },
        ReturnValues="ALL_NEW",
    )
    return resp["Attributes"]


def attempt_claim(table, job_id, batch_id, s3_key, worker_name):
    try:
        attrs = claim_job_conditional(table, job_id, batch_id, s3_key)
        return (worker_name, "CLAIMED", int(attrs["leaseExpiresAt"]))
    except ClientError as err:
        code = err.response["Error"].get("Code", "Unknown")
        return (worker_name, f"BLOCKED:{code}", None)


def main():
    ddb = boto3.resource("dynamodb", region_name=AWS_REGION)
    table = ddb.Table(TABLE_NAME)
    batch_id = f"batch-w3-idem-{int(time.time())}"
    created_ids = []

    try:
        # Scenario A: Two concurrent workers racing for one QUEUED job
        job_a = f"test-idem-race-{uuid.uuid4()}"
        s3_a = f"raw-audio/{batch_id}/{job_a}.wav"
        table.put_item(
            Item={
                "jobId": job_a,
                "batchId": batch_id,
                "s3Key": s3_a,
                "status": "QUEUED",
                "createdAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
        )
        created_ids.append(job_a)

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(attempt_claim, table, job_a, batch_id, s3_a, "Worker-1")
            f2 = pool.submit(attempt_claim, table, job_a, batch_id, s3_a, "Worker-2")
            res_a = [f1.result(), f2.result()]

        print("[Scenario A - Concurrent Race]", res_a)
        claimed_a = [r for r in res_a if r[1] == "CLAIMED"]
        blocked_a = [r for r in res_a if r[1] == "BLOCKED:ConditionalCheckFailedException"]
        assert len(claimed_a) == 1 and len(blocked_a) == 1, f"Unexpected race result: {res_a}"

        # Scenario B: Reclaiming a job whose worker crashed and 240s lease expired
        job_b = f"test-idem-crash-{uuid.uuid4()}"
        s3_b = f"raw-audio/{batch_id}/{job_b}.wav"
        now = int(time.time())
        table.put_item(
            Item={
                "jobId": job_b,
                "batchId": batch_id,
                "s3Key": s3_b,
                "status": "PROCESSING",
                "startedAt": now - 300,
                "leaseExpiresAt": now - 30,  # Expired 30s ago
                "createdAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
        )
        created_ids.append(job_b)

        res_b = attempt_claim(table, job_b, batch_id, s3_b, "Recovery-Worker")
        print("[Scenario B - Expired Lease Recovery]", res_b)
        assert res_b[1] == "CLAIMED" and res_b[2] > now, f"Failed lease recovery: {res_b}"

        print("PASS: Both idempotency (ConditionalCheckFailedException) and lease recovery verified.")
    finally:
        for jid in created_ids:
            table.delete_item(Key={"jobId": jid})
        print(f"Cleaned up {len(created_ids)} synthetic DynamoDB test items.")


if __name__ == "__main__":
    main()
