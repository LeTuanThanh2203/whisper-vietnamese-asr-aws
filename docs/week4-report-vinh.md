# Nhận dạng tiếng nói tiếng Việt theo lô bằng Whisper tự triển khai

**Bản thảo phần phụ trách của Dương Duy Vinh (24110148)**

Học phần Điện toán đám mây, học kỳ I năm học 2026–2027. Nhóm thực hiện gồm Dương Duy Vinh và Lê Tuấn Thành (24110128). Giảng viên hướng dẫn TS. Huỳnh Xuân Phụng.

Các mục giữ số thứ tự theo đề cương chung. Mục 5.1 dùng hai lô AWS ngày 30/12 làm kết quả chính. Phép đo trên máy cá nhân ngày 29/12 và năm mẫu EC2 tuần 2 được trình bày riêng.

## Chương 1. Tổng quan đề tài

### 1.1. Đặt vấn đề

Người cần tra cứu một ý trong nhiều đoạn ghi âm thường phải nghe lại từng đoạn. Bản chép lời giúp tìm cụm từ, còn phụ đề cho phép trở lại vị trí cần kiểm tra. Khi người dùng gửi nhiều tệp cùng lúc, một tệp dài hoặc hỏng có thể làm chậm các tệp khác nếu ứng dụng chờ cả lô mới trả kết quả.

Nhóm thiết kế hệ thống tiếp nhận từng tệp, trả mã theo dõi và xử lý nền. Mỗi tệp có trạng thái và kết quả riêng. Việc tự vận hành Whisper cho phép nhóm chọn mô hình, kiểm soát nơi lưu âm thanh và quan sát thời gian xử lý. Đổi lại, nhóm phải tự quản lý quyền truy cập, vòng đời dữ liệu, tài nguyên tính toán và phục hồi khi tác vụ gián đoạn.

### 1.2. Mục tiêu và tiêu chí đánh giá

| Mục tiêu | Cách kiểm tra |
|---|---|
| Phiên âm theo lô | Gửi nhiều tệp, xem tiến độ và nhận đúng TXT, SRT cho từng tệp hoàn tất. Một tệp lỗi phải có trạng thái riêng. |
| So sánh mô hình | Chạy Tiny và Base trên cùng 35 tệp. Đo WER, CER, RTF, RAM và số trường hợp nhận nhầm lời nói. |
| Theo dõi vận hành | Dùng mã lô và mã job nối kết dữ liệu API, DynamoDB, S3, nhật ký worker và kết quả truy vấn. |
| Hạn chế thời gian bật máy | Kiểm tra hành vi đánh thức và tự dừng EC2. Đối chiếu thời gian sử dụng với số liệu chi phí khi có quyền xem. |

### 1.3. Phạm vi và ràng buộc

Hệ thống phục vụ xử lý tệp tiếng Việt theo lô. Phiên bản này không hỗ trợ truyền trực tiếp hoặc nhận dạng danh tính người nói. Portal nhận WAV, MP3, M4A, OGG và FLAC, tối đa 50 MB mỗi tệp. Phép đo tuần 4 chỉ dùng WAV mono PCM16 ở 16 kHz. Nhóm chạy Whisper trực tiếp, không gọi Amazon Transcribe.

Hạ tầng thiết kế cho Learner Lab tại `us-east-1`, dùng `LabRole`, `LabInstanceProfile` và EC2 `t3.large`. Bản trình diễn trên máy, kết quả tuần 2 và kết quả trên dịch vụ AWS phải có nhãn môi trường riêng để người đọc đối chiếu được.

### 1.4. Hướng mở rộng

Giai đoạn hiện tại tập trung vào phiên âm và xuất phụ đề. Bước tiếp theo có thể tách lượt nói, tóm tắt và liên kết từng đoạn tóm tắt với mốc âm thanh. Khi hình thành kho bài giảng, nhóm có thể so sánh tìm kiếm toàn văn với tìm kiếm theo ngữ nghĩa trên cùng một tập câu hỏi.

Một câu hỏi nghiên cứu tiếp theo là mức chênh lệch WER giữa các vùng giọng khi giữ cố định nội dung, độ dài và điều kiện thu. Bộ mẫu hiện tại chưa có nhãn vùng giọng phù hợp để trả lời. Thử nghiệm GPU hoặc tinh chỉnh mô hình cần môi trường và ngân sách riêng.

## Chương 3. Triển khai các thành phần

### 3.4. Worker nhận dạng trên EC2

[Worker](../worker/worker.py) chạy dưới systemd. Worker nhận một thông điệp SQS mỗi lần, kiểm tra JSON, sau đó yêu cầu DynamoDB cập nhật có điều kiện. Mã lô và khóa S3 phải khớp với job. Chỉ tác vụ đang chờ hoặc đang xử lý nhưng hết hạn mới được nhận. Nếu thông điệp không hợp lệ, worker giữ lại để chính sách chuyển sang hàng đợi lỗi có thể hoạt động.

Quyền xử lý ban đầu có hiệu lực 240 giây. SQS ẩn thông điệp 300 giây. Với tệp chạy lâu, worker gia hạn định kỳ 90 giây. Khi worker dừng bất ngờ, khoảng chênh 60 giây giúp quyền cũ có thời gian hết hạn trước lúc thông điệp xuất hiện lại. Việc ghi trạng thái cuối còn kiểm tra thời điểm bắt đầu và hạn xử lý. Cơ chế này cần kiểm thử độc lập khi có quyền ghi trên môi trường thử.

Worker tải âm thanh từ S3 vào thư mục tạm. FFmpeg chuyển đầu vào về PCM16 mono 16 kHz. Faster-Whisper nhận dạng tiếng Việt bằng CPU int8 với hai luồng, beam size 5 và bộ phát hiện tiếng nói. Worker nối các đoạn văn bản thành TXT, dùng thời gian bắt đầu và kết thúc để tạo SRT và ghi JSON phân tích. Sau khi các đầu ra được lưu, worker cập nhật trạng thái hoàn tất và mới xóa thông điệp tương ứng.

Khi bật tự dừng, sau ít nhất 180 giây rảnh, worker kiểm tra số tin chờ, đang xử lý và trì hoãn. Nếu cả ba đều bằng 0, worker yêu cầu tắt hệ điều hành. Khi lệnh này thất bại, mã có đường dự phòng gọi StopInstances. Các bộ đếm SQS là giá trị gần đúng, vì vậy cần kiểm tra tình huống job đến đúng lúc máy đang dừng.

### 3.5. Portal nhận và theo dõi lô

[Portal](../frontend/index.html) tách lựa chọn tệp, tải lên và xác nhận lô. Trình duyệt lấy URL có thời hạn từ API, gửi dữ liệu trực tiếp lên S3 với đúng Content-Type và chỉ truyền khóa API cho API Gateway. Mỗi lô chọn một mô hình. Mã giao diện giới hạn bốn lượt tải đồng thời và tăng thời gian chờ khi gặp lỗi tạm thời. Bước xác nhận lô không tự gửi lại khi mất phản hồi để tránh tạo tác dụng lặp.

Người dùng theo dõi từng tác vụ, tìm trong văn bản, tải TXT hoặc SRT và mở lại lô bằng mã đã lưu. Tuần 3 dùng sáu tệp mô phỏng, năm hoàn tất và một lỗi. Ngày 30/12, [ảnh Portal của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/evidence/week4/01_web_batch_portal.jpg) hiển thị Base 35/35. [Dữ liệu DynamoDB và S3](evidence/week4/aws-portal/) xác nhận cả lô Tiny và lô Base đã hoàn tất. Mỗi job có tên đối tượng TXT, SRT và JSON tương ứng trên S3. Nhóm dùng nội dung TXT để chấm điểm.

### 3.6. Phân tích dữ liệu trên Amazon Athena

Mỗi job hoàn tất có một JSON trong `analytics-data/`. Worker ghi các chỉ số vận hành, để trống WER và CER. [Chương trình benchmark trên AWS](../eval/benchmark_aws_batch.py) đối chiếu mã job, lô, mô hình và tên tệp với API trước khi đọc TXT và bổ sung điểm. Nếu nội dung đã đổi giữa lúc đọc và lúc ghi, điều kiện theo ETag giúp tránh ghi đè phiên bản khác.

Portal tạo mã lô `web-…` và ghi nhãn `adhoc`. [SQL gốc](../eval/athena_queries.sql) lọc mã `w3-…` nên nhóm dùng [SQL dành cho Portal](../eval/athena_portal.sql). Trong `whisper_asr_db`, bảng `asr_jobs_analytics` đọc JSON vận hành từ `analytics-data/`. Bảng `portal_scores_20261230` đọc [70 dòng điểm](evidence/week4/athena/portal-scores-20261230/scores.json) do nhóm tổng hợp từ bản chép lời và nhãn của bộ dữ liệu. Hai bảng ghép theo mã job, mã lô, tên tệp và mô hình. Cách này giữ nguyên các JSON gốc. Thư mục `athena-results/` lưu kết quả riêng.

## Chương 5. Thực nghiệm và phân tích

### 5.1. So sánh Tiny và Base

#### Kết quả chính trên AWS ngày 30/12

**Base giảm 303 lỗi trên 1.400 đơn vị tham chiếu và cần thêm 81,926 giây xử lý.** Cả hai mô hình nhận cùng danh sách 35 tên tệp. Nhóm chọn hai lô đầy đủ, loại một lô Tiny riêng chỉ có `01.wav`. Thời lượng và kích thước từng cặp khớp nhau. [Hồ sơ hai lô](evidence/week4/aws-portal/README.md) ghi rõ cách đối chiếu.

| Chỉ số AWS | Tiny | Base |
|---|---:|---:|
| Job hoàn tất | 35/35 | 35/35 |
| Tổng thời lượng WAV | 623,38 s | 623,38 s |
| Tổng thời gian xử lý của worker | 117,360 s | 199,286 s |
| RTF toàn tập | 0,1883 | 0,3197 |
| RAM đỉnh ghi nhận | 383,59 MiB | 437,24 MiB |
| WER trên 30 tệp có lời | 977/1.400 = 69,79% | 674/1.400 = 48,14% |
| CER trên 30 tệp có lời | 2.696/6.295 = 42,83% | 1.637/6.295 = 26,00% |
| Tệp không lời sinh văn bản | 0/5 | 0/5 |

| Nhóm WAV | Số tệp | WER Tiny | WER Base | RTF Tiny | RTF Base |
|---|---:|---:|---:|---:|---:|
| Đọc thành tiếng | 10 | 66,55% | 39,19% | 0,3153 | 0,3952 |
| Đoạn dài | 8 | 69,87% | 46,47% | 0,1121 | 0,2577 |
| Nhiễu nền | 6 | 80,29% | 59,13% | 0,3783 | 0,4644 |
| Có từ tiếng Anh | 6 | 65,07% | 53,31% | 0,1190 | 0,3306 |
| Không lời | 5 | — | — | 0,0497 | 0,0779 |

Nguồn gồm [tổng hợp hai mô hình](../eval/results_summary.csv), [70 kết quả](evidence/week4/aws-portal/metrics.csv) và [10 nhóm](evidence/week4/aws-portal/scenarios.csv). WER và CER tính bằng JiWER trên bản chép lời từ S3, theo cách chuẩn hóa ở phần phương pháp bên dưới. RTF sử dụng thời gian worker ghi nhận, gồm tải đầu vào từ S3, chuyển đổi và nhận dạng. Tổng này loại thời gian đợi hàng đợi và khởi động máy. Chưa thể suy ra thời gian tính phí EC2.

Base có WER thấp hơn ở 27/30 tệp có lời. Tiny tốt hơn ở `13.wav`, `23.wav` và `29.wav`. Tính từ số lỗi gốc, Base giảm 21,64 điểm phần trăm WER và tăng 69,81% thời gian xử lý. Mức giảm WER lớn nhất ở nhóm đọc thành tiếng, nhỏ nhất ở nhóm có từ tiếng Anh. Cả hai có RTF toàn tập dưới 1, nhưng riêng Tiny ở `02.wav` cần 7,964 giây cho 7,26 giây âm thanh. Nên chọn Tiny nếu ưu tiên tốc độ và Base nếu cần giảm lượng chỉnh sửa. Ngay cả với Base, WER 48,14% cho thấy vẫn cần người nghe đối chiếu.

#### Đối chiếu trên máy cá nhân ngày 29/12

Trên máy cá nhân, Base có WER thấp hơn ở 27/30 tệp có lời. Tiny có WER thấp hơn ở `02.wav`, `21.wav` và `29.wav`. Với cả 35 tệp, Base cần thêm 8,77 giây xử lý. Các tệp có lợi thế cho Tiny khác với AWS. Mỗi môi trường chỉ có một lượt cho mỗi cặp tệp và mô hình, nên chưa thể xác định nguyên nhân chênh lệch.

#### Dữ liệu và phép đo

[Dữ liệu](../eval/dataset/metadata.csv) gồm 10 đoạn đọc, 8 đoạn dài ghép từ nhiều câu, 6 đoạn thêm nhiễu trắng ở tỷ số tín hiệu trên nhiễu khoảng 10 dB, 6 đoạn có từ tiếng Anh và 5 tệp không lời. Nguồn có lời là Google FLEURS tiếng Việt, giấy phép CC BY 4.0. [Mã chuẩn bị](../eval/build_week2_dataset.py) tạo nhóm không lời gồm một tệp im lặng và bốn âm đơn, mỗi tệp dài 5 giây.

Máy đo chạy Windows, CPU Intel Core i5-13500HX. Mỗi mô hình chạy tuần tự trong một tiến trình riêng, Tiny trước Base. Cấu hình nhận dạng dùng hai luồng CPU, int8, tiếng Việt, beam size 5 và VAD. Có một lần chạy cho từng cặp tệp và mô hình. [Cấu hình phiên bản](evidence/week4/local/environment.json) và [mã đo](../eval/benchmark_week4_local.py) cho phép lặp lại phép thử.

Thời gian tính từ lúc gọi nhận dạng trên WAV đến khi đã đọc hết các đoạn văn bản. Thời gian tải mô hình được ghi riêng. Phép đo không bao gồm S3, FFmpeg ngoài tiến trình, hàng đợi hoặc khởi động EC2. RAM là đỉnh bộ nhớ thường trú của cả tiến trình, gồm thư viện và mô hình. Không dùng con số này làm RAM đỉnh của máy EC2.

Văn bản được chuẩn hóa NFC, chuyển về chữ thường, thay dấu câu bằng khoảng trắng và gộp khoảng trắng. WER dùng đơn vị tách theo khoảng trắng, vì vậy một từ tiếng Việt nhiều âm tiết có thể được tính thành nhiều đơn vị. CER dùng ký tự của chuỗi đã chuẩn hóa. Cả hai tỷ lệ lấy tổng số thay thế, xóa và chèn chia cho tổng số đơn vị tham chiếu của các tệp có lời. RTF toàn tập là tổng thời gian xử lý chia cho tổng thời lượng âm thanh của 35 tệp.

| Chỉ số | Tiny | Base |
|---|---:|---:|
| Số lượt hoàn tất | 35/35 | 35/35 |
| Thời lượng đầu vào | 623,38 giây | 623,38 giây |
| Thời gian xử lý | 44,22 giây | 52,98 giây |
| RTF toàn tập | 0,0709 | 0,0850 |
| RAM đỉnh của tiến trình | 293,85 MiB | 326,83 MiB |
| WER toàn tập có lời | 68,93% | 50,07% |
| CER toàn tập có lời | 42,11% | 27,51% |
| Tệp không lời phát sinh văn bản | 0/5 | 0/5 |

![WER, CER và RTF đo cục bộ của hai mô hình theo kịch bản](evidence/week4/local/comparison.png)

*Nguồn số liệu ngày 29/12/2026 gồm [70 lượt đo](evidence/week4/local/metrics.csv), [tổng hợp hai mô hình](evidence/week4/local/summary.csv) và [kết quả theo kịch bản](evidence/week4/local/scenarios.csv).*

#### Giải thích sai số

- Trên 1.400 đơn vị tham chiếu, Tiny có 965 lỗi gồm 683 thay thế, 171 xóa và 111 chèn. Base có 701 lỗi gồm 565 thay thế, 55 xóa và 81 chèn. Mức giảm WER là 18,86 điểm phần trăm. Thời gian xử lý tăng 19,82% tính từ số liệu chưa làm tròn.
- Nhóm nhiễu nền có chênh lệch WER lớn nhất, từ 90,38% xuống 59,62%. Riêng `23.wav`, Tiny thay 27 và chèn 17 trong khi tham chiếu chỉ có 30 đơn vị. WER bằng 44/30, tức 146,67%. Base thay 26 và chèn 5, tương ứng 103,33%. Lỗi chèn giải thích vì sao tỷ lệ có thể vượt 100%.
- Nhóm có từ tiếng Anh có chênh lệch CER nhỏ nhất, khoảng 1,18 điểm phần trăm. Chỉ số tính trên toàn câu chưa tách tỷ lệ nhận sai riêng các từ tiếng Anh.
- Không có văn bản sau chuẩn hóa ở năm tệp không lời của mỗi mô hình. Không tính WER/CER ở các tệp này do mẫu số bằng 0. Kết quả chưa cho biết hệ thống sẽ phản ứng thế nào với nhạc hoặc tiếng ồn sinh hoạt.

#### Giới hạn khi so sánh với EC2

[Thử nghiệm tuần 2](evidence/week2/ec2/README.md) có năm tệp giọng đọc cho mỗi mô hình trên EC2 t3.large. WER của Tiny là 45,24% và Base là 23,81%. Không lấy chênh lệch với bảng 35 tệp để suy ra ảnh hưởng của phần cứng. Hai lần đo khác tập mẫu và cách tính thời gian. Các nhóm có nhiễu và giọng đọc cũng dùng các câu khác nhau, nên không thể quy toàn bộ chênh lệch cho nhiễu. Muốn đo tác động riêng của nhiễu, cần đo từng câu ở cả bản sạch và bản thêm nhiễu.

### 5.3. Kết quả phân tích trên Amazon Athena

Ngày 30/12/2026, nhóm thực hiện [năm truy vấn](../eval/athena_portal.sql) bằng Athena engine v3 tại `us-east-1`. [Lịch sử thực thi](evidence/week4/athena/executions.csv) ghi nhận cả năm đều `SUCCEEDED`. Truy vấn so sánh ghép đủ 35/35 dòng của mỗi mô hình. WER, CER, RTF và thời gian xử lý khớp với mục 5.1 ở độ chính xác hiển thị.

| Kết quả CSV từ Athena | Diễn giải |
|---|---|
| [1. Khối lượng](evidence/week4/athena/01_volume.csv) | 70 job riêng biệt, 35 tên tệp, 2 lô. Tổng 1.246,76 giây đầu vào tính cả hai mô hình và 316,646 giây xử lý. |
| [2. Mô hình](evidence/week4/athena/02_models.csv) | Mỗi mô hình có 35 dòng, 30 tệp có lời. WER Tiny 69,79% và Base 48,14%. |
| [3. Kịch bản](evidence/week4/athena/03_scenarios.csv) | 10 nhóm. Ở nhóm nhiễu nền, WER của Tiny là 80,29% và Base là 59,13%. Nhóm không lời để trống WER và CER. |
| [4. Trạng thái](evidence/week4/athena/04_status.csv) | 35/35 COMPLETED cho mỗi lô, khớp với DynamoDB. JSON chỉ phản ánh job đã có đầu ra. |
| [5. Định dạng](evidence/week4/athena/05_formats.csv) | 70 lượt WAV, dài 5 đến 41,46 giây, trung bình 17,81 giây. RTF trung bình 0,264869. |

Athena tính lại WER và CER từ số lỗi và độ dài tham chiếu đã chấm bằng JiWER. Các tỷ lệ ở mục 5.1 và 5.3 cùng dùng một nguồn bản chép lời. RTF toàn tập trong truy vấn 2 dùng tỷ số hai tổng, còn RTF trung bình trong truy vấn 5 cho mỗi lượt trọng số bằng nhau. [Minh chứng và phương pháp](evidence/week4/athena/README.md) ghi rõ phạm vi của từng phép tính.

## Chương 7. Sự cố kỹ thuật thuộc phần Vinh

| Hiện tượng | Nguyên nhân đã xác định | Xử lý và bằng chứng |
|---|---|---|
| Worker lỗi khi đọc WAV tuần 2 | PyAV 19.1.0 từ chối tham số mà faster-whisper 1.2.1 sử dụng. | Ghim PyAV 18.1.1 và thử giải mã khi cài. [Nhật ký tuần 2](worklogs/week2.md) ghi job thành công khi nhận lại. |
| Máy chủ thử nghiệm không thấy OPTIONS | Cách chặn yêu cầu mạng trong bài thử trình duyệt làm thay đổi luồng yêu cầu. | Dùng hai máy chủ loopback khác cổng và kiểm tra OPTIONS trong Chrome. Xem [bài thử](../tests/portal.cjs). |
| Không thể xác minh đầy đủ trên Learner Lab | Giao diện báo tài khoản bị vô hiệu hóa. Nguyên nhân chưa được xác nhận. | Đã gửi yêu cầu hỗ trợ, tách minh chứng cục bộ khỏi EC2, giữ nguyên trạng thái các bài chưa chạy. |
| Môi trường Python cũ không khởi động | Đường dẫn Python 3.11 gốc trong môi trường ảo đã mất. | Dùng Python 3.11.9 và các thư viện tách riêng cho lần chạy này. Giữ nguyên minh chứng tuần 1. |
| Portal báo lỗi CORS | Theo [nhật ký của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/worklogs/week4.md), OPTIONS thành công nhưng khóa Portal không hoạt động, gây HTTP 403. | Thành kích hoạt lại khóa và kiểm tra liên kết với stage. Ảnh lô Base cho thấy 35/35 hoàn tất. |
| Số lượng Tiny cao hơn dự kiến một lượt | Có thêm một lô riêng chỉ chứa `01.wav`. | Chọn đúng hai mã lô 35 tệp, ghép theo tên tệp và chấm đúng một lần mỗi cặp. |

## Chương 8. Phân công và khai báo AI

### 8.1. Phân công

| Thành viên | Phạm vi chính | Giờ xác nhận đến hết tuần 3 |
|---|---|---:|
| Dương Duy Vinh, 24110148 | Worker, dữ liệu, giao diện, đánh giá, SQL và kịch bản demo | 6 + 13 + 9 = 28 |
| Lê Tuấn Thành, 24110128 | Hạ tầng, API, bảo mật, kiểm thử, giám sát và chi phí | 8 + 8 + 9 = 25 |

Theo [nhật ký nhóm](worklogs/week4.md), Vinh xác nhận 9 giờ trong tuần 4, nâng tổng thời gian lên 37 giờ. Thành sẽ chốt giờ tuần 4 khi hoàn tất phần việc của mình.

### 8.2. Hỗ trợ của công cụ AI

| Phạm vi | Công cụ và nội dung yêu cầu | Cách đối chiếu |
|---|---|---|
| Vinh, tuần 1–2 | ChatGPT/Codex hỗ trợ chuẩn bị dữ liệu, nhận dạng trên CPU, cài worker và chấm điểm. | Xem [tuần 1](worklogs/week1.md) và [tuần 2](worklogs/week2.md), gồm cả kết quả và lỗi thực nghiệm. |
| Thành, tuần 1–3 | Antigravity hỗ trợ kiến trúc, hạ tầng, điều phối, kiểm thử và tài liệu. | Đối chiếu worklog từng tuần, commit, ảnh AWS và kết quả được phép kết luận. |
| Vinh, tuần 3 | ChatGPT/Codex hỗ trợ viết Portal, benchmark, SQL và kiểm thử. | Phân biệt dữ liệu API mô phỏng với minh chứng đám mây trong [tuần 3](worklogs/week3.md). |
| Vinh, tuần 4 | Yêu cầu tạo nhánh và worklog, triển khai phần chưa cần AWS. ChatGPT/Codex hỗ trợ viết mã, thực thi trên máy, đối chiếu tỷ lệ lỗi và soạn bản thảo. | Kèm CSV, mã nguồn, biểu đồ và kiểm thử để Vinh rà soát. Việc xác nhận của hai sinh viên trước khi nộp còn chờ. |
| Vinh, tổng hợp AWS ngày 30/12 | ChatGPT/Codex hỗ trợ đọc DynamoDB, lấy TXT từ S3, tính điểm, lập bảng Athena, thực hiện năm truy vấn và cập nhật tài liệu. | Lưu CSV, SQL và mã thực thi để đối chiếu kết quả với 70 job có sẵn. |
| Thành, tuần 4 | Theo [khai báo của Thành](https://github.com/LeTuanThanh2203/whisper-vietnamese-asr-aws/blob/3a5c2d1b06b76d2fdc1a71b1834c7335bbb55017/docs/worklogs/week4.md), Antigravity hỗ trợ vá bảo mật, soạn công cụ dọn dẹp, chẩn đoán HTTP 403 và soạn tài liệu. | Thành ghi nhận đã rà soát thay đổi, xử lý khóa và chụp ảnh Portal, CloudWatch, Billing. |
