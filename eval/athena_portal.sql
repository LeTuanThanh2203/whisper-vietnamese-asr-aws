-- Amazon Athena v3 | 30/12/2026 | Hai lô Portal. Kết quả nằm trong docs/evidence/week4/athena/.
-- Năm SELECT từ lịch sử thực thi, mỗi câu độc lập. Bảng nguồn xem athena_portal_setup.sql.

-- 01_volume.csv | 8fa88f92-85b9-4e41-abda-c8f3ef118309
WITH jobs AS (
  SELECT * FROM whisper_asr_db.asr_jobs_analytics
  WHERE (modelsize = 'tiny' AND batchid = 'web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262')
     OR (modelsize = 'base' AND batchid = 'web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10')
)
SELECT COUNT(*) AS jobs, COUNT(DISTINCT jobid) AS unique_jobs,
       COUNT(DISTINCT filename) AS files, COUNT(DISTINCT batchid) AS batches,
       ROUND(SUM(durationsec), 3) AS audio_sec, SUM(processingtimems) / 1000.0 AS processing_sec
FROM jobs WHERE status = 'COMPLETED';

-- 02_models.csv | 631c650e-ac47-4ec3-b14d-23989a006323
WITH jobs AS (
  SELECT * FROM whisper_asr_db.asr_jobs_analytics
  WHERE (modelsize = 'tiny' AND batchid = 'web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262')
     OR (modelsize = 'base' AND batchid = 'web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10')
)
SELECT j.modelsize AS model, COUNT(*) AS jobs, COUNT(DISTINCT j.filename) AS files,
       COUNT(s.jobid) AS matched, COUNT_IF(s.nw > 0) AS speech_files,
       ROUND(100e0 * SUM(s.ew) / NULLIF(SUM(s.nw), 0), 2) AS wer_pct,
       ROUND(100e0 * SUM(s.ec) / NULLIF(SUM(s.nc), 0), 2) AS cer_pct,
       ROUND(SUM(j.processingtimems) / 1000e0, 3) AS processing_sec,
       ROUND(SUM(j.processingtimems) / NULLIF(1000e0 * SUM(j.durationsec), 0), 6) AS overall_rtf,
       MAX(j.peakmemorymb) AS peak_ram_mib, SUM(s.false_positive) AS false_positives
FROM jobs j LEFT JOIN whisper_asr_db.portal_scores_20261230 s
  ON j.jobid = s.jobid AND j.batchid = s.batchid AND j.filename = s.filename AND j.modelsize = s.modelsize
WHERE j.status = 'COMPLETED'
GROUP BY j.modelsize ORDER BY j.modelsize DESC;

-- 03_scenarios.csv | cc7be1ad-d351-4b58-b62a-bafce81bcac9
WITH jobs AS (
  SELECT * FROM whisper_asr_db.asr_jobs_analytics
  WHERE (modelsize = 'tiny' AND batchid = 'web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262')
     OR (modelsize = 'base' AND batchid = 'web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10')
)
SELECT s.scenario, j.modelsize AS model, COUNT(*) AS jobs, COUNT(DISTINCT j.filename) AS files,
       COUNT(s.jobid) AS matched, COUNT_IF(s.nw > 0) AS speech_files,
       ROUND(100e0 * SUM(s.ew) / NULLIF(SUM(s.nw), 0), 2) AS wer_pct,
       ROUND(100e0 * SUM(s.ec) / NULLIF(SUM(s.nc), 0), 2) AS cer_pct,
       ROUND(SUM(j.processingtimems) / 1000e0, 3) AS processing_sec,
       ROUND(SUM(j.processingtimems) / NULLIF(1000e0 * SUM(j.durationsec), 0), 6) AS overall_rtf,
       MAX(j.peakmemorymb) AS peak_ram_mib, SUM(s.false_positive) AS false_positives
FROM jobs j LEFT JOIN whisper_asr_db.portal_scores_20261230 s
  ON j.jobid = s.jobid AND j.batchid = s.batchid AND j.filename = s.filename AND j.modelsize = s.modelsize
WHERE j.status = 'COMPLETED'
GROUP BY s.scenario, j.modelsize ORDER BY s.scenario, j.modelsize DESC;

-- 04_status.csv | e23dadc1-9337-47b1-8912-b5fcf4398db7
WITH jobs AS (
  SELECT * FROM whisper_asr_db.asr_jobs_analytics
  WHERE (modelsize = 'tiny' AND batchid = 'web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262')
     OR (modelsize = 'base' AND batchid = 'web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10')
)
SELECT modelsize, status, COUNT(DISTINCT jobid) AS jobs,
       ROUND(100e0 * COUNT(DISTINCT jobid) / 35, 2) AS pct_planned_per_model
FROM jobs GROUP BY modelsize, status ORDER BY modelsize DESC, status;

-- 05_formats.csv | 879431e4-36a8-4660-b40a-a80c01500b54
WITH jobs AS (
  SELECT * FROM whisper_asr_db.asr_jobs_analytics
  WHERE (modelsize = 'tiny' AND batchid = 'web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262')
     OR (modelsize = 'base' AND batchid = 'web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10')
)
SELECT audioformat, COUNT(*) AS jobs, ROUND(AVG(durationsec), 2) AS avg_sec,
       MIN(durationsec) AS shortest_sec, MAX(durationsec) AS longest_sec,
       ROUND(AVG(rtf), 6) AS mean_rtf
FROM jobs WHERE status = 'COMPLETED' GROUP BY audioformat ORDER BY audioformat;
