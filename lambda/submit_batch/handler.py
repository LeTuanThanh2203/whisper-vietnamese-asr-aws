"""Lambda handler for POST /jobs/batch — validates S3 objects, enqueues SQS jobs, and wakes EC2."""

import json
import os

import boto3
from botocore.exceptions import ClientError

AWS_REGION = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
s3 = boto3.client("s3", region_name=AWS_REGION)
sqs = boto3.client("sqs", region_name=AWS_REGION)
ec2 = boto3.client("ec2", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

ALLOWED_MODELS = {"tiny", "base"}
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB


def _cors_headers():
    return {
        "Access-Control-Allow-Origin": os.environ.get("ALLOWED_ORIGIN", "*"),
        "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Content-Type": "application/json",
    }


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": _cors_headers(),
        "body": json.dumps(body, ensure_ascii=False),
    }


def _ensure_worker_started(ec2_worker_id):
    if not ec2_worker_id:
        return "not_configured"
    try:
        desc = ec2.describe_instances(InstanceIds=[ec2_worker_id])
        state = desc["Reservations"][0]["Instances"][0]["State"]["Name"]
        if state == "stopped":
            ec2.start_instances(InstanceIds=[ec2_worker_id])
            return "starting_from_stopped"
        return state
    except ClientError as exc:
        return f"ec2_check_error:{exc.response['Error'].get('Code', 'Unknown')}"


def lambda_handler(event, context):
    """Verify uploaded audio via S3 head_object, update DynamoDB to QUEUED, push SQS, start EC2."""
    if event.get("httpMethod") == "OPTIONS":
        return _response(200, {"message": "OK"})

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    if not isinstance(body, dict):
        return _response(400, {"error": "Request body must be a JSON object"})

    bucket_name = os.environ["BUCKET_NAME"]
    queue_url = os.environ["QUEUE_URL"]
    table_name = os.environ["TABLE_NAME"]
    ec2_worker_id = os.environ.get("EC2_WORKER_ID", "").strip()

    batch_id = str(body.get("batchId", "")).strip()
    model_size = str(body.get("modelSize", "tiny")).strip().lower()
    scenario = str(body.get("scenario") or "adhoc").strip()
    jobs = body.get("jobs", [])

    if not batch_id or not isinstance(jobs, list) or len(jobs) == 0:
        return _response(400, {"error": "batchId and non-empty jobs list are required"})

    if model_size not in ALLOWED_MODELS:
        return _response(400, {"error": "modelSize must be 'tiny' or 'base'"})

    table = dynamodb.Table(table_name)
    queued_jobs = []

    for job in jobs:
        if not isinstance(job, dict):
            return _response(400, {"error": "Each item in jobs must be an object"})

        job_id = str(job.get("jobId", "")).strip()
        s3_key = str(job.get("s3Key", "")).strip()
        file_name = str(job.get("fileName", "")).strip()
        if not job_id or not s3_key:
            return _response(400, {"error": "Each job requires jobId and s3Key"})

        if not s3_key.startswith("raw-audio/"):
            return _response(400, {"error": f"Invalid s3Key prefix for job {job_id}"})

        try:
            head = s3.head_object(Bucket=bucket_name, Key=s3_key)
        except ClientError as exc:
            code = exc.response["Error"].get("Code", "")
            if code in ("404", "NoSuchKey"):
                return _response(
                    400,
                    {"error": f"Audio file not found in S3 for job {job_id}: {s3_key}"},
                )
            raise

        actual_size = int(head.get("ContentLength", 0))
        if actual_size <= 0:
            return _response(400, {"error": f"Uploaded file is empty for job {job_id}"})
        if actual_size > MAX_FILE_SIZE_BYTES:
            return _response(413, {"error": f"Actual S3 object exceeds 50 MB for job {job_id}"})

        try:
            table.update_item(
                Key={"jobId": job_id},
                UpdateExpression="SET #st = :queued, modelSize = :ms, scenario = :sc, fileSizeBytes = :sz",
                ConditionExpression="attribute_exists(jobId) AND #st = :pending",
                ExpressionAttributeNames={"#st": "status"},
                ExpressionAttributeValues={
                    ":queued": "QUEUED",
                    ":pending": "PENDING_UPLOAD",
                    ":ms": model_size,
                    ":sc": scenario,
                    ":sz": actual_size,
                },
            )
        except ClientError as exc:
            if exc.response["Error"].get("Code") == "ConditionalCheckFailedException":
                return _response(
                    409,
                    {"error": f"Job {job_id} does not exist or was already submitted"},
                )
            raise

        payload = {
            "jobId": job_id,
            "batchId": batch_id,
            "s3Key": s3_key,
            "modelSize": model_size,
            "fileName": file_name,
            "scenario": scenario,
        }
        sqs.send_message(QueueUrl=queue_url, MessageBody=json.dumps(payload, ensure_ascii=False))
        queued_jobs.append(job_id)

    worker_state = _ensure_worker_started(ec2_worker_id)

    return _response(
        200,
        {
            "batchId": batch_id,
            "queuedCount": len(queued_jobs),
            "jobIds": queued_jobs,
            "workerState": worker_state,
        },
    )
