# Phân công Hiển Trúc Châu

Phân công theo năng lực, thời gian và phạm vi công việc. Tỷ trọng công sức dự kiến: Hiển 45%, Trúc 35%, Châu 20%; không dùng làm tỷ lệ đóng góp thực tế hoặc điểm cá nhân khi chưa có bàn giao. Bộ mã và tài liệu đã có là nền tảng để từng người đọc hiểu, rà soát và tự chạy lại.

## Hiển — nhóm trưởng và kỹ thuật

- Chốt quy tắc nghiệp vụ, phạm vi, Test Plan, tiêu chí hoàn thành và tiến độ; duyệt expected trước các lượt chạy chính thức của nhóm.
- Hướng dẫn Trúc và Châu cài môi trường, chạy DB tạm; xử lý các vấn đề code, browser, Java hoặc assertion khó.
- Phụ trách SC11 và phần API của SC02/SC04/SC05/SC09: TC26–TC35 trong functional.jmx. Giải thích session, quyền truy cập, chuyển trạng thái, trừ/hoàn kho và case âm.
- Kiểm tra BUG01, bản sửa và retest; chạy bộ backend hồi quy. Rà soát các lỗi Playwright mà Trúc chưa phân loại được.
- Tổng hợp kết quả của cả nhóm theo TC, kiểm tra liên kết minh chứng, quản lý Git và bản nộp.
- Viết mục 3.1 Test Plan, 4.3 kết quả/bug, chương 5 kết luận; rà soát nội dung kỹ thuật toàn báo cáo.

Nghiệm thu: chạy được 10 TC API và bộ hồi quy; giải thích được lỗi500→400, assertion dữ liệu, tính nguyên tử và cách tính tỷ lệ Pass. Bảng cuối đủ54TC, không đếm trùng retries. Nếu có Fail phải ghi trung thực và phân loại, không sửa expected để làm Pass.

## Trúc — test design, Playwright và biên tập

- Viết giới thiệu đề tài, mô tả hệ thống ở mục1.1–1.2 dựa trên chức năng thật.
- Rà soát 13scenario và bảng54TC về mã, trường thông tin, cách diễn đạt; trực tiếp phụ trách nội dung UI SC01–SC10, TC01–TC25. Hiển cung cấp/duyệt TC26–TC35, Châu cung cấp TC36.
- Đọc mã Playwright, locator và assertion tự chờ; tự chạy từng nhóm nhỏ rồi toàn bộ43TC. Bắt đầu từ TC01, TC03, TC08, sau đó TC12–TC17, cuối cùng các case quản trị.
- Lưu screenshot/log, ghi actual và trạng thái; báo Hiển khi gặp lỗi môi trường hoặc không rõ lỗi website/kịch bản.
- Viết mục3.2–3.3 và phần Playwright trong4.1–4.2, 4.4. Ghép báo cáo, định dạng Heading/mục lục, bảng/hình và tài liệu tham khảo; Hiển duyệt bản cuối.

Nghiệm thu: tự chạy lại Playwright, tìm được minh chứng từngTC; giải thích TC12 kiểm tra quantity và tiền sau refresh; giải thích biên dưới1 và biên tồn kho103/104 ở TC13–TC15 và cách chờ DOM thay mới. Bảng testcase đủ mục tiêu, tiền điều kiện, dữ liệu, bước, expected và Pass/Fail.

## Châu — JMeter tải đọc với phạm vi rõ ràng

Nhiệm vụ chính là SC12/TC36, dùng `qa/jmeter/catalog-load.jmx` đã có. Hiển giữ trách nhiệm luồng API có ghi dữ liệu và logic Groovy phức tạp; Châu cần hiểu assertion của chính bài tải.

1. Theo RUN_GUIDE, cài Java/JMeter và mở JMX để nhận biết Thread Group, HTTP Request, JSR223 Assertion.
2. Ghi cấu hình trước chạy: 10 users, ramp5giây, 10loops, GET products?page_size=12, ngưỡng p95≤2000ms và lỗi0%. Không tự đổi workload/ngưỡng sau chạy để đạt.
3. Chạy lệnh bên dưới, đợi kết thúc và giữ nguyên thư mục kết quả:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan catalog-load --users 10 --loops 10 --ramp 5 --p95-ms 2000
```

4. Ghi số mẫu thực tế, lỗi, trung bình, p95, throughput, phiên bản và thời điểm chạy. Chỉ rõ số liệu lấy từ runner hay dashboard; không nhầm tổng thời gian khởi động công cụ với response time.
5. Chụp cấu hình và dashboard, bàn giao JTL, log, environment.json, results.json cùng đường dẫn thư mục cho Hiển. Gửi nội dung mô tả công cụ/kết quả cho Trúc ghép báo cáo.
6. Viết mục2.6 lựa chọn công cụ (Trúc bổ sung Playwright, Hiển duyệt), phần JMeter tải trong4.1–4.2 và nhận xét JMeter ở4.4.

Nghiệm thu: tự chạy được bài, đủ100samples hoặc giải thích thiếu mẫu; biết mỗi response cần HTTP200, success=true, total100, 12sản phẩm hợp lệ. Giải thích được users/ramp/loops, error%, p95 và vì sao100request không đồng nghĩa100người dùng đồng thời. Không yêu cầu Châu tự sửa backend hoặc xây bộ JMeter phức tạp mới.

## Mốc bàn giao trong hai tuần

Ngày dưới đây là ngày tương đối tính từ lúc nhóm bắt đầu kế hoạch, không phải lịch sử đã thực hiện. Hiển gắn lịch thực tế theo hạn nộp.

| Mốc | Hiển | Trúc | Châu |
|---|---|---|---|
| Ngày1–2 | Chốt phạm vi, hỗ trợ cài đặt | Đọc yêu cầu, chạy3case UI cơ bản | Cài Java/JMeter, mở được JMX |
| Ngày3–4 | Duyệt oracle/API case và kế hoạch | Bàn giao scenario/case UI đã rà | Bàn giao cấu hìnhTC36 và mô tả công cụ |
| Ngày5–7 | Hỗ trợ lỗi kỹ thuật, chạyAPI | Chạy43TC, lưu ảnh/log | Chạy thửTC36, đọc được dashboard |
| Ngày8–10 | Phân tích bug/retest | Chạy lại case cần thiết, hoàn thiện nội dung Playwright | Chạy tải chính thức khi máy rảnh, bàn giao đầy đủ minh chứng |
| Ngày11–12 | Chốt bảng kết quả, viết kết luận | Ghép báo cáo, kiểm tra mã và liên kết | Hoàn thiện số liệu/nhận xét JMeter |
| Ngày13–14 | Duyệt bản cuối, điều phối diễn tập | Rà định dạng, demoPlaywright | DemoJMeter, tập trả lời câu hỏi |

## Cách phối hợp và kiểm soát bàn giao

- Hiển và Trúc phối hợp trực tiếp phần test design/UI; mỗi vấn đề chưa rõ cần ghi TC, actual và link log để xử lý.
- Châu nhận một đầu việc độc lập, có lệnh chạy và checklist rõ; báo tiến độ ở mốc ngày2,4,7,10. Hiển kiểm tra khả năng mở/chạy JMeter từ sớm, không đợi sát ngày nộp.
- Mỗi gói bàn giao có: người thực hiện, mãTC, phiên bản code, lệnh chạy, thư mục minh chứng, trạng thái và vấn đề còn lại. Một ảnh dashboard riêng lẻ chưa đủ.
- Dữ liệu kết quả đã tạo trước đây chỉ là mẫu tham khảo. Thành viên ghi đúng lần mình chạy và phần mình thực sự thực hiện; không nhận công việc có sẵn thành đóng góp cá nhân.
- Hiển duyệt kỹ thuật; Trúc kiểm tra trình bày và tính đầy đủ; Châu xác nhận số liệu JMeter được đưa vào báo cáo đúng với run của mình. Cả ba đọc bản cuối và tập hỏi đáp chéo.

## Phân chia trình bày

- Hiển: giới thiệu phạm vi, API/bug/retest, kết luận và trả lời câu hỏi kỹ thuật sâu.
- Trúc: scenario/case, kỹ thuật biên và demo Playwright TC12; giải thích ảnh/log và assertion.
- Châu: cấu hình và demo JMeter tảiTC36, đọc dashboard, nêu giới hạn đo trênlocalhost.

Chi tiết thời lượng theo [DEMO.md](DEMO.md). Mỗi người phải tự giải thích được phần mình; Hiển hỗ trợ bổ sung, không trả lời thay toàn bộ.

## Phần mở rộng TC37–TC54

- Hiển: TC37–TC49; giải thích điều kiện COMPLETED, kiểm tra API chống bỏ qua giao diện, fixture đánh giá cũ và kiểm tra bảo toàn giỏ/kho.
- Trúc: TC50–TC54; banner, phân trang/cuộn trang, bộ lọc quản trị; phối hợp Hiển phần UI đánh giá.
- Châu: giữ phạm vi TC36; tự chạy lại bài tải và đọc báo cáo thực tế.

Đây là phân công đề xuất cho nhóm đọc hiểu/chạy lại; không gán lần chạy của công cụ hỗ trợ thành công việc từng thành viên đã thực hiện.
