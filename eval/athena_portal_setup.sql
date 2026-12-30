-- Khai báo theo lịch sử Athena ngày 30/12/2026. Thay <bucket> bằng tên bucket dự án.
-- Cấu hình đầu ra của trình soạn riêng tại s3://<bucket>/athena-results/portal-20261230/.

-- ecda5d61-9703-4f9c-8342-d423690c08cb
CREATE DATABASE IF NOT EXISTS whisper_asr_db;

-- d5a16132-4560-49ec-800a-226341a3ca8f
CREATE EXTERNAL TABLE IF NOT EXISTS whisper_asr_db.asr_jobs_analytics ( jobid STRING, batchid STRING, filename STRING, audioformat STRING, scenario STRING, modelsize STRING, createdat STRING, durationsec DOUBLE, processingtimems BIGINT, rtf DOUBLE, peakmemorymb DOUBLE, status STRING, completedat STRING, wer DOUBLE, cer DOUBLE
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES ('case.insensitive'='TRUE')
LOCATION 's3://<bucket>/analytics-data/';

-- f228174b-540d-4cdf-8b17-ce9ebb156631
CREATE EXTERNAL TABLE IF NOT EXISTS whisper_asr_db.portal_scores_20261230 ( jobid STRING, batchid STRING, filename STRING, modelsize STRING, scenario STRING, nw BIGINT, ew BIGINT, nc BIGINT, ec BIGINT, wer DOUBLE, cer DOUBLE, false_positive INT
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://<bucket>/portal-scores-20261230/';
