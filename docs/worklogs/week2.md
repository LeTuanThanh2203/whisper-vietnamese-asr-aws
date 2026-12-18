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
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Mở rộng dataset 35 mẫu, `ec2-setup.sh`, `worker.py`, `systemd`, chạy E2E & benchmark EC2 | `13,0 giờ` | [`1eef225`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1eef225), [`cf629cc`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/cf629cc) ([PR #4](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/4)), [`f19140b`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/f19140b) |
| **Lê Tuấn Thành** | `24110128` | Kế hoạch W2, 3 Lambda Handlers, nâng cấp `WhisperASRStack`, deploy CloudShell, test API/`LabRole`, cài EC2 Worker, Evidence | `8,0 giờ` | [`64daf39`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39), [`d0f4983`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/d0f4983) · [Minh chứng và worklog (09cba4c)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/09cba4c) |

### Chi tiết đầu việc từng thành viên
- **Lê Tuấn Thành (`24110128`):**
  - Lập kế hoạch phối hợp Tuần 2 (`16/12–18/12`), thống nhất Interface Contract với Vinh (DynamoDB Lease `240s`, SQS JSON payload, S3 prefix, `x-api-key`).
  - Viết hoàn chỉnh 3 hàm AWS Lambda ([`presign_upload`](../../lambda/presign_upload/handler.py), [`submit_batch`](../../lambda/submit_batch/handler.py), [`get_jobs`](../../lambda/get_jobs/handler.py)) và kiểm thử cục bộ (`py_compile` + `unittest` mock `boto3`).
  - Viết [`infra/template.yaml`](../../infra/template.yaml) (kế thừa 5 Logical IDs Tuần 1, bổ sung 3 Lambda dùng `LabRole`, API Gateway `WhisperASRApi` Stage `dev` + `WhisperPortalKey` + `WhisperUsagePlan`, và `EC2 t3.large`) kèm [`infra/deploy.ps1`](../../infra/deploy.ps1).
  - Đóng gói 3 file `.zip` Lambda chuẩn cấu trúc root trên **AWS CloudShell (`us-east-1`)**, upload lên `s3://whisper-asr-654654266887-us-east-1/deploy-artifacts/` và chạy `aws cloudformation update-stack` nâng cấp tại chỗ stack `WhisperASRStack` đạt **`UPDATE_COMPLETE`** kèm đủ 3 Tags (`Project`, `Owner`, `Environment`).
  - Hoàn thành **5 phép thử độc lập (Bước 4.1)** trên trình duyệt & AWS Console: (1) truy cập trực tiếp URL không có `x-api-key` nhận `403 Forbidden`; (2) test `POST /jobs/presign` (`200`, sinh `jobId` & `uploadUrl`, ghi `PENDING_UPLOAD` vào DynamoDB); (3) upload file test lên S3 `raw-audio/batch-w2-test-01/`; (4) test `POST /jobs/batch` kiểm chứng S3 `head_object`, chuyển DynamoDB `QUEUED`, đẩy SQS `Messages available = 1` và **test thực tế quyền `ec2:StartInstances` của `LabRole`** (trả `"workerState": "starting_from_stopped"`, EC2 tự chuyển `Stopped → Pending → Running`); (5) test `GET /jobs?batchId=batch-w2-test-01` (`200`, query GSI trả `QUEUED`). Sau test đã Purge SQS và Stop EC2.
  - Cài đặt & kích hoạt Worker lên `EC2 t3.large` qua trình duyệt: chạy `sudo bash worker/ec2-setup.sh` (tải sẵn `tiny`/`base` vào `/opt/whisper-models/`), bổ sung `AUTO_STOP=1` vào `/etc/whisper-worker.env` và bật `systemd` (`systemctl enable --now whisper-worker` → `active (running)`, `Polling SQS, auto_stop=True`).
  - Chụp và lưu 9 ảnh minh chứng giai đoạn hạ tầng, test độc lập & setup EC2 Worker (`01_lambda_functions.jpg`, `02_api_gateway_stage.jpg`, `03_ec2_t3large_worker.jpg`, `test_01`..`test_05`, `e2e_01_worker_active.jpg`) tại `docs/evidence/week2/`.
  - Đã đưa phần hạ tầng và minh chứng vào nhánh chính qua [PR #5](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/5). Kết quả chạy hai lô 5 file của Vinh được ghi riêng bên dưới.
  - *Link commit/PR:*
    - [3 AWS Lambda Handlers (`64daf39`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/64daf39)
    - [CloudFormation Stack Upgrade & Deploy Script (`d0f4983`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/d0f4983) · [Merge PR #4 vào nhánh Thanh (`f70013c`)](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/f70013c)

- **Dương Duy Vinh (`24110148`):**
  - Hoàn thiện script dựng tập dữ liệu 35 mẫu âm thanh cho 5 kịch bản ([`eval/build_week2_dataset.py`](../../eval/build_week2_dataset.py), [`eval/dataset/metadata.csv`](../../eval/dataset/metadata.csv) + ground truth `01.txt`..`35.txt`).
  - Viết script cài đặt EC2 ([`worker/ec2-setup.sh`](../../worker/ec2-setup.sh)), service systemd ([`worker/whisper-worker.service`](../../worker/whisper-worker.service) đã nạp `/etc/whisper-worker.env`) và hoàn chỉnh worker xử lý SQS → `ffmpeg` → `faster-whisper` → S3 `.txt`/`.srt`/`.json` → DynamoDB Lease `240s` → Auto-Stop `180s` ([`worker/worker.py`](../../worker/worker.py)).
  - Kiểm tra hai mô hình qua Session Manager, bật dịch vụ bằng systemd, gửi thử `01.wav` từ PowerShell và khắc phục lỗi đọc WAV. Đã ghim phiên bản PyAV và bổ sung bước kiểm tra giải mã khi cài đặt trong [`f19140b`](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/f19140b).
  - Chạy 5 file cho mỗi mô hình trên EC2, đối chiếu 10 kết quả API với DynamoDB, TXT, SRT và JSON trên S3. Kiểm chứng Auto-Stop sau 180 giây và gọi lại Lambda khi job còn chờ. [Số đo và cách tính](../evidence/week2/ec2/README.md).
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
| **Whisper Worker và kiểm thử 5 file** | `tiny` đạt 5/5, `base` đạt 5/5. RTF trung bình lần lượt là 0,2322 và 0,3485. Mỗi job sinh TXT, SRT và JSON một dòng. | `AUTO_STOP=1`, log ghi nhận 180 giây rỗi và EC2 về `Stopped`. |
| **Đánh thức khi có job chờ** | Sau khi worker bắt đầu tắt, job mới ở `QUEUED`. Lần kiểm tra tiếp theo trả `starting_from_stopped`. Worker khởi động lại và hoàn tất job trong 4.395 ms. | Trên AWS quan sát được khởi động lại. Phản hồi `stopping` được kiểm tra riêng bằng mô phỏng. |

### So sánh hai mô hình trên EC2 t3.large

Cùng 5 file đọc tiếng Việt dài tổng cộng 54,66 giây, `tiny` dùng 11,824 giây, WER 45,24% và CER 25,77%. Với `base`, thời gian là 18,507 giây, WER 23,81% và CER 11,43%. **Base giảm 21,43 điểm phần trăm WER với chi phí thêm 6,683 giây xử lý.** Kết quả chỉ áp dụng cho nhóm mẫu đọc này. WER và CER tính ngoại tuyến theo văn bản tham chiếu, không tính các lượt thử lại và đánh thức EC2 vào hai lô.

- **Kết quả kiểm tra thực tế quyền `LabRole` (`ec2:StartInstances` — bổ sung theo nhận xét Tuần 1):** Đạt. Khi `whisper-asr-worker-t3large` ở trạng thái `Stopped`, gọi `POST /jobs/batch` qua Lambda `whisper-submit-batch` (chạy bằng `LabRole`) trả `"workerState": "starting_from_stopped"` và instance tự chuyển `Stopped → Pending → Running` trên EC2 Console ([minh chứng `test_04_batch_labrole_ec2.jpg`](../evidence/week2/test_04_batch_labrole_ec2.jpg)).

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Worker lỗi khi đọc 01.wav** | Sau bước FFmpeg, PyAV 19.1.0 từ chối đối số `metadata_errors` mà faster-whisper 1.2.1 truyền vào `av.open`. | Dừng dịch vụ, cài `av==18.1.1` trong venv, chạy `pip check` và bật lại. SQS giao lại cùng job lần thứ hai, hoàn tất trong 2.773 ms. Thêm kiểm thử giải mã WAV để phát hiện lỗi sớm. |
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
- **Kết quả EC2 của Vinh** gồm [10 đầu ra đã bỏ định danh](../evidence/week2/ec2/results.jsonl), [số đo từng file](../evidence/week2/ec2/metrics.csv), [tổng hợp](../evidence/week2/ec2/summary.csv) và [chương trình tính điểm](../../eval/score_week2.py).
- **Minh chứng trong ZIP của nhóm** gồm nhật ký và ảnh Auto-Stop (04), S3 và DynamoDB (05), [lịch sử commit trên main](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commits/main/) (06). Các ảnh Console bổ sung chỉ lưu trong hồ sơ nộp bài.

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | --- | --- | --- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Kế hoạch & Điều phối Tuần 2:** Đối chiếu tiến độ sau Tuần 1 và nhận xét GVHD, sắp xếp lịch triển khai, thiết kế Interface Contract giữa API và Worker, và soạn hướng dẫn thực hành qua Web Console / CloudShell. | **Kế hoạch & Điều phối:** Tự rà soát tiến độ thực tế trên GitHub, thống nhất giao tiếp JSON với Vinh và tự tổng hợp, ghi nhận đúng giờ làm thực tế. |
| | `Antigravity` | **3 AWS Lambda Handlers & Unit Test:** Sinh khung code Python 3.11 (`presign_upload`, `submit_batch`, `get_jobs`) và bộ unit test cục bộ mock `boto3` để kiểm tra luồng xử lý. | **Kiểm tra logic & Commit (`64daf39`):** Tự kiểm tra các điều kiện biên (chặn `bool`/path traversal, `head_object <= 50 MB`, `ConditionExpression` `409`, GSI `batchId`, timeout `960s`, `DecimalEncoder`) và tự `commit`/`push` bằng tài khoản cá nhân `24110128`. |
| | `Antigravity` | **CloudFormation & Script Deploy (`infra/template.yaml`, `deploy.ps1`):** Sinh khung YAML nâng cấp `WhisperASRStack` (3 Lambda, API Gateway + API Key, EC2 `t3.large`) và lệnh đóng gói `.zip` / `update-stack` cho AWS CloudShell. | **Triển khai thật trên AWS (`d0f4983`):** Tự bật phiên **AWS Learner Lab (`us-east-1`)**, kiểm tra không tạo IAM User/Role, truyền `LabRoleArn` và giữ nguyên 5 Logical IDs W1; tự thao tác **AWS CloudShell** đóng 3 file `.zip` đẩy lên S3 `deploy-artifacts/` và chạy `aws cloudformation update-stack` đạt **`UPDATE_COMPLETE`**; kiểm tra tài nguyên & 3 Tags trên Console kèm chụp Ảnh 1–3. |
| | `Antigravity` | **Kiểm thử API, `LabRole` & Setup EC2 Worker:** Đề xuất 5 phép thử Bước 4.1 trên AWS Console, hỗ trợ chẩn đoán `s3.head_object` (`400`) / `ConditionExpression` (`409`), và cung cấp lệnh cấu hình `ec2-setup.sh` + `AUTO_STOP=1` + `systemd` cho EC2. | **Thực thi test thật, Cài EC2 & Minh chứng:** Tự chạy 5 phép thử trên AWS Console, kiểm chứng quyền `ec2:StartInstances` của `LabRole` (`starting_from_stopped`), trực tiếp cài & bật service `whisper-worker` trên `EC2 t3.large` (`active (running)`, `auto_stop=True`), và tự chụp 9 ảnh minh chứng đủ Account ID, Region, thời gian thực. |
| **Dương Duy Vinh**<br>(`24110148`) | `ChatGPT / Codex` | **Chuẩn bị dữ liệu & Kịch bản kiểm thử**<br>Hỗ trợ viết mã dựng dữ liệu audio mẫu, soạn thảo kịch bản kiểm thử luồng xử lý và tổng hợp tài liệu báo cáo. | **Kiểm soát dữ liệu & Kế hoạch**<br>Tự kiểm tra cấu trúc dữ liệu đầu vào, trực tiếp thực hiện thao tác tải file mẫu `01.wav` từ PowerShell để kiểm chứng và xác nhận tổng thời lượng 13 giờ làm việc thực tế. |
| | `ChatGPT / Codex` | **Cấu hình EC2 Worker & Auto-Stop**<br>Hỗ trợ viết mã cài đặt môi trường worker trên EC2 và thiết lập cấu hình bật cơ chế Auto-Stop theo yêu cầu. | **Triển khai & Kiểm tra hạ tầng AWS**<br>Trực tiếp kiểm tra trạng thái stack trên AWS Console, chủ động khởi động máy chủ EC2, truy cập qua Session Manager để kiểm tra mô hình Whisper và trực tiếp bật dịch vụ worker. |
| | `ChatGPT / Codex` | **Chạy lô AWS & Phân tích lỗi PyAV**<br>Hỗ trợ phân tích nguyên nhân lỗi thư viện PyAV, thực thi lệnh chạy 2 lô (batch) trên AWS, kiểm tra đầu ra và tính điểm đánh giá theo ủy quyền. | **Xử lý sự cố & Nghiệm thu kết quả**<br>Trực tiếp đọc log lỗi trên hệ thống, chủ động đổi phiên bản thư viện PyAV sang `18.1.1` để khắc phục triệt để lỗi, đồng thời rà soát lại kết quả đầu ra và chỉ số của hai lô chạy. |

- **Phạm vi minh chứng** gồm dữ liệu thực từ AWS Academy Learner Lab và các kiểm thử cục bộ được ghi riêng. Nhật ký EC2 theo UTC, bảng thời gian trong báo cáo dùng giờ Việt Nam (UTC+7).
