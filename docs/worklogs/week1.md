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
