param(
    [string]$VersionTag = (Get-Date -Format "yyyyMMddHHmmss"),
    [string]$KeyPairName = ""
)

$ErrorActionPreference = "Stop"
$Region = "us-east-1"
$StackName = "WhisperASRStack"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$TemplatePath = Join-Path $RepoRoot "infra\template.yaml"

$AccountId = aws sts get-caller-identity --region $Region --query "Account" --output text
if ($LASTEXITCODE -ne 0 -or -not $AccountId) { throw "Failed to retrieve AWS Account ID. Check AWS credentials." }

$BucketName = "whisper-asr-$AccountId-$Region"
$VpcId = aws ec2 describe-vpcs --region $Region --filters Name=isDefault,Values=true --query "Vpcs[0].VpcId" --output text
if ($LASTEXITCODE -ne 0 -or -not $VpcId -or $VpcId -eq "None") { throw "Default VPC not found in $Region." }

Write-Host "[1/4] Packaging Lambda functions (tag=$VersionTag)..."
$TempZipDir = Join-Path $env:TEMP "whisper_lambda_zips"
New-Item -ItemType Directory -Force -Path $TempZipDir | Out-Null

foreach ($fn in @("presign_upload", "submit_batch", "get_jobs")) {
    $SrcFile = Join-Path $RepoRoot "lambda\$fn\handler.py"
    if (-not (Test-Path $SrcFile)) { throw "Missing Lambda source: $SrcFile" }
    $ZipPath = Join-Path $TempZipDir "${fn}_${VersionTag}.zip"
    if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
    Compress-Archive -Path $SrcFile -DestinationPath $ZipPath -Force
    Write-Host "[2/4] Uploading ${fn}_${VersionTag}.zip -> s3://$BucketName/deploy-artifacts/"
    aws s3 cp $ZipPath "s3://$BucketName/deploy-artifacts/${fn}_${VersionTag}.zip" --region $Region | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Failed to upload ${fn}_${VersionTag}.zip to S3." }
}

Write-Host "[3/4] Updating CloudFormation stack $StackName ..."
aws cloudformation deploy `
    --stack-name $StackName `
    --template-file $TemplatePath `
    --region $Region `
    --parameter-overrides `
        LabRoleArn="arn:aws:iam::${AccountId}:role/LabRole" `
        VpcId="$VpcId" `
        KeyPairName="$KeyPairName" `
        DeployVersionTag="$VersionTag" `
    --tags `
        Project=WhisperVietnameseASR `
        Owner=24110148_24110128 `
        Environment=Development
if ($LASTEXITCODE -ne 0) { throw "CloudFormation deploy failed for $StackName." }

Write-Host "[4/4] Stack Outputs:"
aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs" --output table
if ($LASTEXITCODE -ne 0) { throw "Failed to read stack outputs." }

$ApiKeyId = aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs[?OutputKey=='ApiKeyId'].OutputValue" --output text
if ($LASTEXITCODE -ne 0) { throw "Failed to read ApiKeyId output." }
Write-Host "ApiKeyId: $ApiKeyId (retrieve key value securely in API Gateway Console -> API keys; DO NOT print or commit it)."
