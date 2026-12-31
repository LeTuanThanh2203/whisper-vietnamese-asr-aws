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
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Đo Tiny và Base trên CPU, đối chiếu kết quả Portal trên AWS, chấm WER/CER, phân tích bằng Athena, viết báo cáo và chuẩn bị demo | `9 giờ` | [PR #9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9), `0e7283f`, `1e1a550`, `f413264`, `b0907fc`, [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13) |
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

#### **Dương Duy Vinh (`24110148`)** *(Cập nhật đến 31/12/2026)*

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

- **Hoàn thiện tài liệu và chuẩn bị phần trình bày (30–31/12)**
  - Soạn [bản thảo báo cáo](../week4-report-vinh.md) về mục tiêu, worker trên EC2, Portal, Athena, kết quả thực nghiệm, sự cố kỹ thuật và khai báo AI. Tổng hợp minh chứng của hai thành viên vào [PR #13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13), đã hợp nhất vào `main`.
  - Chuẩn bị [kịch bản 5 phút](../week4-demo.md) với ví dụ `03.wav`. [Tiny](../evidence/week4/aws-portal/results.jsonl#L3) nhận nhầm “tấn công” thành “tất cả”, còn [Base](../evidence/week4/aws-portal/results.jsonl#L38) nhận đúng cụm này. Trên toàn câu, [WER giảm từ 44% xuống 16%](../evidence/week4/aws-portal/metrics.csv) khi đổi từ Tiny sang Base, trong khi thời gian xử lý tăng từ 1,41 lên 3,88 giây.
  - **Việc còn lại** — Quay phần giải thích mã nguồn và minh chứng AWS, ghép với hai đoạn của Thành, rà soát số liệu trong bản báo cáo chung và bổ sung liên kết video sau khi hoàn tất.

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
| **Dương Duy Vinh**<br>(`24110148`) | ChatGPT/Codex | Hỗ trợ viết và thực thi mã đo trên máy, đối chiếu dữ liệu DynamoDB và S3, chấm điểm bằng JiWER, tạo bảng và thực hiện truy vấn Athena. Hỗ trợ soạn báo cáo, xử lý bản sao minh chứng, điều chỉnh thời lượng video và đồng bộ Git. | Chọn sử dụng lại hai lô Portal đã có, yêu cầu giữ riêng ảnh gốc và che thông tin tài khoản trên bản công khai. Phân chia thời lượng demo với Thành và chọn trình bày mã nguồn cùng kết quả AWS. |

- **Cam kết:** Toàn bộ ảnh minh chứng AWS (`01_web_batch_portal.jpg`, `01c_cloudwatch_*.jpg`, `02_billing_or_budget.jpg`) đều chụp trực tiếp từ phiên AWS Academy Learner Lab đang chạy thật; mọi phần chưa thực hiện đều được đánh dấu rõ ràng.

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

### Giới hạn và việc còn lại

- [Nhật ký Moto](../evidence/week4/offline/moto-results.txt) ghi nhận mô phỏng trên máy về nhận việc có điều kiện, thời hạn giữ việc 240 giây và chuyển tin lỗi sang DLQ sau ba lần nhận. Nhóm chưa xác nhận các tình huống này trên AWS thật.
- Nhóm đã đối chiếu tên tệp SRT, chưa kiểm tra từng mốc phụ đề. Các minh chứng hiện có chưa xác định mức CPUCreditBalance thấp nhất trong toàn bộ hai lô.
- Nhóm còn hoàn thiện video và báo cáo, lưu minh chứng trước khi dọn tài nguyên, sau đó bổ sung ảnh dọn dẹp và chi phí cuối kỳ.
