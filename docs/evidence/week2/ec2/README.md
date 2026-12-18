# Kiểm thử Whisper trên EC2 ngày 18/12/2026

Cả 5 file tiếng Việt đều hoàn tất với hai mô hình trên EC2 t3.large, CPU int8. Với 54,66 giây âm thanh, base giảm tỷ lệ lỗi từ (WER) **21,43 điểm phần trăm** so với tiny và cần thêm **6,683 giây** xử lý. Trên mẫu nhỏ này, chọn base nếu ưu tiên độ chính xác và tiny nếu ưu tiên tốc độ.

| Mô hình | Hoàn tất | Xử lý (s) | RTF trung bình | RTF toàn bộ | WER | CER |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tiny | 5/5 | 11,824 | 0,2322 | 0,2163 | 45,24% | 25,77% |
| base | 5/5 | 18,507 | 0,3485 | 0,3386 | 23,81% | 11,43% |

## Dữ liệu và cách đo

- Năm mẫu đọc thành tiếng `01.wav` đến `05.wav` lấy từ Google FLEURS, tập kiểm thử tiếng Việt `vi_vn_0000` đến `vi_vn_0004` theo [metadata và đường dẫn nguồn](../../../../eval/dataset/metadata.csv), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Đã đối chiếu SHA-256 với bản trên máy. Các câu trong [results.jsonl](results.jsonl) là đầu ra nhận dạng của Whisper. Mẫu này chưa đại diện cho cả 35 file và 5 kịch bản.
- Mỗi mô hình chạy một lô riêng. Gọi `POST /jobs/presign`, tải từng file lên S3 qua PUT rồi gửi `POST /jobs/batch` với `scenario=read_speech`. Hai lô đều nhận 5 job. Kiểm tra `GET /jobs?batchId=…`, 10 bản ghi DynamoDB hoàn tất, 10 TXT có nội dung, 10 SRT có mốc thời gian và 10 JSON một dòng trong `analytics-data/`. Các trường mô hình, thời gian và RTF khớp giữa API, DynamoDB và JSON.
- Thời gian xử lý tính từ lúc worker bắt đầu tải file S3, gồm chuyển đổi 16 kHz mono, tải mô hình khi cần và nhận dạng. Thời gian khởi động EC2, tải file từ máy khách và chờ hàng đợi nằm ngoài phép đo. RTF là thời gian xử lý chia cho thời lượng audio. RTF trung bình cho mỗi file trọng số bằng nhau. RTF toàn bộ dùng tỷ số hai tổng.
- WER và CER được tính ngoại tuyến với JiWER 4.0.0 trên văn bản chuẩn hóa Unicode NFC, viết thường, bỏ dấu câu và gộp khoảng trắng. Điểm cả lô tính từ tổng số lỗi chia cho tổng số từ hoặc ký tự tham chiếu. JSON của worker giữ hai trường này ở `null`. Với `02.wav`, tiny lặp cụm từ khiến WER đạt 112,50% do số từ chèn thêm.
- Xem [kết quả từng file](metrics.csv) và [tổng hợp](summary.csv). Từ thư mục gốc của repo, có thể tái tạo hai tệp CSV mà không gọi AWS hay tải lại mô hình.

```sh
python -m pip install jiwer==4.0.0
python -m eval.score_week2 docs/evidence/week2/ec2/results.jsonl out/week2
python -m unittest discover -s tests -p "test_score_week2.py" -v
```

## Khôi phục khi lỗi và khi EC2 tắt

Giờ Việt Nam (UTC+7) ngày 18/12. Nhật ký gốc trên EC2 dùng UTC. Các lượt dưới đây được tách khỏi bảng so sánh hai mô hình.

| Giờ | Quan sát |
| --- | --- |
| 11:52–11:57 | Lượt thử đầu của 01.wav lỗi tại `av.open` vì PyAV 19.1.0 từ chối `metadata_errors`. Sau khi cài PyAV 18.1.1 và khởi động lại dịch vụ, SQS giao lại cùng job lần 2. Worker hoàn tất trong 2.773 ms, RTF 0,24454. |
| 13:48:20–13:51:20 | Job cuối của hai lô hoàn tất. Sau 180 giây hàng đợi trống, worker ghi Auto-Stop và EC2 chuyển sang Stopped. |
| 13:58:09–13:59:01 | Trong phép thử riêng, gửi một job khoảng 5 giây sau log Auto-Stop. Lambda submit báo `running`, job ở `QUEUED`. Lần gọi get_jobs sau đó trả `starting_from_stopped`. |
| 13:59:24–14:02:29 | Dịch vụ tự chạy lại, job hoàn tất trong 4.395 ms, RTF 0,3876. Worker tiếp tục tự dừng sau 180 giây rỗi. |

Phép thử đánh thức dùng sự kiện kiểm thử trực tiếp trên Lambda. Đã quan sát được quá trình tự bật và xử lý job trên AWS. Trạng thái trung gian `stopping` trong phản hồi Lambda chỉ được kiểm tra bằng [mô phỏng cục bộ](../../../../tests/test_wake.py). Lượt bổ sung mới chuẩn bị file, chưa xác nhận gửi batch khi Lab hết giờ. Ảnh AWS và nhật ký đối chiếu nằm trong ZIP nộp riêng của nhóm.
