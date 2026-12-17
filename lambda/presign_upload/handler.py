"""Lambda handler for POST /jobs/presign — issues S3 Presigned PUT URLs."""

from datetime import datetime, timezone
import json
import os
import uuid

import boto3

AWS_REGION = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
s3 = boto3.client("s3", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB
PRESIGN_EXPIRY_SECONDS = 300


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


def lambda_handler(event, context):
    """Validate audio metadata, record PENDING_UPLOAD in DynamoDB, and return Presigned PUT URL."""
    if event.get("httpMethod") == "OPTIONS":
        return _response(200, {"message": "OK"})

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    if not isinstance(body, dict):
        return _response(400, {"error": "Request body must be a JSON object"})

    bucket_name = os.environ["BUCKET_NAME"]
    table_name = os.environ["TABLE_NAME"]

    raw_file_name = str(body.get("fileName", "")).strip()
    file_name = os.path.basename(raw_file_name)
    batch_id = str(
        body.get("batchId") or f"batch-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    ).strip()
    content_type = str(body.get("contentType") or "application/octet-stream").strip()
    file_size = body.get("fileSize")

    if not file_name:
        return _response(400, {"error": "Missing fileName"})

    _, ext = os.path.splitext(file_name.lower())
    if ext not in ALLOWED_EXTENSIONS:
        return _response(
            400,
            {"error": f"Unsupported file extension '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}"},
        )

    if isinstance(file_size, bool) or not isinstance(file_size, (int, float)) or file_size <= 0:
        return _response(400, {"error": "fileSize must be a positive number"})

    if file_size > MAX_FILE_SIZE_BYTES:
        return _response(
            413,
            {"error": f"Payload Too Large: max 50 MB ({MAX_FILE_SIZE_BYTES} bytes)"},
        )

    job_id = str(uuid.uuid4())
    s3_key = f"raw-audio/{batch_id}/{job_id}{ext}"
    created_at = datetime.now(timezone.utc).isoformat()

    presigned_url = s3.generate_presigned_url(
        ClientMethod="put_object",
        Params={
            "Bucket": bucket_name,
            "Key": s3_key,
            "ContentType": content_type,
        },
        ExpiresIn=PRESIGN_EXPIRY_SECONDS,
    )

    table = dynamodb.Table(table_name)
    table.put_item(
        Item={
            "jobId": job_id,
            "batchId": batch_id,
            "fileName": file_name,
            "audioFormat": ext.lstrip("."),
            "s3Key": s3_key,
            "status": "PENDING_UPLOAD",
            "createdAt": created_at,
        }
    )

    return _response(
        200,
        {
            "jobId": job_id,
            "batchId": batch_id,
            "s3Key": s3_key,
            "uploadUrl": presigned_url,
            "requiredHeaders": {"Content-Type": content_type},
            "expiresIn": PRESIGN_EXPIRY_SECONDS,
        },
    )
