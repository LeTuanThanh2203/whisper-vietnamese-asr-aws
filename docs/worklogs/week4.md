# Báo cáo & Worklog Tuần 4 (26/12/2026 – 01/01/2027)

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Đề tài** | Vietnamese Speech Recognition with Self-Hosted Whisper (`Group: AI/ML`) |
| **Học phần** | Điện toán đám mây (Cloud Computing) — Đợt 2, HK1 2026–2027 |
| **Giảng viên hướng dẫn** | TS. Huỳnh Xuân Phụng |
| **Môi trường AWS** | AWS Academy Learner Lab (`us-east-1`, `LabRole` & `LabInstanceProfile`, ngân sách `$50`) |
| **Repository GitHub** | https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws |

---

## 1. Mục tiêu tuần
- Vá bảo mật & chuẩn hóa công cụ triển khai theo rà soát kỹ thuật V2 (`infra/foundation.yaml`, `infra/template.yaml`, `infra/deploy.ps1`, `tests/test_throttling.py`).
- Khôi phục và kiểm thử luồng End-to-End thực tế qua **Web Batch ASR Portal** (`frontend/`), theo dõi **CloudWatch Dashboard** (4 widgets gồm `CPUCreditBalance`) và **2 Alarms**.
- Kiểm toán chi phí thực tế (**Billing & Cost Management** / **Learner Lab Budget**), tính chi phí quy đổi theo `RTF` thực tế.
- Hoàn tất **benchmark 35 mẫu / 5 kịch bản** & **5 câu SQL Amazon Athena**, quay **Video Demo chung (`<= 10 phút`)**.
- Viết **`infra/cleanup.sh`** để dọn dẹp sạch tài nguyên sau khi quay Demo xong, hoàn thiện báo cáo PDF/DOCX 8 chương và merge về `main` trước **`01/01/2027 23:59`**.

---

## 2. Công việc, Số giờ thực tế & Lịch sử Git

| Sinh viên | MSSV | Vai trò chính | Giờ thực tế | Commit / PR |
| :--- | :---: | :--- | :---: | :--- |
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Web Portal, benchmark 35 mẫu / 5 kịch bản, Athena SQL, phối hợp Video Demo & báo cáo | `9 giờ` | `1a88a47` (`PR #9`), `0e7283f`, `401c7a5`, `1e1a550`, `d0f535f`, `214c9c6`, `f413264`, [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13) |
| **Lê Tuấn Thành** | `24110128` | Vá bảo mật IaC/script, tạo `infra/cleanup.sh`, test Web Portal, chụp CloudWatch & Billing, hoàn thiện báo cáo & kịch bản Demo | `[Chốt tổng giờ cuối tuần — hiện ~6,5 giờ]` | `b9a63e8` (`PR #11`), `878e379`, *(và commit ảnh + worklog W4)* |

### Chi tiết đầu việc từng thành viên

#### **Lê Tuấn Thành (`24110128`):** *(Cập nhật đến `30/12/2026`)*
- **Vá bảo mật & chuẩn hóa script (theo rà soát V2):**
  - Bỏ tham số `AllowedSshCidr` và luật `SecurityGroupIngress` mở SSH port `22` (`0.0.0.0/0`) ở cả `infra/foundation.yaml` và `infra/template.yaml`, ưu tiên quản trị EC2 qua **SSM Session Manager**.
  - Chuẩn hóa `infra/deploy.ps1` (thêm `--region $Region`, bỏ fallback `0.0.0.0/0`, kiểm tra `$LASTEXITCODE`, chỉ in `ApiKeyId` thay vì giá trị khóa API).
  - Siết điều kiện `PASS` trong `tests/test_throttling.py` (chỉ chấp nhận `{200, 429}`, yêu cầu cả hai loại `> 0`, bỏ gợi ý `80/50`). Đã push commit `b9a63e8` và merge vào `main` qua `PR #11`.
  - Đồng bộ code mới của Vinh từ `origin/main` (`1a88a47`, `PR #9`) về nhánh `Thanh`.
- **Viết script dọn dẹp an toàn (`infra/cleanup.sh`):**
  - Tạo script Bash chuẩn `LF`/ASCII cho AWS CloudShell (yêu cầu gõ xác nhận `DELETE`, làm rỗng S3 lấy tên động từ `Outputs`, xóa Glue DB `whisper_asr_db`, xóa `WhisperASRStack`, xóa CloudWatch Log Groups của Lambda/Whisper và in bảng kiểm chứng trống sạch). Đã push commit `878e379`.
- **Kiểm thử luồng thật Web Portal, theo dõi CloudWatch & Billing (`Account 8913-7695-8469`, `us-east-1`):**
  - Khắc phục lỗi `WhisperPortalKey` (`xukzf07mbe`) ở trạng thái `Inactive` gây `403 Forbidden` (hiển thị như lỗi CORS trên Chrome), bật lại `Active` và chạy thành công luồng thật trên Web Batch ASR Portal (`frontend/index.html` qua Live Server).
  - Chụp và lưu 4 ảnh minh chứng thật tại `docs/evidence/week4/`: `01_web_batch_portal.jpg`, `01c_cloudwatch_dashboard.jpg`, `01c_cloudwatch_alarms.jpg`, `02_billing_or_budget.jpg`.
- **Tài liệu báo cáo, kịch bản Demo & ôn vấn đáp:**
  - Dựng bản báo cáo tổng kết 8 chương (trắng–đen, `Times New Roman 13 pt`, trang bìa mẫu HCM-UTE + logo, Mục lục tự động đủ `2.2`, viền bảng liền mạch `0,5 pt`) tại `agent/report/` (`.docx` & `.pdf`).
  - Soạn kịch bản quay Video Demo chung (`<= 10 phút`, ~`9p15s`) kèm lời thoại đầy đủ và giải thích từng chức năng/tham số.
- **Việc còn lại cuối tuần:** Quay Video Demo chung cùng Vinh → chạy `bash infra/cleanup.sh` chụp `03_cleanup_verified.png` → điền nốt số liệu `35/35`, Athena, `CPUCreditBalance`, link Video Demo vào báo cáo & merge `Thanh → main` trước `01/01/2027 23:59`.

#### **Dương Duy Vinh (`24110148`):**
- Đối chiếu hai lô Portal, chấm các bản chép lời đã lưu và tổng hợp kết quả Tiny và Base cho 35 cặp tệp. Xem [bảng theo mô hình](../../eval/results_summary.csv) và [kết quả theo kịch bản](../evidence/week4/aws-portal/scenarios.csv).
- Thiết lập hai bảng ngoài trên Athena và lưu [kết quả năm truy vấn](../evidence/week4/athena/README.md) trên dữ liệu có sẵn.
- Soạn [các mục báo cáo được phân công](../week4-report-vinh.md) và [kịch bản demo](../week4-demo.md). Phần 5 phút của Vinh trình bày code Portal, worker trên EC2, cách chấm điểm và đối chiếu kết quả trên S3 và Athena.
- Vinh xác nhận 9 giờ tuần 4. Cộng với [6 giờ tuần 1](week1.md), [13 giờ tuần 2](week2.md) và [9 giờ tuần 3](week3.md), tổng thời gian là 37 giờ. Xem nhật ký và bảng số liệu ở mục 8.

---

## 3. Kết quả đạt được *(Cập nhật đến `31/12/2026`)*

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **Vá bảo mật IaC & scripts** | Đã bỏ SSH `0.0.0.0/0` → SSM Session Manager, chuẩn hóa `deploy.ps1` & `test_throttling.py` (`b9a63e8`) | Không tạo `AWS::IAM::Role`/`User`, giữ nguyên các Logical ID |
| **Script Cleanup** | Đã có `infra/cleanup.sh` (`878e379`, `bash -n exit: 0`, có bước xác nhận `DELETE`) | Chờ quay xong Demo mới chạy dọn dẹp & chụp `03_cleanup_verified.png` |
| **Web Batch ASR Portal** | Đã chạy thật trên Live Server & chụp `01_web_batch_portal.jpg` | Bật `WhisperPortalKey` sang `Active`, kết nối HTTPS + `x-api-key` |
| **CloudWatch Monitoring** | Đã chụp `01c_cloudwatch_dashboard.jpg` (4 widgets) & `01c_cloudwatch_alarms.jpg` | `[Điền thêm con số CPUCreditBalance thấp nhất khi chốt báo cáo]` |
| **Billing / Lab Budget** | Đã chụp `02_billing_or_budget.jpg` (`Dec 2026`: `$0.02` MTD; Learner Lab hiện `Used $0 of $50` do làm tròn/cập nhật trễ) | Trang `Bills` bị chặn bởi chính sách Lab (`You need permissions`) |
| **Benchmark 35/35 & Athena** | Tiny 35/35, Base 35/35. WER lần lượt 69,79% và 48,14% trên 30 tệp có lời. Cả 5 truy vấn Athena đã hoàn tất. | Dùng kết quả hai lô Portal ngày 30/12. Đối chiếu với [CSV Athena](../evidence/week4/athena/02_models.csv). |
| **Video Demo (`<= 10p`)** | [Kịch bản mới](../week4-demo.md) chia 5 phút cho Thành và 5 phút cho Vinh. Đã có hai đoạn của Thành và bản dựng nháp. | Chờ hoàn tất phần trình bày của Vinh và bổ sung liên kết video cuối. |
| **Báo cáo tổng kết 8 chương** | Đã có bản `.docx`/`.pdf` hoàn chỉnh khung + 17 ảnh thật tại `agent/report/` | Chờ điền nốt link Video Demo, `35/35` & Cleanup |

---

## 4. Sự cố gặp phải & Cách khắc phục

| Sự cố thực tế | Nguyên nhân gốc rễ | Cách xử lý đã áp dụng |
| :--- | :--- | :--- |
| **Web Portal báo lỗi CORS (`No 'Access-Control-Allow-Origin'`) khi gọi `POST /jobs/presign`** | `OPTIONS` trả `200 OK` đủ header CORS, nhưng **`WhisperPortalKey` (`xukzf07mbe`) đang ở trạng thái `Inactive`** khiến API Gateway trả `403 Forbidden` (mặc định không kèm header CORS). | Bật `WhisperPortalKey` từ `Inactive` → `Active` trên API Gateway Console; kiểm tra `WhisperUsagePlan` gắn đúng stage `dev` → Web Portal hoạt động bình thường. |
| **Trang `Billing → Bills` báo `You need permissions`** | Chính sách AWS Academy Learner Lab giới hạn quyền xem hóa đơn chi tiết. | Chụp `Billing and Cost Management home` (`Dec 2026: $0.02` MTD, có Account ID & thời gian) kèm đối chiếu ngân sách `$50` trên cổng Learner Lab. |
| **Tài khoản Lab trước bị `deactivated` (`voc-cancel-cred`)** | Tài khoản `654654266887`, `876281167102` bị khóa trong Tuần 3; chưa xác định lệnh gây khóa. | Không bấm `Reset`, gửi email báo GVHD & ticket AWS Academy Support; chuyển sang hoàn tất kiểm chứng Web Portal/CloudWatch/Billing trên tài khoản Lab hoạt động (`8913-7695-8469`). |

---

## 5. Tài liệu & Minh chứng đính kèm (`docs/evidence/week4/`)
- `01_web_batch_portal.jpg` — Kết quả chạy thật trên Web Batch ASR Portal.
- `01c_cloudwatch_dashboard.jpg` — CloudWatch `WhisperASR-Dashboard` (4 widgets).
- `01c_cloudwatch_alarms.jpg` — 2 CloudWatch Alarms (`WhisperASR-DLQ-NotEmpty`, `WhisperASR-Lambda-Errors`).
- `02_billing_or_budget.jpg` — `Billing and Cost Management home` (`Dec 2026`).
- [Kết quả hai lô Portal](../evidence/week4/aws-portal/README.md), [CSV tổng hợp](../../eval/results_summary.csv) và [ảnh cùng bảng kết quả Athena](../evidence/week4/athena/README.md).
- Ảnh CloudWatch bổ sung trước khi chạy hai lô Portal gồm [Dashboard](../evidence/week4/cloudwatch/01c_cloudwatch_dashboard.png), [hai cảnh báo](../evidence/week4/cloudwatch/01c_cloudwatch_alarms.png), [lịch sử DLQ](../evidence/week4/cloudwatch/01c_cloudwatch_dlq_alarm_history.png) và [lịch sử Lambda](../evidence/week4/cloudwatch/01c_cloudwatch_lambda_alarm_history.png). Hai cảnh báo chuyển từ `Insufficient data` sang `OK` sau khi tạo. Các ảnh này chưa thể hiện tải của hai lô.
- Chờ bổ sung `03_cleanup_verified.png` sau khi quay demo và dọn tài nguyên.

---

## 6. Kế hoạch chuẩn bị phản biện (`04/01/2027`) & hội đồng (`12/01/2027`)
- Chốt toàn bộ commit & merge về `main` trước **`01/01/2027 23:59`** (không commit sau mốc này).
- Ôn tập bộ câu hỏi kiến trúc, bảo mật, AI/ASR, giải trình cấu hình & sử dụng AI trong báo cáo.

---

## 7. Khai báo sử dụng AI (LLM/AI Assistance)

| Sinh viên | Công cụ | Phần AI hỗ trợ | Phần sinh viên thực hiện hoặc kiểm tra |
| :--- | :--- | :--- | :--- |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Vá bảo mật & `cleanup.sh`:** Đề xuất bỏ `AllowedSshCidr`/port `22` ở 2 YAML, chuẩn hóa `deploy.ps1`, siết điều kiện PASS ở `test_throttling.py`, và viết khung `infra/cleanup.sh` an toàn (`DELETE` confirm). | Tự kiểm tra diff, commit & push nhánh `Thanh` (`b9a63e8`, `878e379`), merge `origin/main` (`1a88a47`) bằng tài khoản cá nhân. |
| **Lê Tuấn Thành**<br>(`24110128`) | `Antigravity` | **Chẩn đoán lỗi & tài liệu:** Hỗ trợ chẩn đoán lỗi CORS/`403` khi gọi API Gateway (`OPTIONS` OK → phát hiện API Key `Inactive`), soạn khung kịch bản Video Demo (`~9p15s`), khung báo cáo 8 chương (`.docx`/`.pdf`) và bản nháp worklog Tuần 4. | Tự kiểm tra & bật `WhisperPortalKey` sang `Active`, tự chạy test Web Portal trên Live Server, tự chụp 4 ảnh minh chứng thật (`docs/evidence/week4/`), tự rà soát số liệu và nội dung báo cáo trước khi nộp. |
| **Dương Duy Vinh**<br>(`24110148`) | ChatGPT/Codex | Hỗ trợ lập trình và kiểm thử cục bộ ngày 29/12, đọc kết quả từ DynamoDB và S3, chấm bản chép lời, thiết lập Athena, thực hiện SQL, tổng hợp tài liệu, che thông tin trên bản sao, điều chỉnh thời lượng video, soạn lời thoại và đồng bộ Git. | Vinh xác nhận 9 giờ làm việc, yêu cầu dùng dữ liệu hiện có và giữ riêng ảnh gốc. Cần rà soát bản nộp và giải thích quy trình xử lý, cách tính WER, CER và RTF khi bảo vệ. |

- **Cam kết:** Toàn bộ ảnh minh chứng AWS (`01_web_batch_portal.jpg`, `01c_cloudwatch_*.jpg`, `02_billing_or_budget.jpg`) đều chụp trực tiếp từ phiên AWS Academy Learner Lab đang chạy thật; mọi phần chưa thực hiện đều được đánh dấu rõ ràng.

---

## 8. Nhật ký và số liệu đối chiếu của Vinh

| Ngày | Phụ trách | Việc đã làm | Minh chứng |
|---|---|---|---|
| 29/12 | Vinh | Gửi yêu cầu hỗ trợ về tình trạng Learner Lab bị vô hiệu hóa. Trang tiếp nhận cho biết nhân viên sẽ liên hệ qua email. Chưa xác nhận khôi phục. | Xác nhận của AWS Support lưu riêng, không đăng dữ liệu tài khoản. |
| 29/12 | Vinh | Chốt [worklog tuần 3](week3.md), đồng bộ phần Thành, kiểm tra 9 bài Python, Portal với API mô phỏng và dữ liệu WAV. Đưa mã Portal, benchmark và SQL lên main lúc 21:14. | [PR #9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9), [bản tích hợp](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1a88a470077aa2af3b94bf264ee95016db1697e1) |
| 29/12 | Vinh | Khôi phục môi trường chạy riêng, kiểm tra 35 WAV, đo Tiny và Base trên CPU, đối chiếu số lỗi, thời gian và RAM. | [Mã đo](../../eval/benchmark_week4_local.py), [bốn bài kiểm thử](../../tests/test_week4_local.py), [dữ liệu và cách chạy](../evidence/week4/local/README.md) |
| 29/12 | Vinh | Soạn phần báo cáo được phân công, biểu đồ, bản nháp kịch bản 8 phút 45 giây và câu hỏi phản biện. | [Bản thảo](../week4-report-vinh.md), [demo và hỏi đáp](../week4-demo.md) |
| 30/12 | Nhóm | Lưu kết quả mô phỏng Moto cho nhận job có điều kiện, lease 240 giây và chuyển thư lỗi sang DLQ sau ba lần nhận. | [Nhật ký mô phỏng có sẵn](../evidence/week4/offline/moto-results.txt), chưa xác nhận trên AWS thật. |
| 30/12 | Vinh | Đối chiếu DynamoDB với các tên đối tượng TXT, SRT, JSON trên S3. Tổng hợp 70 bản TXT đã lưu theo hai lô Portal. Bổ sung báo cáo, năm câu SQL và kịch bản quay. | [Hồ sơ AWS](../evidence/week4/aws-portal/), [CSV](../../eval/results_summary.csv), [SQL Portal](../../eval/athena_portal.sql) |
| 31/12 | Vinh | Đồng bộ worklog với phần của Thành, bổ sung ảnh Athena và CloudWatch đã che thông tin. Chốt cách chia video 5 phút mỗi người và chuẩn bị phần giải thích mã nguồn qua ví dụ 03.wav. | [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13), [kịch bản và mốc quay](../week4-demo.md) |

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

Đã loại job Tiny `01.wav` thuộc lô riêng. Mỗi mô hình có 30 tệp có lời và 5 tệp không lời, không phát sinh văn bản ở 5 tệp này. Vinh dùng [kết quả đã lưu](../evidence/week4/aws-portal/results.jsonl) để tính điểm trên máy.

### Amazon Athena ngày 30/12

Từ 19:31 đến 19:36 giờ Việt Nam, nhóm tạo database `whisper_asr_db` và hai bảng ngoài trên Athena. Bảng nguồn đọc 71 JSON đã có, bảng điểm đọc 70 dòng ở tiền tố riêng `portal-scores-20261230/`. Cả [năm truy vấn báo cáo](../../eval/athena_portal.sql) đã hoàn tất. Hai lô được ghép đủ 35/35 dòng mỗi mô hình, kết quả khớp bảng trên. Không tạo job, chạy lại Whisper, chạy kiểm thử hay sửa JSON gốc.

### Giới hạn và việc còn lại

- Nhật ký Moto là mô phỏng trên máy. Chưa xác nhận idempotency và DLQ trên AWS thật, mốc thời gian từng phụ đề SRT hay mức CPUCreditBalance thấp nhất.
- Vinh đã chốt giờ. Thành sẽ chốt giờ thực tế của mình. Nhóm cần hoàn thiện video và báo cáo, lưu minh chứng trước khi dọn tài nguyên, sau đó bổ sung ảnh dọn dẹp và chi phí cuối kỳ.
