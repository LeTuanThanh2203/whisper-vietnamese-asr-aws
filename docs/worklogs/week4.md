# Worklog tuần 4 — Whisper ASR tiếng Việt

**26/12/2026 – 01/01/2027**

Học phần Điện toán đám mây, nhóm Dương Duy Vinh (24110148) và Lê Tuấn Thành (24110128). Nhật ký đang cập nhật theo giờ Việt Nam.

## 1. Kết quả và giới hạn

Nhóm đã tích hợp mã tuần 3 vào `main`. Mục tiêu tuần này là hoàn thiện so sánh Tiny và Base, đối chiếu số liệu, chuẩn bị báo cáo và video. Phần chạy trên máy cá nhân được ghi riêng để không nhầm với thử nghiệm tích hợp trên AWS.

## 2. Nhật ký theo minh chứng

| Ngày | Phụ trách | Việc đã làm | Minh chứng |
|---|---|---|---|
| 29/12 | Vinh | Gửi yêu cầu hỗ trợ về tình trạng Learner Lab bị vô hiệu hóa. Trang tiếp nhận cho biết nhân viên sẽ liên hệ qua email. Chưa xác nhận khôi phục. | Xác nhận của AWS Support lưu riêng, không đăng dữ liệu tài khoản. |
| 29/12 | Thành | Bỏ luật SSH mở rộng, bổ sung kiểm tra lỗi triển khai, ngừng in giá trị API key và điều chỉnh tiêu chí kiểm thử 429. | [PR #11](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/11) |
| 29/12 | Vinh | Chốt [worklog tuần 3](week3.md), đồng bộ phần Thành, kiểm tra 9 bài Python, Portal với API mô phỏng và dữ liệu WAV. Đưa mã Portal, benchmark và SQL lên main lúc 21:14. | [PR #9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9), [bản tích hợp](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1a88a470077aa2af3b94bf264ee95016db1697e1) |
| 29/12 | Vinh | Khôi phục môi trường chạy riêng, kiểm tra 35 WAV, đo Tiny và Base trên CPU, đối chiếu số lỗi, thời gian và RAM. | [Mã đo](../../eval/benchmark_week4_local.py), [bốn bài kiểm thử](../../tests/test_week4_local.py), [dữ liệu và cách chạy](../evidence/week4/local/README.md) |
| 29/12 | Vinh | Soạn phần báo cáo được phân công, biểu đồ, kịch bản demo 8 phút 45 giây và câu hỏi phản biện. | [Bản thảo](../week4-report-vinh.md), [demo và hỏi đáp](../week4-demo.md) |

### Kết quả cục bộ ngày 29/12

Sau khi bổ sung phần đo tuần 4, cả 16 kiểm thử Python đều đạt trên máy. Bộ thử gồm 2 bài chấm điểm tuần 2, 1 bài mô phỏng đánh thức máy, 6 bài benchmark tuần 3, 4 bài cho phép đo cục bộ tuần 4 và 3 bài kiểm tra worker. Con số này không bao gồm các bài gọi dịch vụ AWS.

| Mô hình | Lượt | WER | CER | RTF toàn tập | Xử lý (giây) | RAM đỉnh (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| Tiny | 35 | 68,93% | 42,11% | 0,0709 | 44,22 | 293,85 |
| Base | 35 | 50,07% | 27,51% | 0,0850 | 52,98 | 326,83 |

Mỗi mô hình xử lý 623,38 giây âm thanh. WER và CER tính trên 30 tệp có lời. Cả hai đều không sinh chữ ở 5 tệp không lời. Base giảm 18,86 điểm phần trăm WER nhưng mất thêm 8,77 giây, tính trên số liệu chưa làm tròn. Đây là phép đo trên Windows với hai luồng CPU, chưa có phép đo tương ứng trên EC2 cho toàn bộ mẫu.

## 3. Giờ công

| Thành viên | Tuần 1 | Tuần 2 | Tuần 3 | Lũy kế đến 25/12 | Tuần 4 |
|---|---:|---:|---:|---:|---|
| Dương Duy Vinh | 6 | 13 | 9 | 28 giờ | Chờ Vinh xác nhận |
| Lê Tuấn Thành | 8 | 8 | 9 | 25 giờ | Chờ Thành xác nhận |

Nguồn đối chiếu gồm [tuần 1](week1.md), [tuần 2](week2.md) và [tuần 3](week3.md). Mỗi thành viên tự ghi thời gian thực tế. Không tính lại giờ viết mã tuần 3 hoặc coi thời gian máy chạy tự động là toàn bộ giờ làm việc.

## 4. Việc chờ xác minh

- [ ] Vinh kiểm tra kết quả trên một lô thật từ Portal, xác nhận TXT/SRT và trạng thái cuối của từng job.
- [ ] Khi có môi trường được phép sử dụng, Vinh chạy Tiny/Base trên EC2, đối chiếu dữ liệu S3 và xuất 5 truy vấn Athena đúng mã lần đo.
- [ ] Thành xác minh Idempotency, DLQ, Dashboard và hai alarm. Ghi riêng các trường hợp bị chặn quyền hoặc chưa thực hiện.
- [ ] Nhóm lưu minh chứng chi phí, hoàn thành video và sao lưu kết quả trước khi xem xét dọn tài nguyên thuộc nhóm.
- [ ] Hai thành viên xác nhận giờ thực tế và khai báo AI, rà soát PDF, video, liên kết Git và trạng thái nộp bài.

## 5. Sử dụng AI

Vinh yêu cầu ChatGPT/Codex rà soát mã và kết quả tuần trước, đồng bộ PR #9, tạo nhánh tuần 4, thực hiện phần không cần AWS và soạn nhật ký. Công cụ hỗ trợ lập trình, chạy kiểm thử trên máy và soạn tài liệu. Vinh cần tự đối chiếu kết quả, xác nhận phần đóng góp và quyết định nội dung đưa vào bản nộp. Phần sử dụng AI tuần 4 của Thành chờ Thành xác nhận.
