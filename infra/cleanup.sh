#!/usr/bin/env bash
set -euo pipefail

# Learner Lab cleanup script for WhisperASRStack (run ONLY after exporting CSVs,
# Billing/Budget screenshots, CloudWatch screenshots, and finishing the Demo Video).

REGION="${AWS_DEFAULT_REGION:-us-east-1}"
STACK_NAME="${STACK_NAME:-WhisperASRStack}"
GLUE_DB="${GLUE_DB:-whisper_asr_db}"

ACCOUNT_ID="$(aws sts get-caller-identity --region "$REGION" --query "Account" --output text)"
echo "Target AWS Account : $ACCOUNT_ID"
echo "Target Region      : $REGION"
echo "Target Stack       : $STACK_NAME"
echo "Target Glue DB     : $GLUE_DB"
echo ""

if [ "${CONFIRM_DELETE:-}" != "DELETE" ]; then
  read -rp "Type DELETE to permanently remove $STACK_NAME and its data: " ANSWER
  if [ "$ANSWER" != "DELETE" ]; then
    echo "Aborted. No resources were modified."
    exit 1
  fi
fi

echo "[1/5] Emptying S3 bucket from stack outputs (if stack exists)..."
BUCKET="$(aws cloudformation describe-stacks \
  --region "$REGION" \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='AudioBucketName'].OutputValue" \
  --output text 2>/dev/null || echo "")"

if [ -n "$BUCKET" ] && [ "$BUCKET" != "None" ]; then
  echo "  Removing all objects from s3://${BUCKET} ..."
  aws s3 rm "s3://${BUCKET}" --recursive --region "$REGION"
else
  echo "  No AudioBucketName output found (stack may already be deleted)."
fi

echo "[2/5] Deleting Athena/Glue database ${GLUE_DB} (if exists)..."
aws glue delete-database --name "$GLUE_DB" --region "$REGION" 2>/dev/null || echo "  Glue database not found or already deleted."

echo "[3/5] Deleting CloudFormation stack ${STACK_NAME}..."
STACK_STATUS="$(aws cloudformation describe-stacks \
  --region "$REGION" \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].StackStatus" \
  --output text 2>/dev/null || echo "NONE")"

if [ "$STACK_STATUS" != "NONE" ]; then
  aws cloudformation delete-stack --stack-name "$STACK_NAME" --region "$REGION"
  echo "  Waiting for DELETE_COMPLETE..."
  aws cloudformation wait stack-delete-complete --stack-name "$STACK_NAME" --region "$REGION"
else
  echo "  Stack ${STACK_NAME} not found."
fi

echo "[4/5] Deleting Lambda/Whisper CloudWatch Log Groups..."
LOG_GROUPS="$(aws logs describe-log-groups \
  --region "$REGION" \
  --query "logGroups[?contains(logGroupName, 'WhisperASR') || contains(logGroupName, 'whisper')].logGroupName" \
  --output text 2>/dev/null || echo "")"

if [ -n "$LOG_GROUPS" ] && [ "$LOG_GROUPS" != "None" ]; then
  for lg in $LOG_GROUPS; do
    echo "  Deleting log group: $lg"
    aws logs delete-log-group --log-group-name "$lg" --region "$REGION" || true
  done
else
  echo "  No matching Whisper CloudWatch log groups found."
fi

echo "[5/5] Verification (remaining resources should be empty):"
echo "--- EBS available volumes ---"
aws ec2 describe-volumes --region "$REGION" --filters Name=status,Values=available --query "Volumes[*].VolumeId" --output text || true
echo "--- S3 buckets ---"
aws s3 ls || true
echo "--- DynamoDB tables ---"
aws dynamodb list-tables --region "$REGION" --query "TableNames" --output text || true
echo "--- SQS queues ---"
aws sqs list-queues --region "$REGION" --query "QueueUrls" --output text || true
echo "--- Glue databases ---"
aws glue get-databases --region "$REGION" --query "DatabaseList[*].Name" --output text || true
echo "--- Whisper CloudWatch log groups ---"
aws logs describe-log-groups --region "$REGION" --query "logGroups[?contains(logGroupName, 'whisper') || contains(logGroupName, 'WhisperASR')].logGroupName" --output text || true
echo "CLEANUP DONE!"
