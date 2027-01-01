# Báo cáo & Worklog Tuần 4 (26/12/2026 – 01/01/2027)

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Đề tài** | Vietnamese Speech Recognition with Self-Hosted Whisper (`Group: AI/ML`) |
| **Học phần** | Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027 |
| **Giảng viên hướng dẫn** | TS. Huỳnh Xuân Phụng |
| **Môi trường AWS** | AWS Academy Learner Lab (`us-east-1`, `LabRole` & `LabInstanceProfile`, ngân sách `$50`) |
| **Repository GitHub** | https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws |
| **Video demo** | [Xem trên YouTube](https://youtu.be/PW-cfv52dKA?si=VFdZjzgmFK26SO8T) (8 phút 08 giây) |
| **Hồ sơ ngày 01/01/2027** | Báo cáo 8 chương, 28 trang, kèm nhật ký tuần 4 và liên kết video. |

---

## 1. Mục tiêu tuần

- Rà soát bảo mật và chuẩn hóa các tệp triển khai theo bản hướng dẫn V2 (`infra/foundation.yaml`, `infra/template.yaml`, `infra/deploy.ps1`, `tests/test_throttling.py`).
- Kiểm tra luồng phiên âm từ Web Batch ASR Portal đến worker trên EC2 và kết quả trên S3. Theo dõi bốn biểu đồ và hai cảnh báo CloudWatch.
- Đánh giá Tiny và Base trên cùng 35 tệp thuộc 5 kịch bản, đối chiếu kết quả bằng 5 truy vấn Amazon Athena.
- Đối chiếu chi phí AWS với ngân sách Learner Lab, ước tính chi phí theo RTF, viết `infra/cleanup.sh` và dọn tài nguyên sau khi quay demo.
- Hoàn thiện báo cáo Word và PDF, quay video chung tối đa 10 phút và đồng bộ mã nguồn lên `main` trước 23:59 ngày 01/01/2027.

---

## 2. Phân công, thời gian thực hiện và lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :---: | :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Đo Tiny và Base trên CPU, đối chiếu kết quả Portal trên AWS, chấm WER/CER, phân tích bằng Athena, hoàn thiện báo cáo, quay và ghép video demo | `9 giờ` | [PR #9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9), `0e7283f`, `1e1a550`, `f413264`, `b0907fc`, [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13) |
| **Lê Tuấn Thành** | `24110128` | Sửa cấu hình bảo mật, viết `infra/cleanup.sh`, gửi lô qua Portal, theo dõi CloudWatch và Billing, viết báo cáo và quay demo | `8 giờ` | [PR #11](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/11), `b9a63e8`, `878e379`, `3a5c2d1` |

**Tổng thời gian tuần 4 của nhóm là 17 giờ.**

### Chi tiết đầu việc từng thành viên

#### Lê Tuấn Thành (`24110128`)

- **Bảo mật và triển khai**
  - Bỏ tham số `AllowedSshCidr` và luật `SecurityGroupIngress` cho phép SSH từ `0.0.0.0/0` qua cổng 22 ở cả [foundation.yaml](../../infra/foundation.yaml) và [template.yaml](../../infra/template.yaml). Nhóm ưu tiên quản trị EC2 qua SSM Session Manager.
  - Cập nhật [deploy.ps1](../../infra/deploy.ps1) để truyền `--region $Region`, bỏ giá trị mặc định `0.0.0.0/0`, kiểm tra `$LASTEXITCODE` và chỉ in `ApiKeyId`.
  - Sửa điều kiện đạt trong [test_throttling.py](../../tests/test_throttling.py). Các phản hồi phải thuộc hai mã HTTP 200 và 429, mỗi mã xuất hiện ít nhất một lần. Bỏ gợi ý `80/50`. Nhóm đã hợp nhất thay đổi `b9a63e8` qua PR #11.
  - Đồng bộ mã của Vinh từ `origin/main` (`1a88a47`, PR #9) về nhánh `Thanh`.
- **Tập lệnh dọn tài nguyên**
  - Viết [cleanup.sh](../../infra/cleanup.sh) cho AWS CloudShell, lưu với ký tự xuống dòng LF tại commit `878e379`. Tập lệnh yêu cầu xác nhận `DELETE`, tra tên bucket từ đầu ra CloudFormation và có các bước làm rỗng bucket, xóa cơ sở dữ liệu Glue `whisper_asr_db`, stack `WhisperASRStack` và nhóm nhật ký liên quan.
  - Tập lệnh lọc nhóm nhật ký theo tên. Khi dùng chung tài khoản, cần đối chiếu từng tài nguyên với phạm vi đồ án trước khi xóa.
- **Web Portal, CloudWatch và Billing**
  - Xác định lỗi `403 Forbidden` khi gọi `POST /jobs/presign` liên quan tới `WhisperPortalKey` ở trạng thái `Inactive`. Sau khi bật lại khóa và kiểm tra cấu hình API, Thành gửi hai lô Tiny và Base từ giao diện mở bằng Live Server đến hệ thống trên AWS ở `us-east-1`.
  - Lưu bốn ảnh Portal, bảng điều khiển CloudWatch, hai cảnh báo và Billing trong [thư mục minh chứng tuần 4](../evidence/week4/) tại commit `3a5c2d1`.
- **Báo cáo và video**
  - Dựng bản thảo Word và PDF gồm 8 chương, trang bìa theo mẫu trường, mục lục tự động, danh mục hình và bảng. Bản thảo dùng phông Times New Roman 13 pt cho nội dung chính và đường viền bảng 0,5 pt. Soạn lời thoại về kiến trúc, các dịch vụ AWS và cấu hình triển khai.
  - Quay phần giới thiệu, triển khai và phần kết. Trong video đã ghép, Thành trình bày từ 00:00 đến 03:23 và từ 06:31 đến 08:08.

#### Dương Duy Vinh (`24110148`)

- **Chuẩn bị dữ liệu và đo hai mô hình trên máy cá nhân (29/12)**
  - Hoàn tất [PR #9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9) để đưa Web Portal, mã đánh giá và các truy vấn SQL của tuần 3 vào `main`. Đóng gói 35 tệp WAV để Thành sử dụng cùng bộ mẫu.
  - Khôi phục môi trường Python trên Windows và dùng [benchmark_week4_local.py](../../eval/benchmark_week4_local.py) để đo Tiny và Base trên cùng 35 tệp với hai luồng CPU. Lưu thời gian xử lý, mức RAM cao nhất và số lỗi của từng lượt. Tách [70 lượt đo trên máy](../evidence/week4/local/README.md) khỏi kết quả AWS.

- **Đối chiếu kết quả hai lô Web Portal trên AWS (30/12)**
  - Đối chiếu 71 bản ghi trong bảng DynamoDB `TranscriptionJobs` với danh sách đối tượng trên S3. Phát hiện một lô Tiny riêng chỉ có `01.wav`. Loại lượt này khỏi phép so sánh để mỗi tệp chỉ được tính một lần cho mỗi mô hình.
  - Ghép các tệp từ `01.wav` đến `35.wav` theo tên, đối chiếu kích thước và thời lượng. Cả [hai lô Portal](../evidence/week4/aws-portal/README.md) đều hoàn tất 35/35 công việc. Thu thập 70 bản chép lời TXT và đối chiếu tên các tệp SRT, JSON theo mã công việc.

- **Chấm chất lượng và so sánh tốc độ Tiny với Base (30/12)**
  - Dùng [summarize_portal.py](../../eval/summarize_portal.py) để chuẩn hóa lời chuẩn và bản chép lời, sau đó chấm bằng JiWER. Tính WER và CER trên 30 tệp có lời. Kiểm tra riêng 5 tệp không lời, cả hai mô hình đều không sinh văn bản.
  - Tổng hợp [kết quả theo mô hình](../../eval/results_summary.csv) và [năm kịch bản](../evidence/week4/aws-portal/scenarios.csv). Trên 1.400 đơn vị tham chiếu, Tiny mắc 977 lỗi và Base mắc 674 lỗi. Base giảm 303 lỗi, tương đương **21,64 điểm phần trăm WER**, nhưng cần thêm **81,926 giây** để xử lý cùng 623,38 giây âm thanh.

- **Phân tích bằng Amazon Athena (30/12)**
  - Portal ghi nhãn chung `adhoc` cho các tệp. Để phân tích theo từng kịch bản, ghép tên WAV với [nhãn trong bộ dữ liệu](../../eval/dataset/metadata.csv), lưu nhãn và số lỗi tại `portal-scores-20261230/` trên S3, giữ nguyên JSON gốc.
  - Tạo [hai bảng ngoài](../../eval/athena_portal_setup.sql) trong `whisper_asr_db`. Ghép dữ liệu vận hành với bảng điểm theo mã công việc, mã lô, tên tệp và mô hình. Cột `matched` trong [kết quả Athena](../evidence/week4/athena/02_models.png) xác nhận ghép đủ 35 dòng cho mỗi mô hình.
  - Hoàn tất [năm truy vấn SQL](../../eval/athena_portal.sql) về khối lượng xử lý, mô hình, kịch bản, trạng thái và định dạng. Lưu [CSV, ảnh và mã thực thi](../evidence/week4/athena/README.md) để đối chiếu với số liệu trong báo cáo.

- **Hoàn thiện báo cáo, video và hồ sơ tuần 4 (30/12/2026 – 01/01/2027)**
  - Soạn bản thảo báo cáo về mục tiêu, worker trên EC2, Portal, Athena, kết quả thực nghiệm, sự cố kỹ thuật và khai báo AI. Tổng hợp minh chứng của hai thành viên vào [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13), đã hợp nhất vào `main`.
  - Chuẩn bị [kịch bản ban đầu](../week4-demo.md) với ví dụ `03.wav`. [Tiny](../evidence/week4/aws-portal/results.jsonl#L3) nhận nhầm “tấn công” thành “tất cả”, còn [Base](../evidence/week4/aws-portal/results.jsonl#L38) nhận đúng cụm này. Trên toàn câu, [WER giảm từ 44% xuống 16%](../evidence/week4/aws-portal/metrics.csv) khi đổi từ Tiny sang Base, trong khi thời gian xử lý tăng từ 1,41 lên 3,88 giây.
  - Quay phần giải thích mã nguồn và minh chứng AWS, ghép với hai đoạn của Thành. Phần của Vinh trong bản cuối kéo dài từ 03:23 đến 06:31.
  - Đối chiếu ảnh Billing, ngân sách Learner Lab và tệp `costs.csv`. Bổ sung chi phí vào chương 6 và Phụ lục B, hoàn thiện bản Word 28 trang và xuất bản PDF.
  - Đóng gói báo cáo PDF, nhật ký tuần 4 và tệp Word chứa đường dẫn YouTube trong `BC_Tuan4_Whisper_ASR_24110148_24110128.zip`.

---

## 3. Kết quả đến ngày 01/01/2027

| Hạng mục | Kết quả | Minh chứng và phạm vi |
| :--- | :--- | :--- |
| Bảo mật | Bỏ luật SSH từ mọi địa chỉ, cập nhật công cụ triển khai và điều kiện đánh giá giới hạn lưu lượng. | PR #11 giữ nguyên các mã tài nguyên CloudFormation và dùng quyền có sẵn của Lab. |
| Web Batch ASR Portal | Giao diện chạy trên máy cá nhân. Worker EC2 xử lý đủ hai lô Tiny và Base, mỗi lô 35 tệp. | [Ảnh Portal lô Base](../evidence/week4/01_web_batch_portal.jpg) và [đối chiếu hai lô AWS](../evidence/week4/aws-portal/README.md). |
| Đánh giá và Athena | Ghép đủ 35 cặp tệp, hoàn thành 5 truy vấn. Trên 30 tệp có lời, WER của Tiny là 69,79% và của Base là 48,14%. | [Kết quả theo mô hình](../evidence/week4/athena/02_models.csv). Cả hai mô hình đều trả văn bản rỗng cho 5 tệp không lời. |
| CloudWatch | Theo dõi 4 biểu đồ và 2 cảnh báo. Tại mốc 00:55 trong bản ghi gốc `15-14-43`, `CPUCreditBalance` là **2,1564**. | Trang 20 của báo cáo. Giá trị tại một thời điểm chưa xác định được mức thấp nhất trong hai lô. |
| Chi phí | Billing Home hiển thị **0,47 USD** cho cả tài khoản tháng 12/2026. Learner Lab ghi nhận **0,50/50 USD** (1%). | Trang 21 và 28. Nhóm chưa tách được chi phí riêng của đồ án. |
| Dừng máy và dọn tài nguyên | Ảnh ngày 31/12 cho thấy EC2 `t3.large` tại `us-east-1a` ở trạng thái `Stopped`. Đã có tập lệnh dọn tài nguyên. | Hình 6.2 và Bảng 6.2, trang 22. Chưa xác nhận đã xóa toàn bộ tài nguyên hoặc triển khai lại sau khi dọn. |
| Video | [Video demo trên YouTube](https://youtu.be/PW-cfv52dKA?si=VFdZjzgmFK26SO8T) dài **08:08**, độ phân giải 1920 × 1080. | Bảng 8.3, trang 25 ghi các mốc trình bày của từng thành viên. |
| Báo cáo | Hoàn thiện bản Word và PDF gồm **28 trang, 8 chương và 2 phụ lục**. | Phụ lục A đối chiếu 35 cặp tệp. Phụ lục B tổng hợp chi phí. |

---

## 4. Sự cố và cách xử lý

| Sự cố | Kết quả kiểm tra | Cách xử lý |
| :--- | :--- | :--- |
| Trình duyệt báo lỗi CORS khi gọi `POST /jobs/presign` | `OPTIONS` trả HTTP 200 kèm các header CORS. API Gateway trả HTTP 403 cho yêu cầu tiếp theo khi khóa `WhisperPortalKey` đang tắt. | Thành bật lại khóa, kiểm tra `WhisperUsagePlan` gắn với stage `dev` và sử dụng lại Portal. |
| Trang Bills báo `You need permissions` | Tài khoản Learner Lab không có quyền xem hóa đơn chi tiết. | Nhóm đối chiếu Billing Home, ngân sách Lab và dữ liệu Cost Explorer theo dịch vụ. Xem Phụ lục B của báo cáo. |
| Learner Lab trước đó bị vô hiệu hóa | Nhóm từng gặp thông báo từ chối quyền liên quan tới `voc-cancel-cred`. Chưa xác định nguyên nhân vô hiệu hóa. | Nhóm giữ nguyên hiện trạng, báo giảng viên và gửi yêu cầu hỗ trợ. Các kết quả Portal, CloudWatch và Billing dùng tài khoản Lab đang hoạt động mà nhóm được phép sử dụng. |

---

## 5. Tài liệu và minh chứng

### Video demo và báo cáo

Các mốc dưới đây theo [video đã biên tập](https://youtu.be/PW-cfv52dKA?si=VFdZjzgmFK26SO8T) và Bảng 8.3 của báo cáo.

| Thời gian | Người trình bày | Nội dung |
| :--- | :--- | :--- |
| [00:00–01:08](https://youtu.be/PW-cfv52dKA?t=0) | Thành | Đề tài, yêu cầu và kiến trúc hệ thống. |
| [01:08–03:23](https://youtu.be/PW-cfv52dKA?t=68) | Thành | Triển khai hạ tầng, hàng đợi, trạng thái công việc, Lambda và API. |
| [03:23–04:11](https://youtu.be/PW-cfv52dKA?t=203) | Vinh | Giao diện Portal, chọn mô hình và tải tệp lên S3. |
| [04:11–05:37](https://youtu.be/PW-cfv52dKA?t=251) | Vinh | Worker Whisper trên EC2, tệp TXT, phụ đề SRT và cách chấm điểm. |
| [05:37–06:31](https://youtu.be/PW-cfv52dKA?t=337) | Vinh | Ghép dữ liệu trên Athena và so sánh tốc độ, tỷ lệ lỗi. |
| [06:31–08:08](https://youtu.be/PW-cfv52dKA?t=391) | Thành | Theo dõi CloudWatch và tổng kết. |

### Minh chứng trong kho mã

- [Ảnh Web Portal](../evidence/week4/01_web_batch_portal.jpg) ghi nhận 35/35 tệp hoàn tất ở lô Base.
- [Bảng điều khiển](../evidence/week4/01c_cloudwatch_dashboard.jpg) và [hai cảnh báo](../evidence/week4/01c_cloudwatch_alarms.jpg) cho hàng đợi lỗi và Lambda.
- [Ảnh Billing ngày 30/12/2026](../evidence/week4/02_billing_or_budget.jpg) ghi nhận 0,02 USD lũy kế tại thời điểm chụp. Phụ lục B của bản PDF có số liệu đối chiếu ngày 01/01/2027.
- [Kết quả hai lô Portal](../evidence/week4/aws-portal/README.md), [CSV tổng hợp](../../eval/results_summary.csv) và [ảnh cùng bảng kết quả Athena](../evidence/week4/athena/README.md).
- Ảnh trước khi chạy hai lô gồm [Dashboard](../evidence/week4/cloudwatch/01c_cloudwatch_dashboard.png), [hai cảnh báo](../evidence/week4/cloudwatch/01c_cloudwatch_alarms.png), [lịch sử DLQ](../evidence/week4/cloudwatch/01c_cloudwatch_dlq_alarm_history.png) và [lịch sử Lambda](../evidence/week4/cloudwatch/01c_cloudwatch_lambda_alarm_history.png). Hai cảnh báo chuyển từ `Insufficient data` sang `OK` sau khi tạo. Các ảnh này chưa thể hiện tải của hai lô.

---

## 6. Chuẩn bị phản biện ngày 04/01/2027 và hội đồng ngày 12/01/2027

- Đối chiếu phiên bản mã nguồn và nhật ký trên `main` với mốc chốt 23:59 ngày 01/01/2027.
- Thành chuẩn bị giải thích cấu hình hạ tầng, quyền của LabRole, cách xử lý lỗi 403, cảnh báo CloudWatch và phạm vi dọn tài nguyên.
- Vinh chuẩn bị giải thích luồng tải tệp, worker, cách ghép đúng hai lô trên Athena, cách tính WER, CER và RTF.
- Cả hai thành viên đối chiếu phần khai báo AI với mã nguồn, kết quả và minh chứng mình phụ trách.

---

## 7. Khai báo sử dụng AI

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | :--- | :--- | :--- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | Đề xuất bỏ `AllowedSshCidr`/port `22` ở 2 YAML, chuẩn hóa `deploy.ps1`, siết điều kiện PASS ở `test_throttling.py`, và viết khung `infra/cleanup.sh` an toàn (`DELETE` confirm). | Tự kiểm tra diff, commit & push nhánh `Thanh` (`b9a63e8`, `878e379`), merge `origin/main` (`1a88a47`) bằng tài khoản cá nhân. |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | Hỗ trợ chẩn đoán lỗi CORS và HTTP 403, soạn kịch bản ban đầu, khung báo cáo 8 chương và bản nháp nhật ký tuần 4. | Tự kiểm tra & bật `WhisperPortalKey` sang `Active`, tự chạy test Web Portal trên Live Server, tự chụp 4 ảnh minh chứng thật (`docs/evidence/week4/`), tự rà soát số liệu và nội dung báo cáo trước khi nộp. |
| **Dương Duy Vinh**<br>(`24110148`) | ChatGPT/Codex | Hỗ trợ viết và thực thi mã đo trên máy, đối chiếu dữ liệu DynamoDB và S3, chấm điểm bằng JiWER, tạo bảng và thực hiện truy vấn Athena. Hỗ trợ xử lý bản sao minh chứng, biên tập video, đối chiếu chi phí, hoàn thiện báo cáo, cập nhật nhật ký, đóng gói hồ sơ và đồng bộ Git. | Chọn sử dụng lại hai lô Portal đã có, yêu cầu giữ riêng ảnh gốc và che thông tin tài khoản trên bản công khai. Trực tiếp trình bày mã nguồn và kết quả AWS, cung cấp liên kết video và xác nhận số giờ thực hiện. |

Nhóm dùng ảnh chụp từ giao diện Portal trên máy cá nhân và từ AWS Console. Các phép đo trên máy, mô phỏng và kết quả chạy trên AWS được ghi riêng ở mục 8.

---

## 8. Số liệu đối chiếu và phạm vi minh chứng

Ngày 29/12, Vinh gửi yêu cầu hỗ trợ khi Learner Lab bị vô hiệu hóa và lưu riêng xác nhận tiếp nhận. Trong thời gian chờ, Vinh chuẩn bị số liệu trên Windows. Báo cáo dùng hai lô AWS ngày 30/12 làm kết quả chính. Hai môi trường có cấu hình và cách đo thời gian khác nhau.

### Kết quả cục bộ ngày 29/12

Sau khi bổ sung phần đo tuần 4, cả 16 kiểm thử Python đều đạt trên máy. Bộ thử gồm 2 bài chấm điểm tuần 2, 1 bài mô phỏng đánh thức máy, 6 bài benchmark tuần 3, 4 bài cho phép đo cục bộ tuần 4 và 3 bài kiểm tra worker. Con số này không bao gồm các bài gọi dịch vụ AWS.

| Mô hình | Lượt | WER | CER | RTF toàn tập | Xử lý (giây) | RAM đỉnh (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| Tiny | 35 | 68,93% | 42,11% | 0,0709 | 44,22 | 293,85 |
| Base | 35 | 50,07% | 27,51% | 0,0850 | 52,98 | 326,83 |

Mỗi mô hình xử lý 623,38 giây âm thanh. WER và CER tính trên 30 tệp có lời. Cả hai đều không sinh chữ ở 5 tệp không lời. Base giảm 18,86 điểm phần trăm WER nhưng mất thêm 8,77 giây, tính trên số liệu chưa làm tròn. Đây là phép đo trên Windows với hai luồng CPU.

### Kết quả AWS từ Portal ngày 30/12

| Mô hình | Hoàn tất | WER | CER | RTF toàn tập | Xử lý (giây) | RAM đỉnh (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| Tiny | 35/35 | 69,79% | 42,83% | 0,1883 | 117,360 | 383,59 |
| Base | 35/35 | 48,14% | 26,00% | 0,3197 | 199,286 | 437,24 |

Trong [bảng đối chiếu 35 cặp](../evidence/week4/aws-portal/ket-qua.html), Base có WER thấp hơn Tiny ở 27/30 tệp có lời. Ba ngoại lệ là `13.wav`, `23.wav` và `29.wav`. RTF toàn tập bằng tổng thời gian xử lý của worker chia cho 623,38 giây âm thanh của mỗi lô.

### Amazon Athena ngày 30/12

Từ 19:31 đến 19:36 giờ Việt Nam, nhóm tạo database `whisper_asr_db` và hai bảng ngoài trên Athena. Bảng nguồn đọc 71 JSON đã có, bảng điểm đọc 70 dòng ở tiền tố riêng `portal-scores-20261230/`. Cả [năm truy vấn báo cáo](../../eval/athena_portal.sql) đã hoàn tất. Hai lô được ghép đủ 35/35 dòng mỗi mô hình, kết quả khớp bảng trên. Không tạo job, chạy lại Whisper, chạy kiểm thử hay sửa JSON gốc.

### Chi phí và tài nguyên ghi nhận cuối đợt

Ngày 01/01/2027, nhóm đối chiếu ba nguồn trên cùng tài khoản Lab. Mỗi nguồn có phạm vi riêng nên nhóm không cộng các số liệu này.

| Nguồn | Số liệu | Cách đọc |
| :--- | :--- | :--- |
| Billing Home | 0,47 USD | Tổng tháng 12/2026 của tài khoản. Số 1,18 USD là dự báo tháng 1/2027. |
| Learner Lab | 0,50 USD trên 50 USD | Đã dùng 1% ngân sách Lab tại thời điểm chụp. |
| Cost Explorer | 0,00 USD sau khi làm tròn đến cent | Tệp `costs.csv` cho kỳ 01–31/12/2026 có tổng các khoản dương và âm là −0,0000006308 USD. Dữ liệu nhóm theo dịch vụ, chưa lọc theo thẻ dự án. |

Nhóm chưa xác định được nguyên nhân chênh lệch giữa các nguồn hay chi phí riêng của đồ án. Theo giả định giá CPU 0,0832 USD/giờ máy tại mục 6.2 của báo cáo, chi phí CPU **ước tính** cho một giờ âm thanh là 0,0157 USD với Tiny và 0,0266 USD với Base. Phép tính dùng RTF toàn tập và chưa gồm lưu trữ hay thời gian chờ.

### Giới hạn của minh chứng

- [Nhật ký Moto](../evidence/week4/offline/moto-results.txt) ghi nhận mô phỏng trên máy về nhận việc có điều kiện, thời hạn giữ việc 240 giây và chuyển tin lỗi sang DLQ sau ba lần nhận. Nhóm chưa xác nhận các tình huống này trên AWS thật.
- Nhóm đã đối chiếu tên tệp SRT, chưa kiểm tra từng mốc phụ đề. Các minh chứng hiện có chưa xác định mức CPUCreditBalance thấp nhất trong toàn bộ hai lô.
- Ảnh EC2 ngày 31/12 xác nhận máy đã dừng tại thời điểm chụp. Nhóm chưa có danh sách tài nguyên sau khi dọn hoặc nhật ký triển khai lại để xác nhận hai bước này.
