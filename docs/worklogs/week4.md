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
| 30/12 | Thành | Ghi nhận lỗi 403 do khóa Portal bị vô hiệu, xử lý cấu hình, lưu ảnh lô Base, Dashboard, hai alarm và Billing. Đã viết công cụ dọn dẹp, chưa xác nhận dọn tài nguyên. | [Worklog của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/worklogs/week4.md), [PR #12](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/12) |
| 30/12 | Nhóm | Lưu kết quả mô phỏng Moto cho nhận job có điều kiện, lease 240 giây và chuyển thư lỗi sang DLQ sau ba lần nhận. | [Nhật ký mô phỏng có sẵn](../evidence/week4/offline/moto-results.txt), chưa xác nhận trên AWS thật. |
| 30/12 | Vinh | Đối chiếu DynamoDB với các tên đối tượng TXT, SRT, JSON trên S3. Tổng hợp 70 bản TXT đã lưu theo hai lô Portal. Bổ sung báo cáo, năm câu SQL và kịch bản quay. | [Hồ sơ AWS](../evidence/week4/aws-portal/), [CSV](../../eval/results_summary.csv), [SQL Portal](../../eval/athena_portal.sql) |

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

## 3. Giờ công

| Thành viên | Tuần 1 | Tuần 2 | Tuần 3 | Lũy kế đến 25/12 | Tuần 4 |
|---|---:|---:|---:|---:|---|
| Dương Duy Vinh | 6 | 13 | 9 | 28 giờ | Chờ Vinh xác nhận |
| Lê Tuấn Thành | 8 | 8 | 9 | 25 giờ | Khoảng 6,5 giờ theo nhật ký 30/12, chờ chốt |

Nguồn đối chiếu gồm [tuần 1](week1.md), [tuần 2](week2.md) và [tuần 3](week3.md). Mỗi thành viên tự ghi thời gian thực tế. Không tính lại giờ viết mã tuần 3 hoặc coi thời gian máy chạy tự động là toàn bộ giờ làm việc.

## 4. Việc chờ xác minh

- [x] Hai lô AWS đủ 35 cặp, có đủ tên đối tượng TXT/SRT/JSON và nội dung TXT. Đã xuất CSV tổng hợp, từng tệp và từng kịch bản.
- [x] Thành đã lưu ảnh Dashboard, hai alarm và Billing. Mức 0,02 USD trên Billing là số lũy kế tháng tại thời điểm chụp.
- [x] Đã lưu [5 CSV Athena và mã thực thi](../evidence/week4/athena/README.md). Ảnh lịch sử, bảng so sánh và bảng theo kịch bản lưu riêng ngoài Git để bảo vệ thông tin tài khoản.
- [ ] Chưa xác minh chi tiết mốc thời gian SRT tuần 4, CPUCreditBalance thấp nhất, Idempotency và DLQ trên AWS thật.
- [ ] Nhóm hoàn thành video, sao lưu trước khi dọn tài nguyên và lưu minh chứng dọn dẹp.
- [ ] Hai thành viên xác nhận giờ thực tế và khai báo AI, rà soát PDF, video, liên kết Git và trạng thái nộp bài.

## 5. Sử dụng AI

Vinh dùng ChatGPT/Codex để rà soát tuần trước, đồng bộ PR #9, tạo nhánh, hỗ trợ lập trình và kiểm thử cục bộ ngày 29/12. Ngày 30/12 công cụ hỗ trợ đọc kết quả AWS, chấm bản chép lời, thiết lập Athena, thực hiện SQL và lưu minh chứng. Vinh cần xác nhận giờ thực tế, đóng góp và nội dung trước khi nộp.

Theo nhật ký của Thành, Antigravity hỗ trợ thay đổi bảo mật, công cụ dọn dẹp, chẩn đoán lỗi 403, khung báo cáo và kịch bản. Thành ghi nhận đã rà soát thay đổi, xử lý cấu hình Portal và lưu các ảnh minh chứng AWS.
