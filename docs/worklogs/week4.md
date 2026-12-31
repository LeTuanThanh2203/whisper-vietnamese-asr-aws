# Nhật ký tuần 4 (26/12/2026 – 01/01/2027)

- **Đề tài** — Vietnamese Speech Recognition with Self-Hosted Whisper
- **Học phần** — Điện toán đám mây, đợt 2, học kỳ 1 năm học 2026–2027
- **Giảng viên hướng dẫn** — TS. Huỳnh Xuân Phụng
- **Môi trường** — AWS Academy Learner Lab, `us-east-1`, `LabRole` và `LabInstanceProfile`

## 1. Mục tiêu tuần

- So sánh tốc độ và độ chính xác của Tiny và Base trên cùng 35 tệp âm thanh thuộc năm kịch bản.
- Rà soát bảo mật, theo dõi hệ thống bằng CloudWatch và phân tích kết quả bằng Athena.
- Tổng hợp chi phí, chuẩn bị dọn tài nguyên, hoàn thiện báo cáo và video demo tối đa 10 phút.

## 2. Phân công và số giờ thực tế

| Sinh viên | MSSV | Tuần 4 | Tổng 4 tuần | PR chính |
|---|---|---:|---:|---|
| Dương Duy Vinh (trưởng nhóm) | 24110148 | 9 giờ | 37 giờ | [#9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9), [#13](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/13), [#14](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/14) |
| Lê Tuấn Thành | 24110128 | 8 giờ | 33 giờ | [#11](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/11), [#12](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/12) |

### Lê Tuấn Thành

- Bỏ luật mở SSH công khai trong hai mẫu CloudFormation, cập nhật [tập lệnh triển khai](../../infra/deploy.ps1) để chỉ in mã định danh khóa API và siết điều kiện đánh giá phản hồi HTTP 200/429.
- Khắc phục lỗi truy cập Portal, theo dõi các lô trên AWS và lưu ảnh Portal, CloudWatch, Billing.
- Viết [tập lệnh dọn tài nguyên](../../infra/cleanup.sh) cho CloudShell, soạn khung báo cáo tám chương và chuẩn bị hai đoạn video mở đầu, kết thúc.

### Dương Duy Vinh

- Ngày 29/12, đóng gói 35 tệp WAV để nhóm dùng chung và đo riêng hai mô hình trên CPU máy cá nhân.
- Ngày 30/12, đối chiếu 71 bản ghi DynamoDB với S3. Loại lượt Tiny chạy riêng cho `01.wav` để giữ 35 cặp. Chấm 70 bản chép lời TXT bằng [JiWER](../../eval/summarize_portal.py) và đối chiếu tên tệp SRT, JSON theo mã công việc.
- Ghép nhãn kịch bản theo tên WAV, lưu điểm riêng trên S3 để giữ nguyên dữ liệu gốc. Tạo [hai bảng ngoài](../../eval/athena_portal_setup.sql) và thực hiện [năm truy vấn Athena](../../eval/athena_portal.sql).
- Ngày 30–31/12, tổng hợp minh chứng, cập nhật báo cáo chung và chuẩn bị phần trình bày mã Portal, worker EC2 và kết quả AWS.

## 3. Kết quả thực nghiệm và triển khai

### Hai lô trên AWS ngày 30/12

Mỗi mô hình xử lý 623,38 giây âm thanh trên EC2 `t3.large`. WER và CER tính trên 30 tệp có lời. Cả hai mô hình đều không sinh văn bản trên 5 tệp không lời.

| Mô hình | Hoàn tất | WER | CER | RTF toàn lô | Xử lý (giây) | RAM đỉnh (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| Tiny | 35/35 | 69,79% | 42,83% | 0,1883 | 117,360 | 383,59 |
| Base | 35/35 | 48,14% | 26,00% | 0,3197 | 199,286 | 437,24 |

Base giảm 303 lỗi trên 1.400 đơn vị tham chiếu, tương đương **21,64 điểm phần trăm WER** trước khi làm tròn, và cần thêm **81,926 giây** xử lý. RTF toàn lô bằng tổng thời gian xử lý của worker chia cho thời lượng âm thanh của lô.

Cả năm truy vấn Athena đều hoàn tất. [Bảng theo mô hình](../evidence/week4/athena/02_models.csv) xác nhận ghép đủ 35 dòng mỗi lô. [Bảng theo kịch bản](../evidence/week4/athena/03_scenarios.csv) tách lời đọc, lời dài, tiếng ồn nền, thuật ngữ tiếng Anh và âm thanh không lời.

### Giám sát và chi phí

- Dashboard theo dõi API Gateway, Lambda, SQS và EC2. Hai cảnh báo DLQ và lỗi Lambda ở trạng thái `OK` khi chụp. Đoạn ghi hình CloudWatch cho thấy `CPUCreditBalance` là 2,1564 credit trong khoảng đang xem. Chưa xác định mức thấp nhất của cả hai lô.
- Ảnh Billing ngày 30/12 ghi nhận **0,02 USD** lũy kế tháng của tài khoản. Ngân sách Lab là 50 USD. Chi phí riêng của dự án và tổng cuối đợt chưa được xác nhận.

### Phạm vi kiểm chứng

[Số đo trên Windows](../evidence/week4/local/README.md) được lưu riêng vì cách tính thời gian khác với worker trên EC2. [Nhật ký Moto](../evidence/week4/offline/moto-results.txt) ghi nhận mô phỏng chống nhận việc trùng, thời hạn giữ việc 240 giây và chuyển tin lỗi sang DLQ sau ba lần nhận. Nhóm chưa xác nhận các tình huống này trên AWS hoặc kiểm tra từng mốc thời gian trong phụ đề SRT.

## 4. Sự cố và cách xử lý

| Sự cố | Cách xử lý |
|---|---|
| Portal báo lỗi CORS khi xin URL tải lên. API Gateway trả HTTP 403 dù OPTIONS thành công. | Thành phát hiện khóa Portal ở trạng thái `Inactive`, kích hoạt lại và kiểm tra liên kết Usage Plan với stage `dev`. Portal hoạt động trở lại. |
| Trang Bills báo thiếu quyền. | Nhóm lưu ảnh tổng quan Billing và ghi rõ thời điểm, phạm vi chi phí trong báo cáo. |
| Lab cũ bị vô hiệu hóa. Lỗi từ chối ghi DynamoDB tuần 3 có nhắc đến `voc-cancel-cred`. | Nhóm báo giảng viên và gửi yêu cầu hỗ trợ AWS Academy. Chưa xác định nguyên nhân Lab bị vô hiệu hóa. |

## 5. Minh chứng

- [Ảnh Portal lô Base](../evidence/week4/01_web_batch_portal.jpg), [đối chiếu 35 cặp](../evidence/week4/aws-portal/README.md) và [CSV tổng hợp](../../eval/results_summary.csv).
- [Kết quả SQL, ảnh và mã thực thi Athena](../evidence/week4/athena/README.md).
- [Dashboard](../evidence/week4/01c_cloudwatch_dashboard.jpg), [hai cảnh báo](../evidence/week4/01c_cloudwatch_alarms.jpg) và [tổng quan Billing](../evidence/week4/02_billing_or_budget.jpg).
- [Lịch sử cảnh báo DLQ](../evidence/week4/cloudwatch/01c_cloudwatch_dlq_alarm_history.png) và [lỗi Lambda](../evidence/week4/cloudwatch/01c_cloudwatch_lambda_alarm_history.png) được ghi nhận trước khi chạy hai lô.

## 6. Việc còn lại và chuẩn bị phản biện

- Hoàn tất phần quay của Vinh và ghép với hai đoạn của Thành theo [kịch bản 5 phút mỗi người](../week4-demo.md), tính cả chuyển cảnh.
- Lưu đầy đủ minh chứng, rà soát phạm vi xóa trước khi dọn tài nguyên và ghi nhận chi phí cuối đợt. Chưa có minh chứng dọn sạch hoặc tái triển khai.
- Bổ sung liên kết video, chốt báo cáo PDF và rà lại hồ sơ trước 23:59 ngày 01/01/2027. Chuẩn bị giải thích kiến trúc, mã nguồn và kết quả khi phản biện ngày 04/01 và bảo vệ ngày 12/01/2027.

## 7. Khai báo sử dụng AI

| Sinh viên | Công cụ và phần được hỗ trợ | Phần sinh viên thực hiện hoặc đối chiếu |
|---|---|---|
| Lê Tuấn Thành | Antigravity hỗ trợ sửa cấu hình hạ tầng, viết tập lệnh dọn dẹp, chẩn đoán lỗi 403 và soạn tài liệu. | Rà soát thay đổi mã, xử lý khóa API, thao tác trên Portal và chụp minh chứng AWS. |
| Dương Duy Vinh | ChatGPT/Codex hỗ trợ viết và thực thi mã đo trên máy, đọc DynamoDB và S3, chấm điểm, tạo bảng và truy vấn Athena, tổng hợp báo cáo, chuẩn bị video và đồng bộ Git. | Chọn hai lô có sẵn để so sánh, yêu cầu tách dữ liệu mô phỏng khỏi kết quả AWS, giữ ảnh gốc và che thông tin cá nhân trên bản sao, phân chia nội dung demo. |
