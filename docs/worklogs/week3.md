# Worklog tuần 3 · 19/12/2026 – 25/12/2026

**Vietnamese Speech Recognition with Self-Hosted Whisper**<br>
Điện toán đám mây · Đợt 2 · Học kỳ I năm học 2026–2027<br>
Giảng viên hướng dẫn · TS. Huỳnh Xuân Phụng<br>
AWS Academy Learner Lab · us-east-1 · [Mã nguồn ngày 25/12 · 8685941](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/tree/8685941356f0a10784e233118f40a62bf72f3408)

Trên AWS, API Gateway đã giới hạn 24 trong 60 yêu cầu thử nghiệm. Trên máy cá nhân, bài thử Chrome và 6 bài thử Python đều đạt. Do không đăng nhập được vào AWS Academy Learner Lab, Vinh phải lùi việc kiểm thử web trên AWS, chạy hai mô hình trên EC2 và truy vấn Athena sang tuần 4.

## 1. Mục tiêu tuần

Tuần này, hai thành viên tập trung vào việc gửi nhiều tệp âm thanh từ trình duyệt, so sánh Whisper Tiny và Base trên 35 mẫu và kiểm tra cách hệ thống xử lý yêu cầu dồn dập, tác vụ trùng và tệp lỗi.

## 2. Phân công và nhật ký thực hiện

| Thành viên | MSSV | Phần việc | Giờ | Pull request đến hết ngày 25/12 |
| --- | --- | --- | --- | --- |
| Dương Duy Vinh | 24110148 | Trưởng nhóm, phụ trách web, đánh giá mô hình và SQL. | 9 | [#9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/9) · nháp |
| Lê Tuấn Thành | 24110128 | Kiểm thử trên AWS và cấu hình CloudWatch. | 9 | [#10](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/pull/10) · đã gộp |

Tổng thời gian là **18 giờ công**, mỗi thành viên 9 giờ. Các mốc dưới đây là thời điểm ghi nhận commit theo giờ Việt Nam (UTC+7).

| Ngày, giờ | Người làm | Thao tác và kết quả | Commit |
| --- | --- | --- | --- |
| 23/12 00:04 | Thành | Viết ba bài thử cho API Gateway, DynamoDB và hàng đợi lỗi SQS. | [1bf5517](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/1bf5517817bdc7966603019cef0c3de2a5744093) |
| 24/12 02:18 | Thành | Thêm bốn biểu đồ và hai cảnh báo CloudWatch vào mẫu CloudFormation. | [0972a3e](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/0972a3e3e90d0432bcee4a6b66d1367d166f46b0) |
| 24/12 22:37 | Vinh | Xây dựng giao diện gửi nhiều tệp, xem tiến độ, tìm kiếm và tải TXT/SRT. Viết bài thử trên Chrome. | [73eb0e6](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/73eb0e67c26707e198acf749cb10ce0ce2b6ffcb) |
| 24/12 22:41 | Vinh | Chia lô cho Tiny và Base, viết mã tính WER/CER, xuất CSV và kiểm thử năm truy vấn SQL. | [6d1a958](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/6d1a958a4826db3e1369611e5b33d680803afef2) |
| 24/12 22:44 | Vinh | Ghi lại cách chạy web, cách đối chiếu dữ liệu và các bước cần thực hiện khi có Lab. | [913171d](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/913171d0e1773097d20dd0af55ec7f81cfda4aa9) |
| 25/12 14:04 | Thành | Lưu ảnh kết quả kiểm tra giới hạn tốc độ trên API Gateway. | [7b798d9](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/7b798d9cf77b694d1b69b8dc098486c686a76372) |
| 25/12 22:20 | Thành | Cập nhật nhật ký khi phiên Lab từ chối thao tác ghi vào DynamoDB. | [62d34a7](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/62d34a7236ba115c63d64d7a26f4e65cd599ac96) |
| 25/12 22:21 | Thành | Bổ sung ảnh lỗi PutItem trong CloudShell. | [98b33fe](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/98b33fe207f87739699240d4cf331706dc8a82ad) |
| 25/12 22:23 | Thành | Gộp PR #10 từ nhánh Thanh vào main. | [f3b85d8](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/f3b85d83dfef9e335cedced4744870e5cb10e854) |
| 25/12 22:26 | Thành | Đồng bộ main vào nhánh feat/w3-ui-athena-24110148 của Vinh. | [8685941](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/commit/8685941356f0a10784e233118f40a62bf72f3408) |

## 3. Kết quả kiểm thử

| Hạng mục | Môi trường | Kết quả và phạm vi kiểm chứng |
| --- | --- | --- |
| API Gateway | AWS Learner Lab | Tại stage dev, 40 luồng gửi 60 yêu cầu GET /jobs. API trả HTTP 200 cho 36 yêu cầu và HTTP 429 cho 24 yêu cầu (40%). Mức cấu hình là 10 yêu cầu/giây, cho phép tối đa 20 yêu cầu trong một đợt tăng đột biến. |
| Giao diện web | Chrome, API mô phỏng | Lô 6 tệp hiển thị đúng 5 tệp hoàn tất và 1 tệp lỗi theo kịch bản. Web tải tối đa 4 tệp đồng thời, thử lại khi gặp 429/503 và dừng theo dõi khi lô kết thúc. Đã thử tìm kiếm, tải TXT/SRT và mở lại lịch sử. |
| Tiny và Base | Python trên máy | Cả 6 bài thử đều đạt. Kết quả tính lại tỷ lệ lỗi từ (WER) và ký tự (CER) khớp với 10 kết quả EC2 tuần 2 đến 6 chữ số thập phân. Chưa có số đo EC2 mới cho đủ 35 mẫu. |
| Truy vấn SQL | SQLite trên máy | Đã thử 5 câu SELECT theo mã lần đo để kiểm tra khối lượng, mô hình, kịch bản, trạng thái và định dạng tệp. Chưa chạy trên Athena với dữ liệu S3. |
| CloudWatch | Mẫu CloudFormation | Đã khai báo 4 biểu đồ cho API Gateway, Lambda, SQS và EC2, gồm CPUCreditBalance. Chưa xác nhận số liệu thật và trạng thái OK của hai cảnh báo về DLQ và lỗi Lambda. |

### Bộ mẫu dùng để so sánh Tiny và Base

| Kịch bản | Số tệp | Thời lượng (giây) | Lượt mô phỏng |
| --- | --- | --- | --- |
| Giọng đọc | 10 | 125,76 | 20 |
| Đoạn nói dài | 8 | 274,62 | 16 |
| Có tiếng ồn nền | 6 | 85,26 | 12 |
| Có từ tiếng Anh | 6 | 112,74 | 12 |
| Không có lời nói | 5 | 25,00 | 10 |
| Tổng | 35 | 623,38 | 70 |

Mỗi mô hình có 5 lô, mỗi lô tương ứng một kịch bản. Cả 70 lượt đã được mô phỏng trên máy. Với 5 tệp không lời, chương trình để WER và CER ở NULL và đếm riêng số tệp phát sinh lời nhận dạng sai.

## 4. Sự cố và cách xử lý

| Hạng mục | Diễn biến và kết quả |
| --- | --- |
| AWS Academy Learner Lab | Trong tuần 3, Vinh không đăng nhập được vào AWS Academy Learner Lab nên phần kiểm thử trên AWS bị chậm tiến độ. Vinh tiếp tục kiểm thử trên máy cá nhân và chuyển các việc còn lại sang tuần 4. |
| Kiểm thử trình duyệt | Khi Playwright chặn yêu cầu mạng, máy chủ thử nghiệm không nhận được OPTIONS. Vinh chuyển sang hai máy chủ cục bộ khác cổng. Chrome đã gửi OPTIONS trước GET, PUT và POST. |
| DynamoDB | Ngày 25/12, PutItem trên bảng TranscriptionJobs bị từ chối với lỗi AccessDeniedException. CloudShell nêu chính sách voc-cancel-cred. Thành lưu ảnh và báo giảng viên. Bài thử dừng trước khi tạo được dữ liệu để kiểm tra xử lý trùng. |
| Hàng đợi lỗi SQS | Chưa có minh chứng thông điệp lỗi chuyển sang asr-jobs-dlq sau ba lần nhận. Ảnh lỗi DynamoDB chỉ xác nhận sự cố quyền ghi. |

## 5. Kế hoạch tuần 4 (26/12/2026 – 01/01/2027)

| Phụ trách | Việc cần hoàn thành |
| --- | --- |
| Vinh | Khi đăng nhập lại được, Vinh sẽ ưu tiên làm bù phần việc tuần 3 gồm kiểm thử một lô từ web đến AWS, chạy 35 mẫu cho mỗi mô hình trên EC2, đối chiếu CSV với S3 và xuất kết quả 5 truy vấn Athena. |
| Thành | Kiểm tra quyền ghi khi có phiên Lab hợp lệ, chạy lại bài thử chống trùng và thử tệp lỗi. Ghi nhận số liệu CloudWatch và trạng thái của cả hai cảnh báo. |
| Cả hai | Đối chiếu số liệu, cập nhật README, tổng hợp chi phí, chuẩn bị video và báo cáo cuối kỳ. Kiểm tra các tài nguyên cần dừng sau khi thử nghiệm. |

## 6. Mã nguồn và minh chứng

| Nội dung | Tài liệu đối chiếu |
| --- | --- |
| Giao diện | [Trang web](../../frontend/index.html) · [Kiểm thử Chrome](../../tests/portal.cjs) · [Hướng dẫn chạy](../week3-portal.md) |
| Đánh giá | [Danh sách 35 mẫu](../../eval/dataset/metadata.csv) · [Chạy theo lô](../../eval/benchmark_aws_batch.py) · [6 bài thử Python](../../tests/test_week3_benchmark.py) · [SQL](../../eval/athena_queries.sql) |
| Kiểm thử AWS | [Giới hạn tốc độ](../../tests/test_throttling.py) · [Chống trùng](../../tests/test_idempotency.py) · [Tệp lỗi](../../tests/test_dlq_corrupt.py) · [CloudWatch](../../infra/template.yaml) |
| Ảnh trên AWS | [Kết quả HTTP 429](../evidence/week3/02_throttling_429.jpg) · [Lỗi quyền ghi DynamoDB](../evidence/week3/03_idempotency_and_dlq_.jpg) |

Gói BC_Tuan3_MinhChung_24110148_24110128.zip gồm báo cáo PDF, ảnh giao diện, ảnh AWS, nhật ký kiểm thử và lịch sử 10 commit.

## 7. Khai báo sử dụng AI

| Thành viên | Công cụ và phần hỗ trợ | Phần sinh viên thực hiện |
| --- | --- | --- |
| Dương Duy Vinh | ChatGPT/Codex hỗ trợ viết giao diện, mã đánh giá, SQL, kiểm thử cục bộ và tổng hợp worklog. | Xác định phạm vi khi chưa có Lab, xem giao diện, cung cấp tình trạng phiên Lab và xác nhận giờ công. |
| Lê Tuấn Thành | Antigravity hỗ trợ soạn ba bài thử AWS, cấu hình CloudWatch và nhật ký. | Rà soát cấu hình, tổng hợp ảnh CloudShell và API Gateway, ghi nhận sự cố và cập nhật mã trên GitHub. |
