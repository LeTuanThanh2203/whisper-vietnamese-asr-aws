"""Lambda handler for GET /jobs?batchId=... — queries GSI, resolves stale jobs, and wakes EC2."""

from decimal import Decimal
import json
import os
import time

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

AWS_REGION = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
s3 = boto3.client("s3", region_name=AWS_REGION)
sqs = boto3.client("sqs", region_name=AWS_REGION)
ec2 = boto3.client("ec2", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

PROCESSING_TIMEOUT_SEC = 960  # 3 x 300s SQS VisibilityTimeout + 60s buffer
PRESIGN_GET_EXPIRY_SECONDS = 900


class DecimalEncoder(json.JSONEncoder):
    """Serialize DynamoDB Decimal attributes as int or float."""

    def default(self, obj):
        if isinstance(obj, Decimal):
            return int(obj) if obj % 1 == 0 else float(obj)
        return super().default(obj)


def _cors_headers():
    return {
        "Access-Control-Allow-Origin": os.environ.get("ALLOWED_ORIGIN", "*"),
        "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key",
        "Access-Control-Allow-Methods": "GET,OPTIONS",
        "Content-Type": "application/json",
    }


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": _cors_headers(),
        "body": json.dumps(body, cls=DecimalEncoder, ensure_ascii=False),
    }


def _wake_worker_if_stopped(ec2_worker_id):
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


def _query_batch_items(table, gsi_name, batch_id):
    items = []
    kwargs = {
        "IndexName": gsi_name,
        "KeyConditionExpression": Key("batchId").eq(batch_id),
    }
    while True:
        res = table.query(**kwargs)
        items.extend(res.get("Items", []))
        last_key = res.get("LastEvaluatedKey")
        if not last_key:
            break
        kwargs["ExclusiveStartKey"] = last_key
    return items


def lambda_handler(event, context):
    """Query jobs by batchId GSI, time out crashed PROCESSING jobs, wake EC2, and sign downloads."""
    if event.get("httpMethod") == "OPTIONS":
        return _response(200, {"message": "OK"})

    params = event.get("queryStringParameters") or {}
    batch_id = str(params.get("batchId", "")).strip()
    if not batch_id:
        return _response(400, {"error": "Query parameter batchId is required"})

    bucket_name = os.environ["BUCKET_NAME"]
    queue_url = os.environ["QUEUE_URL"]
    table_name = os.environ["TABLE_NAME"]
    gsi_name = os.environ.get("GSI_NAME", "batchId-createdAt-index")
    ec2_worker_id = os.environ.get("EC2_WORKER_ID", "").strip()

    table = dynamodb.Table(table_name)
    items = _query_batch_items(table, gsi_name, batch_id)
    now_ts = int(time.time())
    has_queued = False

    for item in items:
        status = item.get("status")
        started_at = item.get("startedAt")

        # Mark stalled PROCESSING items (e.g. crashed across all 3 SQS deliveries to DLQ)
        if status == "PROCESSING" and started_at is not None and now_ts > int(started_at) + PROCESSING_TIMEOUT_SEC:
            try:
                table.update_item(
                    Key={"jobId": item["jobId"]},
                    UpdateExpression="SET #st = :failed, errorMessage = :err",
                    ConditionExpression="#st = :proc",
                    ExpressionAttributeNames={"#st": "status"},
                    ExpressionAttributeValues={
                        ":failed": "FAILED",
                        ":proc": "PROCESSING",
                        ":err": "Worker timeout / moved to DLQ",
                    },
                )
                item["status"] = "FAILED"
                item["errorMessage"] = "Worker timeout / moved to DLQ"
            except ClientError:
                pass

        if item.get("status") == "QUEUED":
            has_queued = True

        if item.get("status") == "COMPLETED":
            txt_key = item.get("transcriptTxtKey")
            srt_key = item.get("transcriptSrtKey")
            if txt_key:
                item["txtUrl"] = s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": bucket_name, "Key": txt_key},
                    ExpiresIn=PRESIGN_GET_EXPIRY_SECONDS,
                )
            if srt_key:
                item["srtUrl"] = s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": bucket_name, "Key": srt_key},
                    ExpiresIn=PRESIGN_GET_EXPIRY_SECONDS,
                )

    worker_state = "idle"
    if has_queued:
        worker_state = _wake_worker_if_stopped(ec2_worker_id)
    else:
        try:
            attrs = sqs.get_queue_attributes(
                QueueUrl=queue_url,
                AttributeNames=["ApproximateNumberOfMessages"],
            ).get("Attributes", {})
            if int(attrs.get("ApproximateNumberOfMessages", 0)) > 0:
                worker_state = _wake_worker_if_stopped(ec2_worker_id)
        except ClientError:
            pass

    return _response(
        200,
        {
            "batchId": batch_id,
            "count": len(items),
            "workerState": worker_state,
            "jobs": items,
        },
    )
