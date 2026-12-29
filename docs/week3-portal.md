# Chạy thử giao diện và benchmark tuần 3

## Xem trên máy, không cần AWS

Mở [frontend/index.html](../frontend/index.html) bằng Live Server trong VS Code, hoặc chạy từ thư mục gốc của dự án nếu máy có Python.

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory frontend
```

1. Mở [Whisper trên máy](http://127.0.0.1:8765/). Chọn **Xem kết quả mẫu** rồi bấm **Xem kết quả** ở một dòng để tìm từ, sao chép hoặc tải TXT. Ba bản chép lời này lấy nguyên văn từ [EC2 tuần 2](evidence/week2/ec2/results.jsonl). Tập lưu trữ tuần 2 không có nội dung SRT nên phần mẫu chỉ hiện TXT.
2. Chọn **Lô mới**. Kéo thả các tệp WAV, MP3, M4A, OGG hoặc FLAC, mỗi tệp tối đa 50 MB. Thử đổi mô hình và xóa tệp. Khi chưa lưu khóa, nút **Bắt đầu phiên âm** mở hộp cấu hình.
3. Chỉ gửi tệp sau khi đã chọn đúng môi trường. API Key mặc định chỉ ở trong tab. Tùy chọn ghi nhớ lưu khóa trên trình duyệt này. **Xóa cấu hình** xóa địa chỉ và khóa đã lưu. Lịch sử giữ tối đa 30 mã lô cùng mã job, tên mô hình, địa chỉ API và thời gian gửi. Có thể dùng **Bỏ lưu** để xóa từng mục.

### Chạy bài thử tự động

Bài thử trình duyệt cần Node.js, Playwright và Chromium. Hai máy chủ thử nghiệm chỉ lắng nghe trên máy, khác cổng để Chrome thực hiện CORS preflight. Mã kiểm thử chặn kết nối đến máy chủ bên ngoài.

```sh
npm install --no-save --no-package-lock playwright
npx playwright install chromium
node tests/portal.cjs
```

Nếu đã cài Chrome và Playwright, trên PowerShell có thể dùng Chrome sẵn có thay cho bước tải Chromium.

```powershell
$env:BROWSER_CHANNEL = "chrome"
node tests/portal.cjs
```

Để kiểm tra điểm số, cần Python 3.11 hoặc 3.12 và thư viện trong [requirements-benchmark.txt](../eval/requirements-benchmark.txt). Có thể cài trong môi trường ảo riêng. Việc cài thư viện cần mạng, các bài kiểm thử không cần tài khoản AWS.

```sh
python -m pip install -r eval/requirements-benchmark.txt
python -m unittest discover -s tests -p "test_week3_benchmark.py" -v
python -m eval.benchmark_aws_batch --metadata-only
python -m eval.benchmark_aws_batch
```

Lệnh có `--metadata-only` kiểm tra metadata và 35 văn bản chuẩn. Lệnh cuối kiểm tra thêm cấu trúc, thời lượng và độ dài dữ liệu PCM của từng WAV. Cả hai chỉ in kế hoạch. Tệp WAV không đưa lên Git. Nếu làm việc trên bản sao mới chưa có âm thanh, [build_week2_dataset.py](../eval/build_week2_dataset.py) có thể dựng lại từ nguồn công khai qua mạng. Chạy trong bản sao riêng nếu muốn giữ nguyên bộ tệp cũ.

## Khi đã vào được Learner Lab

### Giao diện

- Dùng địa chỉ `ApiEndpoint` từ Outputs của `WhisperASRStack` ở `us-east-1`, bao gồm `/dev`. Ô API Key nhận **giá trị khóa** của API Gateway. `ApiKeyId` chỉ là mã định danh. Tránh ghi khóa vào mã nguồn, ảnh chụp hoặc nhật ký.
- Chọn hai tệp thử. Theo dõi việc lấy URL, PUT lên S3 và gọi `POST /jobs/batch` một lần. Chỉ API Gateway nhận `x-api-key`. Khi xử lý xong, mở kết quả, kiểm tra dấu tiếng Việt, tải TXT và SRT, rồi mở SRT để đối chiếu mốc thời gian.
- Nếu lệnh gửi lô bị ngắt, kiểm tra lại bằng **Cập nhật** hoặc tra mã lô trước khi gửi mới. Liên kết tải được cấp lại khi mở lô trong **Lịch sử**.
- **Ảnh 1** cần lô thật đã hoàn tất và phần xem kết quả. Mẫu có nhãn tuần 2 chỉ để xem giao diện.

### Đo trên EC2 và phân tích trong Athena

Chỉ dùng phiên AWS có quyền trên tài nguyên nhóm. Chương trình đọc Outputs của stack, lấy giá trị khóa từ API Gateway hoặc biến môi trường `ASR_API_KEY`, rồi gọi API, đọc TXT và cập nhật điểm trong các tệp JSON của lần đo. Việc này có thể khởi động EC2 và dùng ngân sách Lab. Báo cho Thành theo dõi CloudWatch trong lúc chạy.

```sh
python -m eval.benchmark_aws_batch --execute --run-id vinh01
```

- Chọn một mã mới cho mỗi lần đo. Chỉ dùng lại mã để tiếp tục đúng bộ dữ liệu cũ. Chương trình kiểm tra trạng thái lô trước khi gửi. Nếu lô có tệp đang chờ tải hoặc thiếu job, hãy kiểm tra trạng thái trước khi quyết định chạy lại.
- Với mỗi mô hình, có 5 lô lần lượt gồm 10, 8, 6, 6 và 5 tệp. Chỉ sau khi kiểm tra đủ 70 kết quả chương trình mới xuất `metrics.csv`, `results_summary.csv` và `athena_queries.sql` tại `eval/runs/vinh01/`. Thư mục này được Git bỏ qua. Chỉ chọn các số liệu đã kiểm chứng để đưa vào minh chứng.
- Cấu hình Athena lưu kết quả vào thư mục `athena-results/` của bucket nhóm. Mở bản SQL vừa xuất đã có tên bucket và mã lần chạy, thực hiện lần lượt hai lệnh tạo database và bảng rồi năm câu SELECT. Nếu bảng đã có, kiểm tra LOCATION và 15 trường trước khi truy vấn.
- Câu 2 dự kiến có hai dòng, mỗi dòng 35 tệp, 5 kịch bản, 30 mẫu có lời. Chụp **ảnh 5** ở bước này. WER/CER trong SQL là trung bình các tệp có lời. Điểm corpus trong CSV lấy tổng lỗi chia tổng số từ hoặc ký tự tham chiếu. Năm tệp không lời được báo cáo riêng theo số tệp bị nhận nhầm thành lời.
- Worker hiện chỉ ghi JSON khi hoàn tất. Câu 4 đếm các trạng thái quan sát được trên S3 theo 70 lượt dự kiến. Để xác định lỗi hoặc lượt đang chờ, đối chiếu `GET /jobs` và DynamoDB. Thời gian xử lý bao gồm tải tệp, FFmpeg và nhận dạng.
- Chụp **ảnh 6** từ lịch sử commit của nhóm sau khi rà soát hai nhánh. Xác nhận EC2 ở trạng thái `Stopped` khi cả nhóm đã kết thúc. Bổ sung giờ thực tế và kết quả đã kiểm chứng vào [worklog](worklogs/week3.md).
