# Đo Tiny và Base trên Windows ngày 29/12/2026

Bộ minh chứng này ghi nhận **70 lượt phiên âm trên CPU cá nhân**, không gọi API Gateway, S3, EC2 hoặc Athena. Xem [bảng tổng hợp trên Windows](summary.csv) và phần hướng dẫn đọc CSV bên dưới. Khi trình bày theo [kịch bản demo](../../../week4-demo.md), dùng [kết quả hai lô Portal](../aws-portal/README.md) cho phần thực nghiệm trên AWS.

![So sánh hai mô hình](comparison.png)

| Tệp | Nội dung |
|---|---|
| [environment.json](environment.json) | Phiên bản thư viện, tham số và thời điểm bắt đầu theo UTC. Máy dùng Intel Core i5-13500HX. |
| [metrics.csv](metrics.csv) | 70 cặp mô hình và tệp. WER/CER là tỷ số, không nhân 100. Thời gian từng tệp tính bằng mili giây. |
| [scenarios.csv](scenarios.csv) | 10 nhóm. Năm tệp không lời có WER, CER để trống. |
| [summary.csv](summary.csv) | Tổng hợp mỗi mô hình. Đỉnh RAM của cả tiến trình tính bằng MiB, đã tách thời gian tải mô hình. |

## Cách chạy lại

1. Dùng Python 3.11 trong môi trường ảo mới. Từ gốc repo, chạy `python -m pip install -r worker/requirements.txt psutil==7.2.2`. Việc cài đặt cần kết nối mạng nếu chưa có bộ cài trong bộ nhớ đệm.
2. Kiểm tra `eval/dataset/audio/01.wav` đến `35.wav`, [metadata](../../../../eval/dataset/metadata.csv) và văn bản chuẩn. WAV và trọng số không đưa lên Git. Nếu thiếu WAV, xem [mã dựng bộ mẫu](../../../../eval/build_week2_dataset.py) và chạy trong bản sao riêng để tránh thay thế dữ liệu cũ.
3. Đặt hai model CTranslate2 đã tải trước trong `models/tiny` và `models/base`. Mỗi thư mục cần `config.json`, `model.bin`, `tokenizer.json` và `vocabulary.txt`. Có thể chỉ định thư mục cha bằng `--models`. Chương trình từ chối chạy khi thiếu tệp.
4. Chạy kiểm thử rồi chạy phép đo với thư mục đầu ra mới.

```sh
python -m unittest discover -s tests -p "test_week4_local.py" -v
python -m eval.benchmark_week4_local --out eval/runs/local-repeat-01
```

Hai tệp JSON ở gốc thư mục lần chạy chứa văn bản chuẩn và kết quả chuẩn hóa để kiểm tra riêng. Thư mục con `local/` chỉ chứa cấu hình và CSV. Không dùng số liệu này thay cho lần chạy `benchmark_aws_batch` trên EC2. Mỗi lần chạy nên dùng tên thư mục khác. Giữ yên tải nền khi so sánh thời gian. Chạy `python -m eval.plot_week4_local` với matplotlib để dựng lại biểu đồ từ CSV **đã công bố trong thư mục này**.

## Kiểm tra nhanh khi đọc CSV

- Tiny có 965 lỗi trên 1.400 đơn vị tham chiếu. Base có 701 trên cùng 1.400 đơn vị. RTF toàn tập chia tổng thời gian xử lý cho 623,38 giây đầu vào.
- `mean_rtf` lấy trung bình 35 tỷ lệ từng tệp. `overall_rtf` tính trên tổng thời lượng nên không nhất thiết giống `mean_rtf`.
- WER có thể lớn hơn 1 khi mô hình chèn nhiều từ. Giữ nguyên giá trị, kể cả ở `23.wav`. Không thay ô trống bằng 0 khi tính WER hay CER.
- Đường dẫn và mã phiên bản đầu vào cần giữ cùng bảng kết quả. Khi bộ mẫu hoặc kiểu đo thay đổi, ghi thành một lần đo mới.
