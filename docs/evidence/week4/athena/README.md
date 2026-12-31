# Phân tích kết quả Whisper bằng Amazon Athena

Ngày 30/12/2026, cả năm truy vấn hoàn tất trên Athena engine v3, vùng `us-east-1`, workgroup `primary`, nguồn `AwsDataCatalog`. Các CSV dưới đây được tải từ Athena và đổi tên theo nội dung. [Lịch sử thực thi](executions.csv) liên kết từng tệp với mã truy vấn, giờ Việt Nam và dung lượng quét.

| Báo cáo | Kết quả chính | Bắt đầu (UTC+7) |
|---|---|---|
| [01 · Khối lượng](01_volume.csv) | 70 job riêng biệt, 35 tên WAV, 2 lô, 316,646 giây xử lý | 19:32:24 |
| [02 · Mô hình](02_models.csv) | 35/35 dòng ghép được ở mỗi mô hình, 30 mẫu có lời mỗi lô | 19:35:09 |
| [03 · Kịch bản](03_scenarios.csv) | 10 dòng cho 5 kịch bản, mỗi mô hình có 5 tệp không lời | 19:35:46 |
| [04 · Trạng thái](04_status.csv) | 35 job COMPLETED mỗi mô hình trên 35 lượt dự kiến | 19:36:05 |
| [05 · Định dạng](05_formats.csv) | Chỉ có WAV, độ dài 5 đến 41,46 giây, RTF trung bình 0,264869 | 19:36:26 |

## So sánh trên cùng danh sách đầu vào

| Mô hình | WER | CER | Xử lý (giây) | RTF toàn tập | RAM đỉnh (MiB) | Tệp không lời sinh chữ |
|---|---:|---:|---:|---:|---:|---:|
| Tiny | 69,79% | 42,83% | 117,360 | 0,188264 | 383,59 | 0/5 |
| Base | 48,14% | 26,00% | 199,286 | 0,319686 | 437,24 | 0/5 |

Nguồn đối chiếu là [bảng tổng hợp từ bản chép lời](../../../../eval/results_summary.csv). Cột WER và CER trong CSV Athena dùng đơn vị phần trăm, trong bảng trên máy dùng tỷ lệ từ 0 đến 1 cho hai kết quả toàn tập. Từ 977 và 674 lỗi trên 1.400 đơn vị, mức giảm WER trước khi làm tròn là 21,64 điểm phần trăm. Base cần thêm 81,926 giây.

## Cách ghép dữ liệu

- Bảng `whisper_asr_db.asr_jobs_analytics` đọc 71 JSON gốc trong `analytics-data/`. [Năm truy vấn](../../../../eval/athena_portal.sql) chọn hai mã lô [Portal](../aws-portal/README.md) và đúng mô hình, loại lô Tiny riêng có một tệp. Mỗi tệp được xử lý hai lần nên 1.246,76 giây đầu vào tương ứng với 623,38 giây âm thanh riêng biệt.
- Bảng `whisper_asr_db.portal_scores_20261230` đọc [scores.json](portal-scores-20261230/scores.json), một đối tượng JSON mỗi dòng. Tệp này lấy nhãn kịch bản và số lỗi từ [metrics.csv](../aws-portal/metrics.csv), không chứa âm thanh hay bản chép lời. Các cột `nw`, `ew`, `nc`, `ec` lần lượt là số đơn vị tham chiếu, lỗi từ, số ký tự tham chiếu và lỗi ký tự. Giữ nguyên nhãn `adhoc` của Portal trong JSON gốc.
- Truy vấn 2 và 3 ghép theo mã job, mã lô, tên WAV và mô hình. Với mỗi mô hình, `jobs = files = matched = 35`. WER và CER dùng tổng số lỗi chia tổng số đơn vị tham chiếu. Nhóm không lời có mẫu số bằng 0 nên hai tỷ lệ để trống. Cột `false_positives` chỉ có nghĩa với tệp không lời.
- RTF toàn tập là tổng thời gian xử lý chia tổng thời lượng. Truy vấn 5 lấy trung bình RTF từng lượt. JSON được tạo khi có đầu ra, vì vậy cần kết hợp với bản ghi DynamoDB đã lưu để xác định trạng thái của hai lô. Kết quả không đại diện cho tỷ lệ thành công của mọi yêu cầu gửi tới hệ thống.

## Minh chứng trên AWS Console

| Ảnh chụp | Nội dung đối chiếu |
|---|---|
| [Lịch sử Athena](00_history.png) | 8 lần thực thi đã hoàn tất, gồm 3 lệnh tạo cơ sở dữ liệu và bảng cùng 5 truy vấn báo cáo. [CSV lịch sử](00_history.csv) chứa thời điểm, mã thực thi và câu SQL. |
| [So sánh Tiny và Base](02_models.png) | Hai dòng kết quả đều có 35 tệp ghép được và 30 tệp có lời. Xem [CSV mô hình](02_models.csv). |
| [Năm kịch bản](03_scenarios.png) | 10 dòng cho 5 kịch bản và 2 mô hình. Hai dòng không lời có WER và CER để trống. Xem [CSV kịch bản](03_scenarios.csv). |

Các bản sao trên Git đã bỏ thanh trình duyệt và che vùng tài khoản. Nhóm giữ ảnh gốc để đối chiếu khi nộp bài. Trong CSV lịch sử, tên bucket được thay bằng `<bucket>`.

## Tra cứu

[Khai báo database và hai bảng](../../../../eval/athena_portal_setup.sql) đã thay tên bucket bằng `<bucket>`. Đầu ra được lưu riêng tại `athena-results/portal-20261230/Unsaved/2026/12/30/` với tên `<execution_id>.csv`. Có thể đối chiếu các bản lưu trên máy khi Lab đã đóng. Ảnh gốc có thông tin tài khoản được lưu riêng ngoài Git.
