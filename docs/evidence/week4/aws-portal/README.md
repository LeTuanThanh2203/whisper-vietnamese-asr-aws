# Kết quả AWS qua Web Batch Portal · 30/12/2026

[Mở bảng trình bày ngoại tuyến](ket-qua.html) trong trình duyệt để xem biểu đồ và 35 cặp kết quả.

**70/70 công việc hoàn tất** trong hai lô cùng có `01.wav` đến `35.wav`. Mỗi cặp có cùng kích thước tệp và thời lượng khớp với [metadata](../../../../eval/dataset/metadata.csv). Chưa đối chiếu nội dung nhị phân của WAV trên S3. Thời điểm dưới đây là lúc tạo job đầu tiên đến khi job cuối hoàn tất, quy đổi sang giờ Việt Nam và bỏ phần lẻ giây.

| Mô hình | Mã lô | Khoảng thời gian | TXT / SRT / JSON |
|---|---|---|---|
| Tiny | `web-5bdb5fcf-e248-4103-a5c5-41ae75a8f262` | 12:04:27 – 12:07:20 | 35 / 35 / 35 |
| Base | `web-fa270d77-3b1c-4bdd-9fb7-3933e86fcf10` | 12:19:26 – 12:24:00 | 35 / 35 / 35 |

Nguồn gồm 71 dòng đã xuất từ bảng DynamoDB `TranscriptionJobs` và danh sách đối tượng S3 trong Lab tại `us-east-1`. Lô `web-3bced91d-e95c-4d7f-828f-9c8e73a91b04` chỉ có Tiny `01.wav` nên được loại để mỗi tệp có trọng số đúng. [Ảnh Portal của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/evidence/week4/01_web_batch_portal.jpg) khớp mã lô Base. Bản ghi job không xác định cá nhân đã nhấn gửi.

## Nguồn và cách tính

1. [results.jsonl](results.jsonl) lưu các trường cần thiết từ DynamoDB và nội dung đã tải từ `transcripts/<batchId>/<jobId>.txt`. SRT và `analytics-data/<jobId>.json` được đối chiếu theo tên đối tượng. Chưa đọc nội dung từng SRT hoặc JSON. Không có khóa truy cập trong dữ liệu tổng hợp.
2. [metrics.csv](metrics.csv) ghép tên WAV với nhóm trong metadata, giữ `portal_scenario=adhoc` của Portal. Cột `scenario` là nhãn phân tích trên máy. Văn bản chuẩn thuộc [bộ dữ liệu của dự án](../../../../eval/dataset/ground_truth/). Nguồn có lời là Google FLEURS tiếng Việt, CC BY 4.0. Văn bản nhận dạng là đầu ra Whisper.
3. [Công cụ tổng hợp](../../../../eval/summarize_portal.py) dùng JiWER 4.0.0 sau chuẩn hóa NFC, chữ thường, thay dấu câu bằng khoảng trắng và gộp khoảng trắng. WER và CER là tổng số lỗi chia tổng độ dài tham chiếu trên 30 mẫu có lời. Năm tệp không lời mỗi lô được tính riêng. Các cột lỗi ở nhóm này bằng 0 để loại khỏi tổng, tỷ lệ để trống.
4. [Bảng tổng hợp](results_summary.csv) trùng với [bảng dùng cho báo cáo](../../../../eval/results_summary.csv). [Bảng theo kịch bản](scenarios.csv) tách năm nhóm. RTF toàn tập dùng tỷ số hai tổng. RAM là giá trị RSS lớn nhất worker ghi nhận, đơn vị MiB.
5. [Năm truy vấn Athena](../../../../eval/athena_portal.sql) đã hoàn tất ngày 30/12. [Năm CSV và mã thực thi](../athena/README.md) ghi kết quả của hai lô. Số lỗi và nhãn được tải lên tiền tố S3 riêng rồi ghép với dữ liệu vận hành, giữ nguyên JSON gốc và không chạy lại nhận dạng.
