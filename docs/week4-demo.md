# Kịch bản demo và câu hỏi phản biện

**Mục tiêu 8 phút 45 giây**. Vinh trình bày giao diện và đánh giá mô hình. Thành trình bày hạ tầng, giám sát và chi phí. Giữ 75 giây dự phòng trong giới hạn 10 phút.

## Chuẩn bị trước khi quay

- Mở [sơ đồ](architecture/), [giao diện](../frontend/index.html), [kết quả EC2 tuần 2](evidence/week2/ec2/README.md) và [số đo trên máy tuần 4](evidence/week4/local/summary.csv). Tắt thông báo và đóng tab chứa email, khóa, tài khoản hay URL ký sẵn.
- Từ thư mục dự án, chạy `python -m http.server 8765 --bind 127.0.0.1 --directory frontend`. Mở [Portal](http://127.0.0.1:8765/). Nếu chưa có Lab, chọn **Xem kết quả mẫu** và nói rõ đây là ba bản chép lời lưu từ tuần 2. Tách cảnh kiểm thử với API mô phỏng khỏi cảnh dùng dữ liệu AWS.
- Khi có Lab được phép sử dụng, kiểm tra đúng stack, không có job tồn và chuẩn bị một lô ngắn. Cấu hình endpoint và khóa trước khi quay. Dùng một mô hình cho mỗi lô. Muốn so sánh hai mô hình thì chạy hai lô có cùng tệp.

## Trình tự và lời dẫn gợi ý

| Mốc | Người nói | Cảnh và thông điệp |
|---|---|---|
| 00:00–00:40 | Vinh | “Một người có nhiều đoạn ghi âm tiếng Việt cần bản chép lời để tìm nhanh và phụ đề để xem lại. Nhóm em so sánh hai mô hình trên cùng dữ liệu và theo dõi từng tệp ngay trên trình duyệt.” |
| 00:40–01:55 | Thành | Trên sơ đồ, lần theo đường tải trực tiếp lên S3, job trong DynamoDB, thông điệp qua SQS và worker trên EC2. Nêu lý do tách thời gian gửi lô khỏi thời gian nhận dạng. |
| 01:55–03:40 | Vinh | Chọn nhiều tệp và mô hình. Nếu có Lab, gửi lô thật, chỉ ra mã lô, tiến độ, TXT, tải SRT và kiểm tra mốc thời gian. Nếu thiếu Lab, minh họa chọn tệp và tra bản mẫu. Nêu rõ phần gửi thật còn chờ. |
| 03:40–04:45 | Thành | Giải thích điều kiện nhận job, lease 240 giây, gia hạn mỗi 90 giây và SQS 300 giây. Dùng minh chứng 24/60 phản hồi 429. Phân biệt lỗi quyền PutItem với lỗi điều kiện khi nhận trùng. |
| 04:45–06:30 | Vinh | Mở bảng số liệu, chỉ rõ máy đo, số mẫu, cách tính WER và RTF. Chọn một kịch bản mà Tiny và Base khác nhau rõ. Giải thích vì sao đánh giá 5 tệp không lời bằng số lần nhận nhầm. |
| 06:30–07:30 | Vinh và Thành | Nếu có dữ liệu thật, chọn đúng mã lần đo trong Athena và khung giờ trên CloudWatch. Nếu chưa có, mở SQL và mẫu CloudFormation, ghi “thiết kế, chưa xác minh trên AWS”. |
| 07:30–08:15 | Thành | Nêu cách tự dừng sau khi rảnh và kiểm tra đủ ba bộ đếm. Dùng ảnh chi phí có mốc giờ nếu có. Không suy giá EC2 từ RTF chạy trên máy cá nhân. |
| 08:15–08:45 | Vinh | Chốt lựa chọn mô hình theo nhu cầu và nêu giới hạn của bộ mẫu. Nhắc lại phần nào đã chạy trên EC2, phần nào đo cục bộ và phần nào còn thiếu. |

Nếu cắt cảnh chờ, giữ dấu thời gian và ghi rõ khoảng thời gian đã lược. Kiểm tra link video bằng cửa sổ chưa đăng nhập. Lưu số liệu và video trước khi nhóm xem xét dọn tài nguyên.

## Câu hỏi phản biện cho Vinh

**Tại sao WER của Tiny ở 23.wav lên tới 146,67%?** Có 27 đơn vị thay sai và 17 đơn vị chèn thêm trên 30 đơn vị tham chiếu. Tổng số lỗi có thể lớn hơn độ dài bản chuẩn. Base cũng vượt 100% ở tệp này, với 26 thay thế và 5 lần chèn.

1. **Vì sao có 70 lượt nhưng chỉ có 35 mẫu?** Hai mô hình chạy cùng 35 đầu vào để so sánh theo cặp. Mỗi mô hình có năm nhóm. Chỉ 30 mẫu mỗi mô hình có lời tham chiếu.
2. **Một “từ” tiếng Việt được đếm thế nào?** Sau khi chuẩn hóa Unicode NFC, chữ thường và dấu câu, jiwer tách theo khoảng trắng. Cụm nhiều âm tiết có thể thành nhiều đơn vị. Phải dùng cùng quy tắc cho cả hai mô hình.
3. **Vì sao Athena và CSV có thể khác nhau?** SQL lấy trung bình tỷ lệ từng tệp. CSV toàn tập lấy tổng số lỗi chia tổng độ dài tham chiếu. Đối chiếu cùng mã lần đo và cùng cách tính trước khi kết luận có lỗi.
4. **RTF nhỏ hơn 1 có đảm bảo người dùng nhận kết quả ngay?** Không. RTF cục bộ không tính tải lên, khởi động EC2, hàng đợi và truyền kết quả. Cần đo thêm thời gian từ lúc gửi đến khi hoàn tất.
5. **Vì sao không tính WER trên tệp không lời?** Mẫu tham chiếu có độ dài bằng 0. Nhóm đếm số lần sinh văn bản sau chuẩn hóa. Im lặng và âm đơn không đại diện cho mọi loại tiếng ồn.
6. **Worker gặp sự cố giữa chừng thì sao?** Khi lease hết hạn và thông điệp hiện lại, worker khác có thể nhận việc nếu điều kiện khớp. Worker cũ phải còn quyền khi cập nhật kết quả. Đây là thiết kế cần kiểm thử trong tình huống lỗi.
7. **Nhóm có chứng minh được nguyên nhân Lab bị khóa không?** Chưa. Ảnh cho thấy lệnh ghi bị từ chối và Lab báo vô hiệu hóa. Muốn kết luận cần thông tin quản trị của Lab.
8. **Cải thiện nghiên cứu tiếp theo thế nào?** Lặp phép đo trên cùng máy, đổi thứ tự mô hình, ghi độ trễ từ đầu đến cuối và mở rộng mẫu theo vùng giọng được gắn nhãn. Không suy đoán vùng giọng từ tên tệp.
