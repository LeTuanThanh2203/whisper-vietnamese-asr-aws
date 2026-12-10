# Vietnamese Speech Recognition with Self-Hosted Whisper (`Group: AI/ML`)

> **Đồ án môn học:** Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027  
> **Trường:** Đại học Công nghệ Kỹ thuật TP. HCM (HCM-UTE) — Khoa Công nghệ Thông tin  
> **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng  
> **Môi trường triển khai:** AWS Academy Learner Lab (`us-east-1`, `LabRole` & `LabInstanceProfile`)

---

## 1. Thành viên nhóm & Phân công chính

| Thành viên | MSSV | Vai trò & Phụ trách chính |
| :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Self-Hosted Whisper CPU Worker (`faster-whisper` `tiny`/`base`, `ffmpeg`), Dataset & Benchmark (`WER`/`CER`/`RTF`), Web Batch Portal, Amazon Athena & Video Demo |
| **Lê Tuấn Thành** | `24110128` | Thiết kế Kiến trúc Cloud, CloudFormation IaC (`foundation.yaml` → `template.yaml`), `S3`, `SQS + DLQ`, `DynamoDB + GSI`, `Lambda`, `API Gateway` (Throttling, API Key), `CloudWatch`, Kiểm thử bảo mật, Billing & Cleanup |

---

## 2. Kiến trúc tổng thể (Serverless Orchestration + On-Demand EC2 `t3.large` CPU Worker)

Hệ thống nhận diện giọng nói tiếng Việt theo lô (**Batch ASR**) không sử dụng `Amazon Transcribe`, tuân thủ đầy đủ ràng buộc **AWS Academy Learner Lab**:
- **Client Layer:** Web Batch ASR Portal chạy local (`Live Server` / `python -m http.server`) kết nối qua HTTPS + `x-api-key`, upload file trực tiếp lên S3 bằng Presigned PUT URL (giới hạn concurrency `3–5`, retry exponential backoff).
- **API & Orchestration Layer:** `Amazon API Gateway` (`REST`, Throttling `10 req/s` / Burst `20`, `API Key + Usage Plan`, `OPTIONS` `ApiKeyRequired=false`) → `AWS Lambda` (`presign_upload`, `submit_batch`, `get_jobs` dùng `LabRole`) → `Amazon SQS` (`asr-jobs-queue`, VisibilityTimeout `300s`, Long Polling `20s`) + `DLQ` (`asr-jobs-dlq`, `maxReceiveCount = 3`).
- **Compute & Storage Layer:**
  - `Amazon S3` (Bucket riêng tư: `Block all public access = ON`, `SSE-S3`, CORS qua IaC): `raw-audio/`, `transcripts/`, `analytics-data/`.
  - `Amazon DynamoDB` (`TranscriptionJobs`, `PAY_PER_REQUEST`, GSI `batchId-createdAt-index`): Atomic Conditional Write + `leaseExpiresAt = now + 240s` chống trùng lặp và tránh kẹt job khi Worker crash.
  - `Amazon EC2 t3.large` (`2 vCPU, 8 GiB RAM`, EBS `30 GiB gp3`, `LabInstanceProfile`, `Shutdown behavior = Stop`): Tự động chạy `faster-whisper` (`tiny`/`base`, `int8`, `Silero VAD`) + `ffmpeg 16kHz`, ưu tiên tự tắt bằng `sudo shutdown -h now` (`ec2.stop_instances` làm phương án phụ) khi hàng đợi rỗng 180s.
- **Analytics & Monitoring Layer:** `Amazon Athena` (`whisper_asr_db.asr_jobs_analytics`) & `Amazon CloudWatch` (Dashboard 4 widgets gồm `CPUCreditBalance` + 2 Alarms).

---

## 3. Cấu trúc thư mục Repository

```text
whisper-vietnamese-asr-aws/
├── README.md                       # Tổng quan kiến trúc
├── .gitignore                      # Loại trừ venv, secret, audio thô nặng & model weights
├── infra/                          # CloudFormation IaC (foundation.yaml -> template.yaml), deploy & cleanup
├── lambda/
│   ├── presign_upload/             # Cấp S3 Presigned PUT URL + validate format/size <= 50MB
│   ├── submit_batch/               # Kiểm head_object <= 50MB, nhận scenario, ghi DDB, đẩy SQS, wake-up EC2
│   └── get_jobs/                   # Query GSI batchId, đánh dấu timeout FAILED, fallback start EC2
├── worker/                         # EC2 t3.large Whisper worker, wrapper faster-whisper, ec2-setup.sh
├── frontend/                       # Web Batch ASR Portal (Live Server, Be Vietnam Pro, concurrency + backoff)
├── eval/
│   └── dataset/
│       └── ground_truth/           # metadata.csv, ground truth & scripts benchmark WER/CER/RTF + Athena SQL
├── tests/                          # Scripts kiểm thử Throttling (429), Idempotency/Lease, Fail-safe & DLQ
└── docs/
    ├── architecture/               # Sơ đồ kiến trúc (.png, .pdf) & link nguồn Lucidchart
    ├── evidence/                   # Ảnh minh chứng theo từng tuần (week1/ .. week4/)
    └── worklogs/                   # Nhật ký công việc hằng tuần (week1.md .. week4.md)
```

---

## 4. Quy ước Git & Gắn thẻ tài nguyên AWS

- **Nhánh làm việc:** Mỗi thành viên tự tạo nhánh tính năng riêng (ví dụ `feat/w1-infra-24110128`, `feat/w1-whisper-local-24110148`) và tự commit/push bằng **tài khoản GitHub cá nhân** của mình (không commit hộ).
- **Mốc commit hợp lệ:** Từ `04/12/2026` đến `01/01/2027`.
- **3 Tags chuẩn bắt buộc trên toàn bộ tài nguyên AWS:**
  - `Project`: `WhisperVietnameseASR`
  - `Owner`: `24110148_24110128`
  - `Environment`: `Development`
