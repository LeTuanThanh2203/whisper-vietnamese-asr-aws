# Kịch bản demo và câu hỏi phản biện

**Thời lượng dự kiến 10 phút, mỗi người 5 phút.** Thành mở đầu và kết thúc. Vinh trình bày mã nguồn và kết quả AWS ở giữa. Các mốc đã tính cả thời gian chuyển cảnh.

## Chuẩn bị trước khi quay

- Mở [sơ đồ](architecture/), [ảnh Portal của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/evidence/week4/01_web_batch_portal.jpg), [bảng trên máy](evidence/week4/aws-portal/ket-qua.html), [báo cáo mục 5.1](week4-report-vinh.md) và [kết quả Athena](evidence/week4/athena/README.md). Mở sẵn [ảnh so sánh hai mô hình](evidence/week4/athena/02_models.png) và [ảnh năm kịch bản](evidence/week4/athena/03_scenarios.png).
- Dùng ảnh và bảng đã lưu. Ghi chú trên màn hình “AWS · kết quả lưu ngày 30/12/2026”. Phóng to vùng dữ liệu, che mã tài khoản, email, khóa, thanh địa chỉ và các tab cá nhân.
- Giữ riêng [số đo Windows](evidence/week4/local/summary.csv) và [mô phỏng Moto](evidence/week4/offline/moto-results.txt). Không cần mở Lab, gửi tệp, gọi API hoặc chạy truy vấn trong lúc quay.

## Trình tự và lời dẫn gợi ý

| Mốc trong video chung | Người nói | Nội dung |
|---|---|---|
| 00:00–03:24,53 | Thành | Giới thiệu mục tiêu, sơ đồ kiến trúc, CloudFormation, S3, SQS, DynamoDB, Lambda, API Gateway và EC2. |
| 03:24,53–08:24,53 | Vinh | Theo dõi `03.wav` từ Portal qua mã xử lý đến đầu ra S3. Dùng Athena đối chiếu hai lô và giải thích cách chọn mô hình. |
| 08:24,53–10:00 | Thành | Trình bày CloudWatch, cảnh báo, cơ chế tự dừng và kết luận. |

### Năm phút của Vinh

Mốc bên dưới tính từ lúc Vinh nhận lời. Khi hiển thị ảnh hoặc bảng đã lưu, giới thiệu đó là kết quả ngày 30/12/2026. Các số dòng tham chiếu bản `f413264`.

| Mốc riêng | Màn hình | Lời dẫn |
|---|---|---|
| 00:00–00:25 | [Web Portal](evidence/week4/01_web_batch_portal.jpg) | “Lô Base đã hoàn tất 35 tệp. Tệp 03.wav dài 10,02 giây và mất khoảng 3,88 giây xử lý. Nếu chọn Tiny thì tốc độ và chất lượng thay đổi thế nào?” |
| 00:25–01:00 | [app.js, dòng 290–334](../frontend/app.js#L290-L334) | Chỉ vào `/presign`, `PUT`, `Math.min(4,items.length)` và `/batch`. “Portal xin URL tạm, tải trực tiếp tối đa bốn tệp song song lên S3 rồi gửi danh sách tệp đã tải thành công cho Lambda.” |
| 01:00–01:40 | [Nạp mô hình và phiên âm](../worker/worker.py#L39-L74) | “Worker trên EC2 nạp Tiny hoặc Base từ máy, dùng CPU với hai luồng và int8. FFmpeg chuyển âm thanh về một kênh, 16 kHz. Whisper nhận dạng tiếng Việt và lọc các đoạn không có giọng nói.” |
| 01:40–02:15 | [Ghi kết quả lên S3](../worker/worker.py#L195-L217) và [bản ghi đã lưu](evidence/week4/aws-portal/results.jsonl#L38) | Đối chiếu mã công việc của Base ở dòng 38. “S3 lưu TXT và SRT theo mã lô, mã công việc. JSON chứa thời gian xử lý và trạng thái. Nhóm chấm điểm sau, khi có lời chuẩn.” |
| 02:15–02:45 | [Bảng 35 cặp](evidence/week4/aws-portal/ket-qua.html) và [lời chuẩn](../eval/dataset/ground_truth/03.txt) | Mở mục “Đối chiếu từng tệp”, tìm 03.wav. “Tiny mất 1,41 giây, nhận nhầm ‘tấn công’ thành ‘tất cả’. Base nhận đúng cụm này. Trên cả câu, WER giảm từ 44% xuống 16%.” |
| 02:45–03:20 | [Chấm điểm](../eval/summarize_portal.py#L97-L103) và [tổng hợp](../eval/summarize_portal.py#L51-L63) | “JiWER so sánh lời chuẩn và đầu ra sau chuẩn hóa. WER và CER tính trên 30 mẫu có lời. Với năm tệp không lời, cả hai mô hình đều không sinh chữ.” |
| 03:20–03:55 | [Câu SQL số 2](../eval/athena_portal.sql#L16-L31) | “Có 71 bản ghi vì một lượt Tiny chạy riêng. Nhóm chọn hai lô đủ 35 tệp, rồi ghép số lỗi với dữ liệu vận hành theo mã công việc, mã lô, tên tệp và mô hình.” |
| 03:55–04:30 | [Lịch sử Athena](evidence/week4/athena/00_history.png) và [bảng so sánh](evidence/week4/athena/02_models.png) | Chỉ vào `matched` và `speech_files`. “Mỗi mô hình ghép đủ 35 dòng, 30 dòng có lời. Tiny mắc 977 lỗi, Base mắc 674 lỗi trên 1.400 đơn vị. WER lần lượt là 69,79% và 48,14%.” |
| 04:30–05:00 | [Thời gian xử lý và RTF](../eval/results_summary.csv) | “Với 623,38 giây âm thanh, Tiny mất khoảng 117 giây, Base mất 199 giây. Tiny phù hợp khi cần bản nháp nhanh. Base ít lỗi hơn nhưng vẫn cần nghe lại. Em xin chuyển lời cho Thành trình bày phần giám sát.” |

**Lưu ý khi thuyết trình.** Mức giảm 21,64 điểm phần trăm WER được tính từ 303 lỗi trên 1.400 đơn vị trước khi làm tròn. Trạng thái hoàn tất phản ánh tiến độ xử lý. Mức 0,02 USD trong ảnh Billing là chi phí lũy kế tháng tại thời điểm chụp, chưa phải chi phí cuối kỳ.

Nếu cắt cảnh chờ, giữ dấu thời gian và ghi rõ khoảng thời gian đã lược. Kiểm tra link video bằng cửa sổ chưa đăng nhập. Lưu số liệu và video trước khi nhóm xem xét dọn tài nguyên.

## Câu hỏi phản biện cho Vinh

**Vì sao WER Base vượt 100% ở 29.wav trên AWS?** Bản chuẩn có 70 đơn vị. Tổng số thay thế, xóa và chèn là 71, nên WER bằng 101,43%. Lỗi chèn có thể làm tổng số lỗi vượt độ dài tham chiếu.

1. **Vì sao có 70 lượt nhưng chỉ có 35 mẫu?** Hai mô hình chạy cùng 35 đầu vào để so sánh theo cặp. Mỗi mô hình có năm nhóm. Chỉ 30 mẫu mỗi mô hình có lời tham chiếu.
2. **Một “từ” tiếng Việt được đếm thế nào?** Sau khi chuẩn hóa Unicode NFC, chữ thường và dấu câu, jiwer tách theo khoảng trắng. Cụm nhiều âm tiết có thể thành nhiều đơn vị. Phải dùng cùng quy tắc cho cả hai mô hình.
3. **Athena tính WER thế nào?** JiWER đếm lỗi trên bản chép lời so với lời chuẩn. Athena ghép số lỗi với JSON gốc theo mã job, mã lô, tên tệp và mô hình. Sau đó lấy tổng lỗi chia tổng độ dài tham chiếu. Truy vấn này dùng lô `web-…` từ Portal, trong khi SQL gốc lọc `w3-…`.
4. **RTF nhỏ hơn 1 có đảm bảo người dùng nhận kết quả ngay?** Không. RTF cục bộ không tính tải lên, khởi động EC2, hàng đợi và truyền kết quả. Cần đo thêm thời gian từ lúc gửi đến khi hoàn tất.
5. **Vì sao không tính WER trên tệp không lời?** Mẫu tham chiếu có độ dài bằng 0. Nhóm đếm số lần sinh văn bản sau chuẩn hóa. Im lặng và âm đơn không đại diện cho mọi loại tiếng ồn.
6. **Worker gặp sự cố giữa chừng thì sao?** Khi lease hết hạn và thông điệp hiện lại, worker khác có thể nhận việc nếu điều kiện khớp. Worker cũ phải còn quyền khi cập nhật kết quả. Đây là thiết kế cần kiểm thử trong tình huống lỗi.
7. **Nhóm có chứng minh được nguyên nhân Lab bị khóa không?** Chưa. Ảnh cho thấy lệnh ghi bị từ chối và Lab báo vô hiệu hóa. Muốn kết luận cần thông tin quản trị của Lab.
8. **Cải thiện nghiên cứu tiếp theo thế nào?** Lặp phép đo trên cùng máy, đổi thứ tự mô hình, ghi độ trễ từ đầu đến cuối và mở rộng mẫu theo vùng giọng được gắn nhãn. Không suy đoán vùng giọng từ tên tệp.
