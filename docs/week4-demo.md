# Kịch bản demo và câu hỏi phản biện

**Mục tiêu 8 phút 45 giây**. Vinh trình bày giao diện và đánh giá mô hình. Thành trình bày hạ tầng, giám sát và chi phí. Giữ 75 giây dự phòng trong giới hạn 10 phút.

## Chuẩn bị trước khi quay

- Mở [sơ đồ](architecture/), [ảnh Portal của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/evidence/week4/01_web_batch_portal.jpg), [bảng trên máy](evidence/week4/aws-portal/ket-qua.html), [báo cáo mục 5.1](week4-report-vinh.md) và [kết quả Athena](evidence/week4/athena/README.md). Mở sẵn [ảnh so sánh hai mô hình](evidence/week4/athena/02_models.png) và [ảnh năm kịch bản](evidence/week4/athena/03_scenarios.png).
- Dùng ảnh và bảng đã lưu. Ghi chú trên màn hình “AWS · kết quả lưu ngày 30/12/2026”. Phóng to vùng dữ liệu, che mã tài khoản, email, khóa, thanh địa chỉ và các tab cá nhân.
- Giữ riêng [số đo Windows](evidence/week4/local/summary.csv) và [mô phỏng Moto](evidence/week4/offline/moto-results.txt). Không cần mở Lab, gửi tệp, gọi API hoặc chạy truy vấn trong lúc quay.

## Trình tự và lời dẫn gợi ý

| Mốc | Người nói | Cảnh và thông điệp |
|---|---|---|
| 00:00–00:40 | Vinh | “Một người có nhiều đoạn ghi âm tiếng Việt cần bản chép lời để tìm nhanh và phụ đề để xem lại. Nhóm em so sánh hai mô hình trên cùng dữ liệu và theo dõi từng tệp ngay trên trình duyệt.” |
| 00:40–01:55 | Thành | Trên sơ đồ, lần theo đường tải trực tiếp lên S3, job trong DynamoDB, thông điệp qua SQS và worker trên EC2. Nêu lý do tách thời gian gửi lô khỏi thời gian nhận dạng. |
| 01:55–03:40 | Vinh | Phóng to phần Base 35/35 trong ảnh Portal. “Mỗi lô chọn một mô hình. Tệp 03.wav dài 10,02 giây, worker xử lý trong khoảng 3,88 giây. Để xác nhận cả hai lô, nhóm ghép mã job trong DynamoDB với TXT, SRT và JSON trên S3.” Mở bảng mã lô rồi chỉ ra một dòng TXT trong [bản ghi đã lưu](evidence/week4/aws-portal/results.jsonl). |
| 03:40–04:45 | Thành | Giải thích lease 240 giây, gia hạn mỗi 90 giây và SQS 300 giây. Tuần 3 có 24/60 phản hồi 429. Phân biệt lỗi quyền PutItem với lỗi điều kiện. Kết quả nhận trùng và chuyển DLQ sau ba lần nhận lấy từ mô phỏng Moto. |
| 04:45–06:30 | Vinh | Mở bảng trình bày trên máy và chỉ vào biểu đồ WER. “DynamoDB có 71 job. Nhóm loại một lô riêng chỉ có 01.wav để giữ đúng 35 cặp. Trên 30 tệp có lời, Tiny mắc 977 lỗi, Base mắc 674 lỗi trên 1.400 đơn vị. Base giảm 21,64 điểm phần trăm WER, đổi lại cần thêm gần 82 giây xử lý. Cả hai đều không sinh chữ trên năm tệp không lời.” |
| 06:30–07:30 | Vinh và Thành | Mở ảnh so sánh Athena, chỉ cột `matched`. “Portal ghi nhãn adhoc nên nhóm tách nhãn năm kịch bản và số lỗi sang bảng điểm. Athena ghép đúng 35 tệp mỗi mô hình. Trong 35 tệp có 30 tệp có lời để tính WER. Riêng nhóm nhiễu nền, WER giảm từ 80,29% xuống 59,13% khi dùng Base.” Chuyển sang ảnh CloudWatch của Thành. |
| 07:30–08:15 | Thành | Giải thích ba bộ đếm khi worker tự dừng. Ảnh Billing ghi 0,02 USD lũy kế tháng tại thời điểm chụp. Chưa tách riêng chi phí của 70 lượt. |
| 08:15–08:45 | Vinh | “Tiny phù hợp khi ưu tiên thời gian. Base có ít lỗi hơn trên 27 trong 30 tệp có lời. Với WER còn 48,14%, nhóm khuyến nghị người dùng nghe lại trước khi dùng bản chép lời chính thức.” |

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
