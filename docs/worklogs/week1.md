
# Nhật ký tuần 1 · 04–11/12/2026

## Dương Duy Vinh · MSSV 24110148

**Thời gian thực tế** — 6 giờ  
**Commit hoặc PR** — [Mã nguồn, kết quả benchmark và Ảnh 6](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/a7ca9a729216265bf6bfe52fbd2cb072ad7d4ab5)

### Công việc và kết quả

Mục tiêu tuần này của em là so sánh độ chính xác và tốc độ của Whisper `tiny` và `base` trên máy cá nhân trước khi đưa lên EC2. Bộ thử gồm 5 đoạn đọc tiếng Việt từ tập kiểm thử FLEURS, tổng thời lượng 54,66 giây. Mỗi file WAV được ghép với bản chép lời cùng mã số. Nguồn tải và thời lượng từng mẫu có trong [metadata.csv](../../eval/dataset/metadata.csv).

Cả hai mô hình chạy trên CPU với 4 luồng, dùng `int8` và cùng cấu hình nhận dạng tiếng Việt. Trước khi tính WER và CER, chương trình chuẩn hóa cả bản tham chiếu và kết quả nhận dạng về Unicode NFC, chuyển thành chữ thường, bỏ dấu câu và gộp khoảng trắng. RTF được tính bằng tổng thời gian chép lời chia cho tổng thời lượng âm thanh, sau khi mô hình đã nạp xong. [Mã nhận dạng](../../worker/whisper_engine.py) · [Mã đánh giá](../../eval/benchmark_local.py)

**Lần chạy ghi trong Ảnh 6, lúc 02:27:53 ngày 11/12/2026 (GMT+7)**

| Mô hình | WER (lỗi từ) | CER (lỗi ký tự) | RTF | Thời gian xử lý |
| --- | ---: | ---: | ---: | ---: |
| tiny | 39,7% | 19,2% | 0,042 | 2,32 giây |
| base | 24,6% | 11,6% | 0,064 | 3,50 giây |

Trên cả bộ mẫu, `base` giảm WER từ 39,7% xuống 24,6% và mất thêm 1,18 giây xử lý. Riêng file `02.wav`, `tiny` có WER thấp hơn (68,8% so với 75,0%). Với 5 mẫu này, kết quả chung nghiêng về `base` khi ưu tiên độ chính xác. Tuần 2 cần đo lại tốc độ trên CPU của EC2. [Ảnh 6](../evidence/week1/anh-6-benchmark-local.png) · [Kết quả từng file và bản chép lời](../evidence/week1/benchmark-local.csv)

### Vướng mắc và kế hoạch tuần 2

Kết nối trực tiếp tới Hugging Face bị ngắt khi tải mô hình. Hai bộ trọng số được tải qua máy chủ bản sao và lưu trên máy để dùng lại. Tuần 2, em dự kiến phối hợp với Thành chạy lại 5 mẫu qua S3, SQS và worker trên EC2, sau đó mở rộng bộ kiểm thử lên 30–40 file theo các kịch bản đã lên kế hoạch.

### Khai báo sử dụng AI

Em trực tiếp đảm nhận mảng thử nghiệm mô hình Whisper: tự thiết lập môi trường chạy, tải bộ dữ liệu mẫu FLEURS. Trong quá trình thực hiện, em có dùng ChatGPT/Codex để hỗ trợ lập trình script nhận dạng giọng nói và tính toán các chỉ số đánh giá (WER/CER) khoảng 40%, hỗ trợ tra cứu nhanh cú pháp và tối ưu hóa phần xuất báo cáo từ file CSV. Toàn bộ quá trình chạy benchmark đều do em trực tiếp vận hành, và em đã lưu ảnh chụp màn hình terminal của lần chạy cuối cùng để làm minh chứng.
=======
# Báo cáo & Worklog Tuần 1 (04/12/2026 – 11/12/2026)

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Đề tài** | Vietnamese Speech Recognition with Self-Hosted Whisper (`Group: AI/ML`) |
| **Học phần** | Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027 |
| **Giảng viên hướng dẫn** | TS. Huỳnh Xuân Phụng |
| **Môi trường AWS** | AWS Academy Learner Lab (`us-east-1`, `LabRole` & `LabInstanceProfile`) |
| **Repository GitHub** | https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws |

---

## 1. Mục tiêu tuần
- Nghiên cứu dịch vụ AWS (`EC2`, `S3`, `SQS`, `Lambda`, `DynamoDB`, `API Gateway`, `CloudFormation`) và giới hạn AWS Academy Learner Lab.
- Thiết kế kiến trúc 4 tầng và vẽ sơ đồ hệ thống trên Lucidchart.
- Triển khai hạ tầng nền tảng trên AWS (`S3`, `SQS + DLQ`, `DynamoDB + GSI`, `Security Group`) kèm gắn đủ 3 Tags (`Project`, `Owner`, `Environment`).
- Thử nghiệm chạy `faster-whisper` (`tiny`, `base`, `int8`, CPU) ở máy cá nhân và đo bước đầu `WER`, `CER`, `RTF` trên tập mẫu tiếng Việt.

---

## 2. Công việc, Số giờ thực tế & Lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :---: | :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Whisper Local (`tiny`/`base`), Dataset mẫu, đo `WER`/`CER`/`RTF` | `[Điền]h` | `[Dán link commit của 24110148]` |
| **Lê Tuấn Thành** | `24110128` | Git Repo, Sơ đồ kiến trúc, `LabRole`/VPC, `foundation.yaml`, Evidence | `8h` | `89146bc`, `c8e1633`,  |

### Chi tiết đầu việc từng thành viên
- **Lê Tuấn Thành (`24110128`):**
  - Khởi tạo repo `whisper-vietnamese-asr-aws`, cấu trúc thư mục, `.gitignore`, `README.md`.
  - Kiểm tra tài khoản AWS Learner Lab (`us-east-1`): Account ID (`aws sts get-caller-identity`), Default VPC/Subnets, kiểm tra policy của `LabRole`.
  - Viết & deploy CloudFormation `infra/foundation.yaml` (stack `WhisperASRStack`, gắn đủ 3 Tags, không tạo IAM Role/User).
  - Vẽ & xuất sơ đồ kiến trúc 4 tầng (`docs/architecture/`), tổng hợp ảnh minh chứng Tuần 1 (`docs/evidence/week1/`).
  - *Link commit/PR:*
    - https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/c8e1633
    - https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/01330e5
    - `[Dán thêm link commit/PR cho foundation.yaml, sơ đồ, worklog sau khi push]`

- **Dương Duy Vinh (`24110148`):**
  - Nghiên cứu `faster-whisper` (`CTranslate2`, `int8`, `Silero VAD`) và cách chuẩn hóa tiếng Việt (`NFC`, lowercase, bỏ dấu câu) trước khi tính `WER`/`CER` bằng `jiwer`.
  - Cài đặt môi trường local (`ffmpeg`, `faster-whisper`, `jiwer`) và chạy thử `tiny` vs `base` trên `[Điền số lượng, VD: 5]` file audio mẫu có ground truth.
  - *Link commit/PR:* `[Vinh tự commit từ tài khoản GitHub cá nhân và dán link tại đây]`

---

## 3. Kết quả đạt được

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **GitHub Repo** | Đã khởi tạo đầy đủ cấu trúc thư mục, `.gitignore`, `README.md` | Mỗi SV tự commit từ tài khoản cá nhân (từ `04/12/2026` trở đi) |
| **Sơ đồ kiến trúc** | Hoàn thiện sơ đồ 4 tầng (`.png`, `.pdf`, link Lucidchart) | Lưu tại `docs/architecture/`, không dùng `Amazon Transcribe` |
| **CloudFormation** | Stack `WhisperASRStack` (`infra/foundation.yaml`) → `CREATE_COMPLETE` | Region `us-east-1`, truyền `LabRoleArn`, không tạo `AWS::IAM::Role` |
| **Amazon S3** | Bucket `whisper-asr-<AccountId>-us-east-1` + 3 prefix (`raw-audio/`, `transcripts/`, `analytics-data/`) | `Block Public Access = ON`, mã hóa `SSE-S3`, bật sẵn `CORS`, đủ 3 Tags |
| **Amazon SQS** | `asr-jobs-queue` (VT `300s`, Long Poll `20s`) + `asr-jobs-dlq` (`maxReceiveCount = 3`) | Đủ 3 Tags (`Project`, `Owner`, `Environment`) |
| **Amazon DynamoDB** | Bảng `TranscriptionJobs` (`PAY_PER_REQUEST`) + GSI `batchId-createdAt-index` | Đủ 3 Tags (`Project`, `Owner`, `Environment`) |
| **Security Group** | `whisper-ec2-sg` trong Default VPC (mở SSH `22` để cài đặt ở W2) | Dùng `Default VPC` có sẵn của Learner Lab |

- **Kết quả kiểm tra quyền `LabRole` (`ec2:StartInstances`/`StopInstances`):** `[Điền kết quả quan sát từ CloudShell / IAM Console; sẽ test chạy thật với EC2 ở Tuần 2]`.
- **Kết quả chạy thử Whisper local (`tiny` vs `base`):** `[Vinh điền ngắn gọn WER / CER / RTF trung bình trên tập mẫu]`.

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Deploy CloudFormation fail (`InvalidBucketName`) và kẹt `ROLLBACK_COMPLETE`** | Template dùng `${AWS::StackName}` (`WhisperASRStack` có chữ hoa), vi phạm quy tắc tên S3 Bucket (chỉ cho phép chữ thường). Stack fail lần đầu bị khóa ở trạng thái `ROLLBACK_COMPLETE`. | Đổi tên bucket sang `!Sub "whisper-asr-${AWS::AccountId}-${AWS::Region}"` (`us-east-1` toàn chữ thường); chạy `aws cloudformation delete-stack` xóa stack lỗi rồi deploy lại thành công. |
| **Nguy cơ lỗi encoding tiếng Việt có dấu trong file YAML** | Comment/Description có dấu tiếng Việt dễ gây lỗi ký tự khi upload qua CloudShell/CLI. | Chuyển toàn bộ nội dung `infra/foundation.yaml` sang tiếng Anh thuần ASCII. |
| `[Sự cố phía Vinh nếu có]` | `[Nguyên nhân, VD: chênh lệch chuẩn Unicode NFD/NFC khi tính WER]` | `[Cách xử lý, VD: chuẩn hóa NFC + lowercase + bỏ dấu câu]` |

---

## 5. Kế hoạch Tuần 2 (12/12/2026 – 18/12/2026)
- Nâng cấp stack `WhisperASRStack` bổ sung 3 hàm **AWS Lambda** (`presign_upload`, `submit_batch`, `get_jobs`), **API Gateway** (`API Key + Usage Plan`) và **EC2 `t3.large`** (`LabInstanceProfile`, EBS `30 GiB gp3`) chạy `faster-whisper` worker.
- Kiểm thử luồng `S3 → SQS → EC2 Worker → DynamoDB/S3` end-to-end và test thực tế quyền bật/tắt EC2 của `LabRole`.
- Hoàn thiện đủ bộ 30–40 file audio tiếng Việt 5 kịch bản (kèm ground truth) để chuẩn bị benchmark.

---

## 6. Tài liệu & Minh chứng đính kèm
- **Repository:** https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws
- **Worklog Tuần 1:** `docs/worklogs/week1.md`
- **File minh chứng:** gồm sơ đồ kiến trúc `.png`/`.pdf` trong `docs/architecture` và ảnh minh chứng trong `docs/evidence/week1/`)*

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

- **Phạm vi & nguyên tắc sử dụng:** Chỉ dùng AI để tra cứu kiến trúc (*reference*), sinh khung cấu hình/tài liệu (*code & template generation*) và hỗ trợ phân tích lỗi (*debugging*). Toàn bộ hạ tầng đều được triển khai và kiểm chứng thật trên **AWS Academy Learner Lab (`us-east-1`)**.
(`24110128`) | `Antigravity` | **Phân tích đề & Kế hoạch:** Đối chiếu yêu cầu đề bài với báo cáo mẫu và ràng buộc Learner Lab (`us-east-1`, `LabRole`, EC2 ≤ `large`, EBS ≤ 100 GB, Tags); chia việc theo tuần. | **Phân tích đề & Kế hoạch:** Tự rà soát tiến độ thực tế của nhóm, tự tổng hợp và ghi nhận đúng số giờ làm thực tế. |
| | `Antigravity` | **Git & Tài liệu:** Tạo cấu trúc thư mục repo (`infra/`, `lambda/`, `worker/`, `eval/`, `docs/`), viết `.gitignore`, `README.md`, khung worklog & checklist minh chứng. | **Git & Tài liệu:** Tự lập repo GitHub cá nhân, mời cộng tác viên, quản lý nhánh, tự `commit`/`push` bằng tài khoản cá nhân và tự rà soát hoàn thiện nội dung worklog. |
| | `Antigravity` | **CloudFormation & AWS CLI:** Sinh khung `infra/foundation.yaml` (`S3 SSE-S3/CORS`, `SQS+DLQ`, `DynamoDB+GSI`, `Security Group`), soạn lệnh kiểm tra `LabRole`/VPC & `aws cloudformation deploy`; hỗ trợ debug lỗi `InvalidBucketName` (`${AWS::StackName}` có chữ hoa), hướng dẫn xóa stack `ROLLBACK_COMPLETE` và chuyển YAML sang tiếng Anh ASCII. | **CloudFormation & AWS thật:** Tự bật phiên **AWS Learner Lab (`us-east-1`)**, kiểm tra Account ID, Default VPC và `LabRole`; tự rà bỏ tạo IAM Role/User, truyền `LabRoleArn`, đổi bucket sang `${AWS::Region}`, chuyển YAML sang ASCII; tự thao tác CloudShell (xóa stack lỗi, upload lại file mới, deploy `CREATE_COMPLETE`) và kiểm tra từng tài nguyên + 3 Tags (`Project`, `Owner`, `Environment`) trên AWS Console kèm chụp ảnh có Account ID, Region, thời gian. |
| | `Antigravity`<br>`Lucid AI` | **Sơ đồ kiến trúc:** Viết prompt 4 tầng, rà soát file JSON export (`Antigravity`) và dựng sơ đồ nháp (`Lucid AI`). | **Sơ đồ kiến trúc:** Tự chỉnh sửa trực tiếp trên Lucidchart (sửa chính tả, bố cục 4 tầng, đường nối), tự xuất `.png`/`.pdf`, chụp ảnh và lưu link nguồn. |
| **Dương Duy Vinh**<br>(`24110148`) | `[Vinh điền tên AI hoặc "Không sử dụng"]` | **Whisper local & Đánh giá:** Tham khảo cấu trúc pipeline `faster-whisper` (`tiny`/`base`, `int8`) và hàm chuẩn hóa tiếng Việt (`Unicode NFC`, lowercase, bỏ dấu câu) trước khi tính `WER`/`CER` bằng `jiwer` *(Vinh bổ sung/chỉnh lại cho đúng phần AI đã dùng)*. | **Whisper local & Đánh giá:** Tự cài đặt môi trường (`ffmpeg`, `faster-whisper`, `jiwer`), tự chuẩn bị tập audio mẫu + ground truth tiếng Việt, tự chạy thử nghiệm trên máy, ghi nhận kết quả thực tế và tự commit code từ tài khoản GitHub cá nhân. |

- **Cam kết vận hành thật & vấn đáp:** Tất cả tài nguyên Tuần 1 đều chạy thực tế trên **AWS Academy Learner Lab (`us-east-1`)**, dùng `LabRole` (không tạo IAM User/Role), gắn đủ Tag `Project`/`Owner`/`Environment`, có ảnh chụp Console/CLI hiển thị rõ **Account ID, Region và thời gian**.


| Sinh viên | Tên AI | Phần AI hỗ trợ (chú thích chi tiết) | Phần sinh viên tự kiểm tra, chỉnh sửa & thực thi trên AWS thật |
| :--- | :--- | :--- | :--- |
| **Lê Tuấn Thành**<br>