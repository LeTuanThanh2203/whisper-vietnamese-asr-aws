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
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Whisper Local (`tiny`/`base`), Dataset mẫu, đo `WER`/`CER`/`RTF` | 6 giờ | [Commit benchmark tuần 1 của Vinh](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/a7ca9a729216265bf6bfe52fbd2cb072ad7d4ab5) |
| **Lê Tuấn Thành** | `24110128` | Git Repo, Sơ đồ kiến trúc, `LabRole`/VPC, `foundation.yaml`, Evidence | 8 giờ | `89146bc`, `c8e1633` |

### Chi tiết đầu việc từng thành viên
- **Lê Tuấn Thành (`24110128`):**
  - Khởi tạo repo `whisper-vietnamese-asr-aws`, cấu trúc thư mục, `.gitignore`, `README.md`.
  - Kiểm tra tài khoản AWS Learner Lab (`us-east-1`): Account ID (`aws sts get-caller-identity`), Default VPC/Subnets, kiểm tra policy của `LabRole`.
  - Viết & deploy CloudFormation `infra/foundation.yaml` (stack `WhisperASRStack`, gắn đủ 3 Tags, không tạo IAM Role/User).
  - Vẽ & xuất sơ đồ kiến trúc 4 tầng (`docs/architecture/`), tổng hợp ảnh minh chứng Tuần 1 (`docs/evidence/week1/`).
  - *Link commit/PR:*
    - https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/c8e1633
    - https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/01330e5
    - [Hạ tầng AWS](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/89146bc) · [Worklog của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/5b2a233)

- **Dương Duy Vinh (`24110148`):**
  - Chuẩn bị 5 đoạn đọc tiếng Việt từ tập kiểm thử FLEURS (tổng 54,66 giây). Mỗi file WAV có một bản chép lời tham chiếu cùng mã mẫu. [Danh sách mẫu và nguồn](../../eval/dataset/metadata.csv)
  - Chạy `tiny` và `base` trên cùng 5 file bằng `faster-whisper`, với CPU 4 luồng, `int8` và ngôn ngữ tiếng Việt. [Mã nhận dạng](../../worker/whisper_engine.py)
  - Chuẩn hóa bản tham chiếu và bản nhận dạng về Unicode NFC, chuyển thành chữ thường, bỏ dấu câu và gộp khoảng trắng trước khi tính WER, CER bằng `jiwer`. Đo thời gian chép lời sau khi nạp mô hình. [Mã đánh giá](../../eval/benchmark_local.py)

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

### Kết quả nhận dạng tiếng Việt trên máy cá nhân

Bảng tổng hợp 10 lượt đo (5 mẫu × 2 mô hình) lúc 02:27:53 ngày 11/12/2026 (GMT+7). WER và CER được tính trên toàn bộ tập mẫu. RTF bằng tổng thời gian xử lý chia cho 54,66 giây âm thanh.

| Mô hình | WER | CER | RTF | Thời gian xử lý |
| --- | ---: | ---: | ---: | ---: |
| `tiny` | 39,7% | 19,2% | 0,042 | 2,32 giây |
| `base` | 24,6% | 11,6% | 0,064 | 3,50 giây |

Trên 5 mẫu, `base` giảm WER 15,1 điểm phần trăm so với `tiny` và mất thêm 1,18 giây xử lý. Riêng mẫu `02.wav`, `tiny` có WER thấp hơn (68,8% so với 75,0%). [Kết quả từng file và bản chép lời](../evidence/week1/benchmark-local.csv)

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Deploy CloudFormation fail (`InvalidBucketName`) và kẹt `ROLLBACK_COMPLETE`** | Template dùng `${AWS::StackName}` (`WhisperASRStack` có chữ hoa), vi phạm quy tắc tên S3 Bucket (chỉ cho phép chữ thường). Stack fail lần đầu bị khóa ở trạng thái `ROLLBACK_COMPLETE`. | Đổi tên bucket sang `!Sub "whisper-asr-${AWS::AccountId}-${AWS::Region}"` (`us-east-1` toàn chữ thường); chạy `aws cloudformation delete-stack` xóa stack lỗi rồi deploy lại thành công. |
| **Nguy cơ lỗi encoding tiếng Việt có dấu trong file YAML** | Comment/Description có dấu tiếng Việt dễ gây lỗi ký tự khi upload qua CloudShell/CLI. | Chuyển toàn bộ nội dung `infra/foundation.yaml` sang tiếng Anh thuần ASCII. |
| Tải trọng số Whisper bị gián đoạn | Kết nối trực tiếp tới Hugging Face bị ngắt khi tải mô hình. | Tải hai bộ trọng số qua máy chủ bản sao và lưu trên máy để dùng lại khi chạy thử. |

---

## 5. Kế hoạch Tuần 2 (12/12/2026 – 18/12/2026)
- Nâng cấp stack `WhisperASRStack` bổ sung 3 hàm **AWS Lambda** (`presign_upload`, `submit_batch`, `get_jobs`), **API Gateway** (`API Key + Usage Plan`) và **EC2 `t3.large`** (`LabInstanceProfile`, EBS `30 GiB gp3`) chạy `faster-whisper` worker.
- Vinh và Thành phối hợp chạy lại 5 mẫu tuần 1 để đo tốc độ trên EC2, kiểm thử luồng `S3 → SQS → EC2 Worker → DynamoDB/S3` end-to-end và test thực tế quyền bật/tắt EC2 của `LabRole`.
- Hoàn thiện đủ bộ 30–40 file audio tiếng Việt 5 kịch bản (kèm ground truth) để chuẩn bị benchmark.

---

## 6. Tài liệu & Minh chứng đính kèm
- **Repository:** https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws
- **Worklog Tuần 1:** `docs/worklogs/week1.md`
- **File minh chứng:** gồm sơ đồ kiến trúc `.png`/`.pdf` trong `docs/architecture` và ảnh minh chứng trong `docs/evidence/week1/`.
- **Minh chứng phần benchmark và Git** — [Ảnh 6 – Kết quả terminal](../evidence/week1/anh-6-benchmark-local.png) · [Ảnh 7 – Lịch sử commit của hai thành viên](../evidence/week1/anh-7-lich-su-commit-github.png)

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| --- | --- | --- | --- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Phân tích đề & Kế hoạch:** Đối chiếu yêu cầu đề bài với báo cáo mẫu và ràng buộc Learner Lab (`us-east-1`, `LabRole`, EC2 ≤ `large`, EBS ≤ 100 GB, Tags); chia việc theo tuần. | **Phân tích đề & Kế hoạch:** Tự rà soát tiến độ thực tế của nhóm, tự tổng hợp và ghi nhận đúng số giờ làm thực tế. |
| | `Antigravity` | **Git & Tài liệu:** Tạo cấu trúc thư mục repo (`infra/`, `lambda/`, `worker/`, `eval/`, `docs/`), viết `.gitignore`, `README.md`, khung worklog & checklist minh chứng. | **Git & Tài liệu:** Tự lập repo GitHub cá nhân, mời cộng tác viên, quản lý nhánh, tự `commit`/`push` bằng tài khoản cá nhân và tự rà soát hoàn thiện nội dung worklog. |
| | `Antigravity` | **CloudFormation & AWS CLI:** Sinh khung `infra/foundation.yaml` (`S3 SSE-S3/CORS`, `SQS+DLQ`, `DynamoDB+GSI`, `Security Group`), soạn lệnh kiểm tra `LabRole`/VPC & `aws cloudformation deploy`; hỗ trợ debug lỗi `InvalidBucketName` (`${AWS::StackName}` có chữ hoa), hướng dẫn xóa stack `ROLLBACK_COMPLETE` và chuyển YAML sang tiếng Anh ASCII. | **CloudFormation & AWS thật:** Tự bật phiên **AWS Learner Lab (`us-east-1`)**, kiểm tra Account ID, Default VPC và `LabRole`; tự rà bỏ tạo IAM Role/User, truyền `LabRoleArn`, đổi bucket sang `${AWS::Region}`, chuyển YAML sang ASCII; tự thao tác CloudShell (xóa stack lỗi, upload lại file mới, deploy `CREATE_COMPLETE`) và kiểm tra từng tài nguyên + 3 Tags (`Project`, `Owner`, `Environment`) trên AWS Console kèm chụp ảnh có Account ID, Region, thời gian. |
| | `Antigravity`<br>`Lucid AI` | **Sơ đồ kiến trúc:** Viết prompt 4 tầng, rà soát file JSON export (`Antigravity`) và dựng sơ đồ nháp (`Lucid AI`). | **Sơ đồ kiến trúc:** Tự chỉnh sửa trực tiếp trên Lucidchart (sửa chính tả, bố cục 4 tầng, đường nối), tự xuất `.png`/`.pdf`, chụp ảnh và lưu link nguồn. |
| **Dương Duy Vinh**<br>(`24110148`) | ChatGPT/Codex | **Dữ liệu và mô hình.** Thiết lập pipeline tải 5 mẫu âm thanh tiếng Việt (WAV) kèm bản chép lời gốc từ bộ dữ liệu FLEURS, ánh xạ dữ liệu vào `metadata.csv` và cấu hình tải trọng số mô hình `tiny`, `base` để thực nghiệm trên CPU. *(Dùng ChatGPT/Codex để tra cứu nhanh API tải dữ liệu và kiểm tra cấu trúc script chuẩn hóa CSV).* | Trực tiếp phụ trách mảng thử nghiệm mô hình Whisper của nhóm; chủ động thiết kế kịch bản đánh giá công bằng (so sánh chéo hai biến thể `tiny` và `base` trên cùng tập dữ liệu chuẩn) nhằm tìm ra cấu hình tối ưu cho hệ thống. |
| | ChatGPT/Codex | **Mã nguồn.** Trực tiếp xây dựng module nhận dạng tiếng Việt (`worker/whisper_engine.py`) và bộ công cụ đánh giá tự động (`eval/benchmark_local.py`) tích hợp chuẩn hóa văn bản, tính độ chính xác qua `jiwer` và đo hiệu năng xử lý. *(Tham khảo ChatGPT/Codex để gợi ý cú pháp thư viện `jiwer` và tối ưu hàm đo thời gian thực thi).* | Lựa chọn bộ 3 chỉ số cốt lõi là **WER**, **CER** và **RTF** làm tiêu chuẩn đánh giá để cân bằng giữa độ chính xác nhận dạng và tốc độ phản hồi thực tế; trực tiếp kiểm thử và tinh chỉnh logic xử lý của mã nguồn. |
| | ChatGPT/Codex | **Chạy thử và tổng hợp.** Trực tiếp vận hành toàn bộ quá trình chạy benchmark cho cả hai mô hình trên máy cá nhân, thu thập kết quả ra file CSV và hoàn thiện báo cáo. *(Chỉ dùng ChatGPT/Codex để hỗ trợ định dạng bảng số liệu từ file CSV sang văn bản worklog).* | Trực tiếp chạy thực nghiệm trên môi trường local, theo dõi tiến trình, đối chiếu sai số và quyết định tái chạy benchmark để chốt bộ số liệu cuối cùng có độ tin cậy cao nhất; thu thập và đóng gói đầy đủ minh chứng thực nghiệm gồm kết quả PowerShell (**Ảnh 6**) và lịch sử commit GitHub của nhóm (**Ảnh 7**). |
- **Cam kết vận hành thật & vấn đáp:** Các tài nguyên hạ tầng AWS của Tuần 1 đều chạy thực tế trên **AWS Academy Learner Lab (`us-east-1`)**, dùng `LabRole` (không tạo IAM User/Role), gắn đủ Tag `Project`/`Owner`/`Environment`, có ảnh chụp Console/CLI hiển thị rõ **Account ID, Region và thời gian**.
