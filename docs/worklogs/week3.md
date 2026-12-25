# Báo cáo & Worklog Tuần 3 (19/12/2026 – 25/12/2026)

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Đề tài** | Vietnamese Speech Recognition with Self-Hosted Whisper (Group: AI/ML) |
| **Học phần** | Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027 |
| **Giảng viên hướng dẫn** | TS. Huỳnh Xuân Phụng |
| **Môi trường AWS** | AWS Academy Learner Lab (`us-east-1`, `LabRole` & `LabInstanceProfile`) |
| **Repository GitHub** | https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws |

---

## 1. Mục tiêu tuần
- Bật Rate Limiting / Throttling trên API Gateway (`10 req/s`, `Burst = 20`) và viết 3 script kiểm thử bảo mật & độ tin cậy (`tests/test_throttling.py`, `tests/test_idempotency.py`, `tests/test_dlq_corrupt.py`).
- Nâng cấp `infra/template.yaml` (stack `WhisperASRStack`) bổ sung **CloudWatch Dashboard** 4 widgets (gồm `CPUCreditBalance` của EC2 `t3.large`) và **2 CloudWatch Alarms** (`WhisperASR-DLQ-NotEmpty`, `WhisperASR-Lambda-Errors`).
- Thiết lập Amazon Athena (`whisper_asr_db.asr_jobs_analytics`) truy vấn dữ liệu phân tích trên S3 (`analytics-data/`) với 5 câu SQL.
- Xây dựng **Web Batch ASR Portal** chạy local (Live Server) kết nối API Gateway + API Key để thao tác trọn luồng Upload → Batch Submit → Theo dõi trạng thái & kết quả.
- Hoàn thiện benchmark đủ **35 mẫu / 5 kịch bản** trên EC2 `t3.large` (so sánh `tiny` vs `base` về WER/CER/RTF) và cập nhật README, worklog, minh chứng Tuần 3.

---

## 2. Công việc, Số giờ thực tế & Lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :--- | :--- | :--- | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | 24110148 | Benchmark đủ 35 mẫu/5 kịch bản trên EC2, Athena/Portal *(theo phân công Chặng 2–3)* | `[Đang cập nhật — tối thiểu >= 8 giờ]` | `[Bổ sung khi Vinh commit]` |
| **Lê Tuấn Thành** | 24110128 | API Throttling + 3 script kiểm thử W3, CloudWatch Dashboard & 2 Alarms (`infra/template.yaml`), Athena/Web Portal | `[Đang cập nhật — hiện tại ~4.5 giờ tính tới Bước 3]` | `1bf5517` *(và commit Bước 3 đang push)* |

### Chi tiết đầu việc từng thành viên

#### **Lê Tuấn Thành (24110128):** *(Cập nhật tới Bước 3 — Thứ Tư 23/12/2026)*
- **Bước 1–2 (Chặng 1 — ~2.5 giờ):**
  - Bật Throttling API Gateway (`ThrottlingRateLimit: 10`, `ThrottlingBurstLimit: 20` trên `ApiDevStage` trong `infra/template.yaml`).
  - Viết 3 script kiểm thử tại `tests/`: `test_throttling.py` (kiểm tra giới hạn tốc độ API Gateway), `test_idempotency.py` (kiểm tra chống trùng job / DynamoDB), và `test_dlq_corrupt.py` (kiểm tra đẩy message lỗi vào `asr-jobs-dlq`). Đã push commit `1bf5517` lên nhánh `Thanh`.
- **Bước 3 (Chặng 1 — ~2.0 giờ):**
  - Nâng cấp `infra/template.yaml` giữ nguyên toàn bộ Logical ID của Tuần 1 + Tuần 2 và không tạo `AWS::IAM::Role` / `AWS::IAM::User`.
  - Bổ sung `WhisperAsrDashboard` (`AWS::CloudWatch::Dashboard`) gồm 4 widgets: (1) API Gateway `WhisperASRApi` (`Count`, `4XXError`, `5XXError`), (2) 3 hàm Lambda `presign-upload`/`submit-batch`/`get-jobs` (`Invocations`, `Errors`, `Duration`), (3) SQS `asr-jobs-queue` & `asr-jobs-dlq`, và (4) EC2 `t3.large` (`CPUUtilization`, `CPUCreditBalance`, `NetworkIn`, `NetworkOut`).
  - Bổ sung 2 CloudWatch Alarms với `TreatMissingData: notBreaching` để hiển thị trạng thái `OK` rõ ràng: `DlqNotEmptyAlarm` (`WhisperASR-DLQ-NotEmpty`) và `LambdaErrorsAlarm` (`WhisperASR-Lambda-Errors` dùng Metric Math `m1+m2+m3` gom lỗi 3 hàm Lambda), cùng 3 Outputs (`DashboardName`, `DlqAlarmName`, `LambdaErrorsAlarmName`). *(Chờ commit & chạy `aws cloudformation update-stack` trên CloudShell).*
- **Bước 4–5 (Chặng 2–3):** `[Chưa thực hiện — Athena + Web Batch ASR Portal + tổng hợp minh chứng]`.
- **Link commit/PR:**
  - `1bf5517` (`tests(w3): add throttling, DynamoDB idempotency and DLQ verification scripts (24110128)`)
  - `[Bổ sung link commit Bước 3 và các commit tiếp theo sau khi push]`

#### **Dương Duy Vinh (24110148):**
- `[Vinh cập nhật chi tiết đầu việc chạy benchmark đủ 35 mẫu / 5 kịch bản trên EC2 t3.large và phần phối hợp Chặng 2–3]`
- **Link commit/PR:** `[Vinh bổ sung]`

---

## 3. Kết quả đạt được *(Cập nhật tới Bước 3)*

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **API Throttling** | Cấu hình `ThrottlingRateLimit: 10`, `ThrottlingBurstLimit: 20` trên `ApiDevStage` | Áp dụng đúng stage `dev` của `WhisperASRApi` (`us-east-1`) |
| **Bộ script test W3** | Đã chạy `tests/test_throttling.py` PASS (`{200: 36, 429: 24}`); chưa chạy được `test_idempotency.py` và `test_dlq_corrupt.py` | Tài khoản Learner Lab bị `deactivated` (`voc-cancel-cred`) ngay sau bài test Throttling |
| **CloudWatch Dashboard** | Đã khai báo `WhisperAsrDashboard` (4 widgets, có `CPUCreditBalance`) trong `infra/template.yaml` | `[Chờ deploy update-stack trên AWS CloudShell & chụp ảnh Console]` |
| **CloudWatch Alarms** | Đã khai báo `WhisperASR-DLQ-NotEmpty` & `WhisperASR-Lambda-Errors` (`TreatMissingData: notBreaching`) | Không tạo IAM Role/User mới, gắn trên tài nguyên sẵn có trong `WhisperASRStack` |
| **Amazon Athena** | `[Kế hoạch Chặng 2 — chưa triển khai]` | — |
| **Web Batch ASR Portal** | `[Kế hoạch Chặng 2–3 — chưa triển khai]` | — |
| **Benchmark 35 mẫu** | `[Kế hoạch Vinh — chưa cập nhật số liệu 35/35]` | — |

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| Bước test sau `test_throttling.py` (`{200: 36, 429: 24}`) bị lỗi, nên mới chỉ test xong Throttling | Cả 2 tài khoản Learner Lab (`654654266887`, `876281167102`) bị `deactivated` (`policy/voc-cancel-cred`) | Chưa bấm `Reset`; đã gửi email báo GVHD và sẽ chạy bổ sung 2 test còn lại khi có tài khoản Lab hoạt động |

---

## 5. Kế hoạch Tuần 4 (26/12/2026 – 01/01/2027)
- Hoàn thiện kiểm thử tổng thể end-to-end (Web Portal + API Gateway + Lambda + SQS + EC2 `t3.large` + DynamoDB + Athena) trên AWS Academy Learner Lab.
- Đo đạc và tổng hợp chi phí thực tế trong tháng, dọn dẹp/dừng các tài nguyên phát sinh phí (`EC2`, stack/tài nguyên không cần thiết sau phiên làm việc).
- Hoàn tất báo cáo cuối đợt, rà soát sơ đồ kiến trúc, câu hỏi vấn đáp và quay video demo (<= 10 phút).

---

## 6. Tài liệu & Minh chứng đính kèm
- **Repository:** https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws *(nhánh làm việc Tuần 3: `Thanh`)*
- **Worklog Tuần 3:** `docs/worklogs/week3.md`
- **Thư mục minh chứng Tuần 3:** `docs/evidence/week3/` `[Đang bổ sung ảnh chụp Throttling/Tests, CloudWatch Dashboard & 2 Alarms, Athena, Web Portal và Benchmark 35 mẫu]`

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | :--- | :--- | :--- |
| **Lê Tuấn Thành**<br>(24110128) | Antigravity | **API Throttling & Bộ script kiểm thử W3:** Đề xuất cấu trúc 3 script Python kiểm thử giới hạn tốc độ (`test_throttling.py`), tính idempotency trên DynamoDB (`test_idempotency.py`) và luồng đẩy message lỗi sang DLQ (`test_dlq_corrupt.py`); rà soát thông số `ThrottlingRateLimit: 10` / `Burst: 20`. | Tự kiểm tra mã nguồn, chạy/đối chiếu tham số endpoint & API Key của stack thật, tự commit và push lên nhánh `Thanh` (`1bf5517`) bằng tài khoản GitHub cá nhân. |
| **Lê Tuấn Thành**<br>(24110128) | Antigravity | **CloudWatch Dashboard & Alarms (Bước 3):** Sinh cấu hình YAML/JSON cho `WhisperAsrDashboard` (4 widgets gồm API Gateway, 3 Lambda, SQS/DLQ, EC2 `t3.large` kèm `CPUCreditBalance`), 2 Alarms (`WhisperASR-DLQ-NotEmpty`, `WhisperASR-Lambda-Errors` dùng Metric Math `m1+m2+m3` và `TreatMissingData: notBreaching`), cùng 3 Outputs trong `infra/template.yaml`; soạn khung worklog Tuần 3 theo chuẩn Tuần 2. | Tự rà soát tính tương thích CloudFormation (giữ nguyên toàn bộ Logical ID của Tuần 1–2, không thêm `AWS::IAM::Role`), kiểm tra tên hàm/tên queue/Region `us-east-1`, tự push code và tự thao tác CloudShell `update-stack` + kiểm tra CloudWatch Console & chụp ảnh minh chứng. |
| **Dương Duy Vinh**<br>(24110148) | `[Vinh bổ sung]` | `[Vinh bổ sung phần AI hỗ trợ trong Tuần 3]` | `[Vinh bổ sung phần sinh viên tự thực hiện, đo đạc benchmark 35 mẫu và kiểm chứng]` |

- **Phạm vi AI trong tuần & cam kết:** AI chỉ hỗ trợ sinh khung code kiểm thử, cấu hình CloudFormation cho CloudWatch Dashboard/Alarms và tổng hợp tài liệu worklog; toàn bộ thao tác deploy stack, chạy kiểm thử và kiểm tra trạng thái Dashboard/Alarms trên AWS Academy Learner Lab (`us-east-1`) đều do sinh viên trực tiếp thực hiện và chụp minh chứng.
