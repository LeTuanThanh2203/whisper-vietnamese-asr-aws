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
- Viết 3 hàm **AWS Lambda** (`presign_upload`, `submit_batch`, `get_jobs`) dùng `LabRole`, chuẩn hóa CORS, kiểm soát kích thước file `<= 50 MB`, truy vấn GSI và tự đánh thức EC2.
- Nâng cấp tại chỗ stack `WhisperASRStack` (`infra/template.yaml` + `infra/deploy.ps1`) bổ sung 3 Lambda, **API Gateway REST** (`dev`, `API Key + Usage Plan`, `OPTIONS` tắt API Key) và **EC2 `t3.large`** (`LabInstanceProfile`, EBS `30 GiB gp3`, `Shutdown=stop`).
- Triển khai thật lên AWS Learner Lab (`us-east-1`), kiểm thử độc lập từng thành phần API / S3 / DynamoDB / SQS và **kiểm chứng thực tế quyền `ec2:StartInstances` của `LabRole`**.
- Cài đặt `faster-whisper` (`tiny`/`base`, `int8`, `Silero VAD`) + `ffmpeg` + `systemd` lên EC2 `t3.large`, mở rộng bộ mẫu `35` file 5 kịch bản và chạy kiểm thử End-to-End luồng `S3 → SQS → EC2 Worker → DynamoDB/S3 → Auto-Stop`.

---

## 2. Công việc, Số giờ thực tế & Lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :---: | :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Mở rộng dataset 35 mẫu, `ec2-setup.sh`, `worker.py`, `systemd`, chạy E2E & benchmark EC2 | `[Điền tổng giờ thực tế — ≥ 8h và bù 6h W1]` | [`1eef225`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1eef225), [`cf629cc`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/cf629cc) ([PR #4](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/4)) |
| **Lê Tuấn Thành** | `24110128` | Kế hoạch W2, 3 Lambda Handlers, nâng cấp `WhisperASRStack`, deploy CloudShell, test API/`LabRole`, cài EC2 Worker, Evidence | `7,0 giờ` *(đang làm tiếp test E2E 5 file, cập nhật tổng ≥ 8h cuối buổi)* | [`64daf39`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39), [`d0f4983`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/d0f4983) *(cập nhật tiếp commit evidence/worklog)* |

### Chi tiết đầu việc từng thành viên
- **Lê Tuấn Thành (`24110128`):**
  - Lập kế hoạch phối hợp Tuần 2 (`16/12–18/12`), thống nhất Interface Contract với Vinh (DynamoDB Lease `240s`, SQS JSON payload, S3 prefix, `x-api-key`).
  - Viết hoàn chỉnh 3 hàm AWS Lambda ([`presign_upload`](../../lambda/presign_upload/handler.py), [`submit_batch`](../../lambda/submit_batch/handler.py), [`get_jobs`](../../lambda/get_jobs/handler.py)) và kiểm thử cục bộ (`py_compile` + `unittest` mock `boto3`).
  - Viết [`infra/template.yaml`](../../infra/template.yaml) (kế thừa 5 Logical IDs Tuần 1, bổ sung 3 Lambda dùng `LabRole`, API Gateway `WhisperASRApi` Stage `dev` + `WhisperPortalKey` + `WhisperUsagePlan`, và `EC2 t3.large`) kèm [`infra/deploy.ps1`](../../infra/deploy.ps1).
  - Đóng gói 3 file `.zip` Lambda chuẩn cấu trúc root trên **AWS CloudShell (`us-east-1`)**, upload lên `s3://whisper-asr-654654266887-us-east-1/deploy-artifacts/` và chạy `aws cloudformation update-stack` nâng cấp tại chỗ stack `WhisperASRStack` đạt **`UPDATE_COMPLETE`** kèm đủ 3 Tags (`Project`, `Owner`, `Environment`).
  - Hoàn thành **5 phép thử độc lập (Bước 4.1)** trên trình duyệt & AWS Console: (1) truy cập trực tiếp URL không có `x-api-key` nhận `403 Forbidden`; (2) test `POST /jobs/presign` (`200`, sinh `jobId` & `uploadUrl`, ghi `PENDING_UPLOAD` vào DynamoDB); (3) upload file test lên S3 `raw-audio/batch-w2-test-01/`; (4) test `POST /jobs/batch` kiểm chứng S3 `head_object`, chuyển DynamoDB `QUEUED`, đẩy SQS `Messages available = 1` và **test thực tế quyền `ec2:StartInstances` của `LabRole`** (trả `"workerState": "starting_from_stopped"`, EC2 tự chuyển `Stopped → Pending → Running`); (5) test `GET /jobs?batchId=batch-w2-test-01` (`200`, query GSI trả `QUEUED`). Sau test đã Purge SQS và Stop EC2.
  - Cài đặt & kích hoạt Worker lên `EC2 t3.large` qua trình duyệt: chạy `sudo bash worker/ec2-setup.sh` (tải sẵn `tiny`/`base` vào `/opt/whisper-models/`), bổ sung `AUTO_STOP=1` vào `/etc/whisper-worker.env` và bật `systemd` (`systemctl enable --now whisper-worker` → `active (running)`, `Polling SQS, auto_stop=True`).
  - Chụp và lưu 9 ảnh minh chứng giai đoạn hạ tầng, test độc lập & setup EC2 Worker (`01_lambda_functions.jpg`, `02_api_gateway_stage.jpg`, `03_ec2_t3large_worker.jpg`, `test_01`..`test_05`, `e2e_01_worker_active.jpg`) tại `docs/evidence/week2/`.
  - *(Đang thực hiện tiếp):* Chạy End-to-End 5 file `.wav` thật trên AWS Console (Bước 4.2), chụp Ảnh 4–6 & merge PR vào `main`.
  - *Link commit/PR:*
    - [3 AWS Lambda Handlers (`64daf39`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39)
    - [CloudFormation Stack Upgrade & Deploy Script (`d0f4983`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/d0f4983) · [Merge PR #4 vào nhánh Thanh (`f70013c`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/f70013c)

- **Dương Duy Vinh (`24110148`):**
  - Hoàn thiện script dựng tập dữ liệu 35 đoạn tiếng Việt cho 5 kịch bản ([`eval/build_week2_dataset.py`](../../eval/build_week2_dataset.py), [`eval/dataset/metadata.csv`](../../eval/dataset/metadata.csv) + ground truth `01.txt`..`35.txt`).
  - Viết script cài đặt EC2 ([`worker/ec2-setup.sh`](../../worker/ec2-setup.sh)), service systemd ([`worker/whisper-worker.service`](../../worker/whisper-worker.service) đã nạp `/etc/whisper-worker.env`) và hoàn chỉnh worker xử lý SQS → `ffmpeg` → `faster-whisper` → S3 `.txt`/`.srt`/`.json` → DynamoDB Lease `240s` → Auto-Stop `180s` ([`worker/worker.py`](../../worker/worker.py)).
  - *(Đang cập nhật tiếp):* Chạy benchmark mới trên `EC2 t3.large`, hoàn thiện test E2E cùng Thành và bổ sung minh chứng.
  - *Link commit/PR:*
    - [Week 2 Dataset & EC2 Setup (`1eef225`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1eef225) · [SQS Worker Implementation (`cf629cc`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/cf629cc) · [Merge PR #4 (`73a85e8`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/73a85e8)

---

## 3. Kết quả đạt được

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **3 AWS Lambda Handlers** | Đã viết & deploy thật lên AWS (`whisper-presign-upload`, `whisper-submit-batch`, `whisper-get-jobs`), chạy thông qua toàn bộ 5 phép thử Bước 4.1 | Runtime `Python 3.11`, dùng `LabRoleArn` qua Parameter, không hardcode secret |
| **CloudFormation (`WhisperASRStack`)** | Nâng cấp tại chỗ bằng `infra/template.yaml` qua AWS CloudShell → **`UPDATE_COMPLETE`** | Region `us-east-1`, giữ nguyên 5 Logical IDs W1, không tạo `AWS::IAM::Role`, gắn đủ 3 Tags (`Project`, `Owner`, `Environment`) |
| **API Gateway (`WhisperASRApi`)** | Tạo Stage **`dev`**, `WhisperPortalKey` + `WhisperUsagePlan`; test truy cập ngoài không có `x-api-key` trả `403 Forbidden`; pass `POST /jobs/presign`, `POST /jobs/batch`, `GET /jobs` | Bật `ApiKeyRequired: true` trên 3 route chính; `OPTIONS` tắt API Key để mở CORS |
| **`EC2 t3.large` & Quyền `LabRole`** | Khởi tạo `whisper-asr-worker-t3large` (`t3.large`, `LabInstanceProfile`, EBS `30 GiB gp3`, `Shutdown=stop`). **Đã test thật quyền `ec2:StartInstances`:** trả `"workerState": "starting_from_stopped"`, EC2 tự khởi động `Stopped → Pending → Running` | Trong giới hạn ≤ `large` & ≤ `100 GB` EBS; đã Stop instance và Purge SQS ngay sau Bước 4.1 |
| **Whisper Worker & Test E2E 5 file** | Đã cài `worker.py` (`cf629cc`), tải sẵn `tiny`/`base`, thêm `AUTO_STOP=1` và bật dịch vụ `whisper-worker` (`active (running)`, `auto_stop=True`) trên `EC2 t3.large`; `[Đang tiến hành chạy test E2E 5 file .wav thật]` | Kiểm chứng luồng `S3 → SQS → EC2 → DynamoDB/S3` và `Auto-Stop` sau `180s` |

- **Kết quả kiểm tra thực tế quyền `LabRole` (`ec2:StartInstances` — bổ sung theo nhận xét Tuần 1):** Đạt. Khi `whisper-asr-worker-t3large` ở trạng thái `Stopped`, gọi `POST /jobs/batch` qua Lambda `whisper-submit-batch` (chạy bằng `LabRole`) trả `"workerState": "starting_from_stopped"` và instance tự chuyển `Stopped → Pending → Running` trên EC2 Console ([minh chứng `test_04_batch_labrole_ec2.jpg`](../evidence/week2/test_04_batch_labrole_ec2.jpg)).

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Lỗi kiểm tra kiểu `fileSize` với `bool` và tên file kèm đường dẫn ở `presign_upload`** | Trong Python, `bool` kế thừa `int` nên `isinstance(True, (int, float))` trả `True`; tên file client có thể chứa `../`. | Chặn tường minh `isinstance(file_size, bool)` và chuẩn hóa `os.path.basename()` trước khi kiểm tra đuôi file. |
| **Rủi ro xung đột `StageKeys` API Key & lỗi đường dẫn chạy `deploy.ps1`** | Khai báo đồng thời `StageKeys` trên `ApiKey` và `ApiStages` trên `UsagePlan` dễ kẹt lúc deploy; script phụ thuộc thư mục đứng khi chạy. | Gắn stage tập trung qua `UsagePlan` + `UsagePlanKey` và dùng `$PSScriptRoot` trong `deploy.ps1`. |
| **Lỗi `git clone` trên AWS CloudShell hỏi Username/Password và dán chồng lệnh vào prompt `Password:`** | Lệnh clone nháp dùng sai URL repo (`Vinh24110148/...` không công khai) nên Git dừng chờ nhập tài khoản, khiến cụm lệnh dán tiếp theo bị nuốt vào chuỗi mật khẩu. | Nhấn `Ctrl + C` về dấu nhắc sạch, xóa thư mục dở và chạy lại đúng URL repo công khai `LeTuanThanh2203/whisper-vietnamese-asr-aws.git` (`update-stack` thành công). |
| **Chẩn đoán kiểm tra S3 `head_object` (`400`) & tái kiểm chứng `starting_from_stopped` khi `jobId` đã sang `QUEUED` (Bước 4.1)** | Payload test ban đầu còn placeholder ở `s3Key` khiến Lambda `submit_batch` chặn `400 Audio file not found in S3`; ngoài ra `ConditionExpression` chặn nộp lại `jobId` đã chuyển `QUEUED` (`409`) khi cần test lại trạng thái EC2 `Stopped → Running`. | Điền khớp `<jobId>` thật trong `s3Key`, tạo `jobId` mới qua `/jobs/presign`, upload file `<jobId>.wav` lên S3 `raw-audio/batch-w2-test-01/` và đưa EC2 về `Stopped` trước khi gọi `/jobs/batch` để kiểm chứng thành công `"workerState": "starting_from_stopped"`. |

---

## 5. Kế hoạch Tuần 3 (19/12/2026 – 25/12/2026)
- Xây dựng **Web Batch ASR Portal** chạy local (`Live Server`), bật **Throttling API Gateway** (`10 req/s`, `Burst = 20`) và viết 3 script kiểm thử (`test_throttling.py`, `test_idempotency.py`, `test_dlq_corrupt.py`).
- Cập nhật `infra/template.yaml` bổ sung **CloudWatch Dashboard** (`4` widgets gồm `CPUCreditBalance`) và **2 Alarms** (`SQS-DLQ-NotEmpty`, `Lambda-Errors-Alarm`).
- Thiết lập **Amazon Athena** (`whisper_asr_db.asr_jobs_analytics`) và chạy 5 câu SQL phân tích trên `analytics-data/`.

---

## 6. Tài liệu & Minh chứng đính kèm
- **Repository:** https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws
- **Worklog Tuần 2:** `docs/worklogs/week2.md`
- **Ảnh hạ tầng AWS Console (`docs/evidence/week2/`):**
  - [Ảnh 1 – 3 hàm AWS Lambda dùng `LabRole`](../evidence/week2/01_lambda_functions.jpg)
  - [Ảnh 2 – API Gateway `WhisperASRApi` Stage `dev`](../evidence/week2/02_api_gateway_stage.jpg)
  - [Ảnh 3 – EC2 `whisper-asr-worker-t3large` & 3 Tags](../evidence/week2/03_ec2_t3large_worker.jpg)
- **Ảnh minh chứng 5 phép thử Bước 4.1 (`docs/evidence/week2/`):**
  - [Test 1 – Chặn thiếu `x-api-key` (`403 Forbidden`)](../evidence/week2/test_01_api_key_403.jpg)
  - [Test 2 – `POST /jobs/presign` & DynamoDB `PENDING_UPLOAD`](../evidence/week2/test_02_presign_ddb.jpg)
  - [Test 3 – Upload file đầu vào lên S3 `raw-audio/`](../evidence/week2/test_03_s3_raw_upload.jpg)
  - [Test 4 – `POST /jobs/batch` & kiểm chứng `LabRole` bật EC2 (`starting_from_stopped`)](../evidence/week2/test_04_batch_labrole_ec2.jpg)
  - [Test 5 – `GET /jobs?batchId=batch-w2-test-01` qua GSI (`QUEUED`)](../evidence/week2/test_05_get_jobs_queued.jpg)
- **Ảnh setup Worker trên `EC2 t3.large` (`docs/evidence/week2/`):**
  - [Setup Worker – `systemd active (running)` & `Polling SQS, auto_stop=True`](../evidence/week2/e2e_01_worker_active.jpg)
- *(Bổ sung tiếp sau Bước 4.2 & Merge PR):* `04_worker_autostop_logs`, `05_s3_dynamodb_outputs`, `06_github_commits_w2` và các ảnh E2E.

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | --- | --- | --- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Kế hoạch & Điều phối Tuần 2:** Đối chiếu tiến độ sau Tuần 1 và nhận xét GVHD, sắp xếp lịch triển khai, thiết kế Interface Contract giữa API và Worker, và soạn hướng dẫn thực hành qua Web Console / CloudShell. | **Kế hoạch & Điều phối:** Tự rà soát tiến độ thực tế trên GitHub, thống nhất giao tiếp JSON với Vinh và tự tổng hợp, ghi nhận đúng giờ làm thực tế. |
| | `Antigravity` | **3 AWS Lambda Handlers & Unit Test:** Sinh khung code Python 3.11 (`presign_upload`, `submit_batch`, `get_jobs`) và bộ unit test cục bộ mock `boto3` để kiểm tra luồng xử lý. | **Kiểm tra logic & Commit (`64daf39`):** Tự kiểm tra các điều kiện biên (chặn `bool`/path traversal, `head_object <= 50 MB`, `ConditionExpression` `409`, GSI `batchId`, timeout `960s`, `DecimalEncoder`) và tự `commit`/`push` bằng tài khoản cá nhân `24110128`. |
| | `Antigravity` | **CloudFormation & Script Deploy (`infra/template.yaml`, `deploy.ps1`):** Sinh khung YAML nâng cấp `WhisperASRStack` (3 Lambda, API Gateway + API Key, EC2 `t3.large`) và lệnh đóng gói `.zip` / `update-stack` cho AWS CloudShell. | **Triển khai thật trên AWS (`d0f4983`):** Tự bật phiên **AWS Learner Lab (`us-east-1`)**, kiểm tra không tạo IAM User/Role, truyền `LabRoleArn` và giữ nguyên 5 Logical IDs W1; tự thao tác **AWS CloudShell** đóng 3 file `.zip` đẩy lên S3 `deploy-artifacts/` và chạy `aws cloudformation update-stack` đạt **`UPDATE_COMPLETE`**; kiểm tra tài nguyên & 3 Tags trên Console kèm chụp Ảnh 1–3. |
| | `Antigravity` | **Kiểm thử API, `LabRole` & Setup EC2 Worker:** Đề xuất 5 phép thử Bước 4.1 trên AWS Console, hỗ trợ chẩn đoán `s3.head_object` (`400`) / `ConditionExpression` (`409`), và cung cấp lệnh cấu hình `ec2-setup.sh` + `AUTO_STOP=1` + `systemd` cho EC2. | **Thực thi test thật, Cài EC2 & Minh chứng:** Tự chạy 5 phép thử trên AWS Console, kiểm chứng quyền `ec2:StartInstances` của `LabRole` (`starting_from_stopped`), trực tiếp cài & bật service `whisper-worker` trên `EC2 t3.large` (`active (running)`, `auto_stop=True`), và tự chụp 9 ảnh minh chứng đủ Account ID, Region, thời gian thực. |
| **Dương Duy Vinh**<br>(`24110148`) | `[Vinh điền công cụ AI hoặc "Không sử dụng"]` | `[Vinh bổ sung phần AI hỗ trợ cho dataset 35 mẫu / ec2-setup.sh / worker.py nếu có]` | `[Vinh tự kiểm tra, cài đặt trên EC2 t3.large, chạy benchmark/test E2E và tự commit bằng tài khoản cá nhân]` |

- **Cam kết vận hành thật & vấn đáp:** Tất cả tài nguyên Tuần 2 đều triển khai và chạy thực tế trên **AWS Academy Learner Lab (`us-east-1`, Account `654654266887`)**, dùng `LabRole`/`LabInstanceProfile`, gắn đủ 3 Tags (`Project`, `Owner`, `Environment`), dừng `EC2 t3.large` ngay sau mỗi buổi test và có đầy đủ ảnh chụp hiển thị **Account ID, Region và thời gian thực**.
