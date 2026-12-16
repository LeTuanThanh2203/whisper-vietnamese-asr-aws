# Báo cáo & Worklog Tuần 2 (12/12/2026 – 18/12/2026)

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Đề tài** | Vietnamese Speech Recognition with Self-Hosted Whisper (`Group: AI/ML`) |
| **Học phần** | Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027 |
| **Giảng viên hướng dẫn** | TS. Huỳnh Xuân Phụng |
| **Môi trường AWS** | AWS Academy Learner Lab (`us-east-1`, Account `654654266887`, `LabRole` & `LabInstanceProfile`) |
| **Repository GitHub** | https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws |

---

## 1. Mục tiêu tuần
- Viết 3 hàm **AWS Lambda** (`presign_upload`, `submit_batch`, `get_jobs`) sử dụng `LabRole`, chuẩn hóa CORS, kiểm soát dung lượng `<= 50 MB`, truy vấn GSI và tự đánh thức EC2.
- Nâng cấp tại chỗ stack `WhisperASRStack` (`infra/template.yaml` + `infra/deploy.ps1`) bổ sung 3 Lambda, **API Gateway REST** (`dev`, `API Key + Usage Plan`, `OPTIONS` tắt API Key) và **`EC2 t3.large`** (`LabInstanceProfile`, `30 GiB gp3`, `Shutdown=stop`).
- Cài đặt môi trường `faster-whisper` (`tiny`/`base`, `int8`, `Silero VAD`) + `ffmpeg` + `systemd` trên `EC2 t3.large`, hoàn thiện bộ dataset `30–40` file 5 kịch bản và kiểm thử End-to-End luồng `S3 → SQS → EC2 Worker → DynamoDB/S3 → Auto-Stop` (chạy lại 5 mẫu Tuần 1 trên EC2 để đo tốc độ thực tế).

---

## 2. Công việc, Số giờ thực tế & Lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :---: | :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | EC2 `ec2-setup.sh`, `worker.py`, `systemd`, mở rộng dataset 30–40 file, test E2E | `[Điền]h` | `[Dán link commit của 24110148]` |
| **Lê Tuấn Thành** | `24110128` | Kế hoạch W2, 3 Lambda Handlers, nâng cấp `WhisperASRStack` (`template.yaml` + `deploy.ps1`), test API & quyền `LabRole`, Evidence | `[4.5h hiện tại — cập nhật tổng cuối tuần]` | [`64daf39`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39) *(tiếp tục cập nhật commit infra)* |

### Chi tiết đầu việc từng thành viên
- **Lê Tuấn Thành (`24110128`):**
  - Lập kế hoạch phối hợp Tuần 2 (`16/12–18/12`) và tách hướng dẫn triển khai chi tiết dựa trên hiện trạng stack `WhisperASRStack` (`654654266887`, `us-east-1`).
  - Viết hoàn chỉnh 3 hàm AWS Lambda (`lambda/presign_upload/handler.py`, `lambda/submit_batch/handler.py`, `lambda/get_jobs/handler.py`) và kiểm thử cục bộ (`py_compile` + `unittest` với `boto3` mock).
  - Viết `infra/template.yaml` (kế thừa nguyên 5 Logical IDs Tuần 1, bổ sung 3 Lambda, API Gateway REST Stage `dev` + `API Key` + `Usage Plan`, và `EC2 t3.large`) kèm script đóng gói & deploy tự động `infra/deploy.ps1`.
  - *(Đang thực hiện tiếp):* Chạy `deploy.ps1` trên `us-east-1`, test độc lập API & quyền `ec2:StartInstances` của `LabRole`, phối hợp test E2E cùng Vinh và chụp Ảnh 1–3.
  - *Link commit/PR:*
    - [3 AWS Lambda Handlers](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39)
    - `[Dán thêm link commit/PR cho infra/template.yaml, infra/deploy.ps1, evidence, worklog sau khi push]`

- **Dương Duy Vinh (`24110148`):**
  - `[Đang cập nhật]` Cấu hình `worker/ec2-setup.sh` và viết `worker/worker.py` (Atomic Lease `240s`, `ffmpeg 16kHz`, `Decimal`, `ApproximateReceiveCount >= 3`, Auto-Stop `sudo shutdown -h now`) cùng `systemd` (`whisper-worker.service`).
  - `[Đang cập nhật]` Mở rộng bộ dataset đủ `30–40` file audio 5 kịch bản (`eval/dataset/`) và phối hợp chạy lại 5 mẫu Tuần 1 / test End-to-End trên `EC2 t3.large`.
  - *Link commit/PR:* `[Vinh tự commit từ tài khoản GitHub cá nhân và dán link tại đây]`

---

## 3. Kết quả đạt được

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **3 AWS Lambda Handlers** | Đã hoàn thiện mã nguồn (`64daf39`) & pass `3/3` unit test cục bộ (`py_compile` + `unittest` mock `boto3`) | Không hardcode secret; dùng `LabRoleArn` qua Parameter |
| **CloudFormation (`template.yaml` + `deploy.ps1`)** | Đã hoàn thiện mã nguồn & pass kiểm tra cú pháp YAML/PowerShell; `[cập nhật UPDATE_COMPLETE sau khi deploy thật]` | Giữ nguyên 5 Logical IDs W1, không tạo `AWS::IAM::Role`, gắn đủ 3 Tags |
| **API Gateway (`dev`) & `EC2 t3.large`** | `[Chờ chạy deploy.ps1 & test API độc lập]` | `API Key + Usage Plan`; `OPTIONS` `ApiKeyRequired=false`; `30 GiB gp3`, `Shutdown=Stop` |
| **Whisper Worker & Test E2E 5 file** | `[Vinh & Thành cập nhật kết quả thực tế sau khi test trên AWS]` | Kiểm chứng `ec2:StartInstances`, output `.txt/.srt/.json` và `Auto-Stop` |

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Lỗi kiểm tra kiểu `fileSize` với `bool` và tên file kèm đường dẫn ở `presign_upload`** | Trong Python, `bool` kế thừa `int` nên `isinstance(True, (int, float))` trả `True`; tên file client có thể chứa `../`. | Chặn tường minh `isinstance(file_size, bool)` và chuẩn hóa `os.path.basename()` trước khi kiểm tra đuôi file. |
| **Rủi ro xung đột `StageKeys` API Key & lỗi đường dẫn chạy `deploy.ps1`** | Khai báo đồng thời `StageKeys` trên `ApiKey` và `ApiStages` trên `UsagePlan` dễ kẹt race lúc deploy; script phụ thuộc thư mục đứng khi chạy. | Gắn stage tập trung qua `UsagePlan` + `UsagePlanKey` và dùng `$PSScriptRoot` để `deploy.ps1` chạy đúng từ mọi thư mục. |
| `[Sự cố khi deploy thật / test E2E nếu phát sinh]` | `[VD: CORS preflight, Content-Type mismatch, quyền LabRole...]` | `[Ghi cách xử lý thực tế đã áp dụng]` |

---

## 5. Kế hoạch Tuần 3 (19/12/2026 – 25/12/2026)
- Xây dựng **Web Batch ASR Portal** chạy local (`Live Server`), bật **Throttling API Gateway** (`10 req/s`, `Burst = 20`) và viết 3 script kiểm thử (`test_throttling.py`, `test_idempotency.py`, `test_dlq_corrupt.py`).
- Cập nhật `infra/template.yaml` bổ sung **CloudWatch Dashboard** (`4` widgets gồm `CPUCreditBalance`) và **2 Alarms** (`SQS-DLQ-NotEmpty`, `Lambda-Errors-Alarm`).
- Thiết lập **Amazon Athena** (`whisper_asr_db.asr_jobs_analytics`) và chạy 5 câu SQL phân tích trên `analytics-data/`.

---

## 6. Tài liệu & Minh chứng đính kèm
- **Repository:** https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws
- **Worklog Tuần 2:** `docs/worklogs/week2.md`
- **File minh chứng:** Ảnh AWS Console (Lambda, API Gateway, EC2 `t3.large`, S3/DynamoDB), log Worker & lịch sử commit lưu tại `docs/evidence/week2/`.

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | :---: | :--- | :--- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Kế hoạch & Điều phối Tuần 2:** Đối chiếu tiến độ thực tế sau Tuần 1, sắp xếp lịch triển khai 3 ngày (`16/12–18/12`), thiết kế Interface Contract giữa API và Worker, và soạn hướng dẫn thực hành riêng. | **Kế hoạch & Điều phối:** Tự rà soát tiến độ thực tế trên GitHub, thống nhất giao tiếp JSON với Vinh và tự ghi nhận đúng giờ làm thực tế. |
| | `Antigravity` | **3 AWS Lambda Handlers & Unit Test:** Sinh khung code Python 3.11 (`presign_upload`, `submit_batch`, `get_jobs`) và bộ unit test cục bộ mock `boto3` để kiểm tra luồng xử lý. | **Kiểm tra logic & Commit (`64daf39`):** Tự kiểm tra các điều kiện biên (chặn `bool`/path traversal, `head_object <= 50 MB`, `ConditionExpression` `409`, GSI `batchId`, timeout `960s`, `DecimalEncoder`) và tự commit/push bằng tài khoản cá nhân `24110128`. |
| | `Antigravity` | **CloudFormation & Script Deploy (`infra/template.yaml`, `deploy.ps1`):** Sinh khung YAML nâng cấp `WhisperASRStack` (3 Lambda, API Gateway + Key, EC2 `t3.large`) và script PowerShell đóng gói `.zip`. | **Kiểm tra IaC & Chuẩn bị deploy:** Tự đối chiếu giữ nguyên 5 Logical IDs Tuần 1, không tạo `AWS::IAM::Role`, tách `StageKeys` dùng `UsagePlan`, kiểm tra cú pháp YAML/PowerShell, chuẩn bị deploy thật trên `us-east-1` và chụp minh chứng. |
| **Dương Duy Vinh**<br>(`24110148`) | `[Vinh điền công cụ AI hoặc "Không sử dụng"]` | `[Vinh bổ sung phần AI hỗ trợ cho worker.py / ec2-setup.sh / dataset nếu có]` | `[Vinh tự kiểm tra, cài đặt thật trên EC2 t3.large, chạy benchmark/test E2E và tự commit bằng tài khoản cá nhân]` |

- **Cam kết vận hành thật & vấn đáp:** Tất cả tài nguyên Tuần 2 đều triển khai và chạy thực tế trên **AWS Academy Learner Lab (`us-east-1`, Account `654654266887`)**, dùng `LabRole`/`LabInstanceProfile`, gắn đủ 3 Tags (`Project`, `Owner`, `Environment`), dừng `EC2 t3.large` ngay sau mỗi buổi test và có đầy đủ ảnh chụp hiển thị Account ID, Region và thời gian thực.
