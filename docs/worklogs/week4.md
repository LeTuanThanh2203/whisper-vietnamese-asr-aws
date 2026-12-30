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
| **Dương Duy Vinh** *(Trưởng nhóm)* | `24110148` | Web Portal, benchmark 35 mẫu / 5 kịch bản, Athena SQL, phối hợp Video Demo & báo cáo | `[Vinh cập nhật — >= 8,0 giờ]` | `1a88a47` (`PR #9`), `[bổ sung commit W4]` |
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
- `[Vinh cập nhật chi tiết đầu việc chạy benchmark 35/35 mẫu, Amazon Athena 5 SQL, ghép Video Demo và phần báo cáo Chương 1, 3.4–3.6, 5.1, 5.3, 8]`

---

## 3. Kết quả đạt được *(Cập nhật đến `30/12/2026`)*

| Hạng mục | Kết quả / Trạng thái | Ghi chú tuân thủ Learner Lab |
| :--- | :--- | :--- |
| **Vá bảo mật IaC & scripts** | Đã bỏ SSH `0.0.0.0/0` → SSM Session Manager, chuẩn hóa `deploy.ps1` & `test_throttling.py` (`b9a63e8`) | Không tạo `AWS::IAM::Role`/`User`, giữ nguyên các Logical ID |
| **Script Cleanup** | Đã có `infra/cleanup.sh` (`878e379`, `bash -n exit: 0`, có bước xác nhận `DELETE`) | Chờ quay xong Demo mới chạy dọn dẹp & chụp `03_cleanup_verified.png` |
| **Web Batch ASR Portal** | Đã chạy thật trên Live Server & chụp `01_web_batch_portal.jpg` | Bật `WhisperPortalKey` sang `Active`, kết nối HTTPS + `x-api-key` |
| **CloudWatch Monitoring** | Đã chụp `01c_cloudwatch_dashboard.jpg` (4 widgets) & `01c_cloudwatch_alarms.jpg` | `[Điền thêm con số CPUCreditBalance thấp nhất khi chốt báo cáo]` |
| **Billing / Lab Budget** | Đã chụp `02_billing_or_budget.jpg` (`Dec 2026`: `$0.02` MTD; Learner Lab hiện `Used $0 of $50` do làm tròn/cập nhật trễ) | Trang `Bills` bị chặn bởi chính sách Lab (`You need permissions`) |
| **Benchmark 35/35 & Athena** | `[Chờ bổ sung kết quả cuối từ Vinh]` | — |
| **Video Demo (`<= 10p`)** | `[Chờ quay chung cùng Vinh theo kịch bản ~9p15s]` | — |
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
- `[Chờ bổ sung sau khi quay Demo]: 03_cleanup_verified.png`, bảng `eval/results_summary.csv`, ảnh Athena.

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
| **Dương Duy Vinh**<br>(`24110148`) | `[Vinh bổ sung]` | `[Vinh bổ sung phần AI hỗ trợ Tuần 4]` | `[Vinh bổ sung phần tự thực hiện, đo đạc và kiểm chứng]` |

- **Cam kết:** Toàn bộ ảnh minh chứng AWS (`01_web_batch_portal.jpg`, `01c_cloudwatch_*.jpg`, `02_billing_or_budget.jpg`) đều chụp trực tiếp từ phiên AWS Academy Learner Lab đang chạy thật; mọi phần chưa thực hiện đều được đánh dấu rõ ràng.
