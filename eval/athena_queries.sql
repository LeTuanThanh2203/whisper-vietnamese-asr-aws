-- Bản mẫu. benchmark_aws_batch.py thay <bucket> và <run-id> bằng thông tin lần đo.
-- Chạy từng lệnh riêng trong Athena. Lưu kết quả ở s3://<bucket>/athena-results/.
CREATE DATABASE IF NOT EXISTS whisper_asr_db;

CREATE EXTERNAL TABLE IF NOT EXISTS whisper_asr_db.asr_jobs_analytics (
  jobid STRING, batchid STRING, filename STRING, audioformat STRING,
  scenario STRING, modelsize STRING, createdat STRING, durationsec DOUBLE,
  processingtimems BIGINT, rtf DOUBLE, peakmemorymb DOUBLE, status STRING,
  completedat STRING, wer DOUBLE, cer DOUBLE
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES ('case.insensitive'='TRUE')
LOCATION 's3://<bucket>/analytics-data/';

-- 1. Khối lượng xử lý của cả hai mô hình. Mỗi mẫu được phiên âm hai lần.
-- Thời gian đo trong worker bao gồm I/O và FFmpeg, không phải CPU time thuần.
SELECT COUNT(*) AS jobs, COUNT(DISTINCT filename) AS unique_files,
       ROUND(SUM(durationsec)/60.0, 2) AS audio_minutes,
       ROUND(SUM(processingtimems)/1000.0, 2) AS processing_seconds
FROM whisper_asr_db.asr_jobs_analytics
WHERE batchid = concat('w3-<run-id>-', modelsize, '-', scenario) AND status='COMPLETED';

-- 2. So sánh Tiny và Base. Mỗi dòng dự kiến có 35 file, 5 kịch bản và 30 file có lời.
-- AVG là trung bình từng tệp. WER/CER toàn bộ lời nói được tính riêng trong CSV.
SELECT modelsize, COUNT(*) AS jobs, COUNT(DISTINCT filename) AS files,
       COUNT(DISTINCT scenario) AS scenarios, COUNT(wer) AS scored_files,
       ROUND(AVG(rtf), 3) AS avg_rtf, ROUND(AVG(processingtimems)/1000.0, 2) AS avg_sec,
       ROUND(AVG(wer)*100, 2) AS avg_wer_pct, ROUND(AVG(cer)*100, 2) AS avg_cer_pct,
       ROUND(AVG(peakmemorymb), 1) AS avg_ram_mb
FROM whisper_asr_db.asr_jobs_analytics
WHERE batchid = concat('w3-<run-id>-', modelsize, '-', scenario) AND status='COMPLETED'
GROUP BY modelsize ORDER BY modelsize;

-- 3. Phân tích từng kịch bản. Không có lời tham chiếu thì WER và CER là NULL.
SELECT scenario, modelsize, COUNT(*) AS jobs, COUNT(wer) AS scored_files,
       ROUND(AVG(wer)*100, 2) AS avg_wer_pct, ROUND(AVG(cer)*100, 2) AS avg_cer_pct,
       ROUND(AVG(rtf), 3) AS avg_rtf
FROM whisper_asr_db.asr_jobs_analytics
WHERE batchid = concat('w3-<run-id>-', modelsize, '-', scenario) AND status='COMPLETED'
GROUP BY scenario, modelsize ORDER BY scenario, modelsize;

-- 4. Tỷ lệ theo 70 lượt dự kiến. Worker hiện chỉ ghi JSON khi hoàn tất.
-- Không coi các bản ghi còn thiếu là FAILED. Đối chiếu trạng thái với GET /jobs.
SELECT status, COUNT(DISTINCT jobid) AS jobs,
       ROUND(100.0 * COUNT(DISTINCT jobid) / 70, 2) AS pct_of_planned
FROM whisper_asr_db.asr_jobs_analytics
WHERE batchid = concat('w3-<run-id>-', modelsize, '-', scenario)
GROUP BY status ORDER BY status;

-- 5. Thời lượng và tốc độ theo định dạng âm thanh.
SELECT audioformat, COUNT(*) AS jobs, ROUND(AVG(durationsec), 2) AS avg_seconds,
       ROUND(MIN(durationsec), 2) AS shortest_sec, ROUND(MAX(durationsec), 2) AS longest_sec,
       ROUND(AVG(rtf), 3) AS avg_rtf
FROM whisper_asr_db.asr_jobs_analytics
WHERE batchid = concat('w3-<run-id>-', modelsize, '-', scenario) AND status='COMPLETED'
GROUP BY audioformat ORDER BY audioformat;
