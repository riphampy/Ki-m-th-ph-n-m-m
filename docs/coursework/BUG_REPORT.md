# Bug report và vấn đề kiểm thử

## Chuyển công cụ UI sang Playwright

Lượt chuyển đổi đầu `playwright-20261126T103939576144Z` có 24 Pass/1 Fail tại TC16. Đây là lỗi assertion của kịch bản: biểu thức chờ tiền0 chưa neo đầu/cuối, nên khớp đuôi của3.000.000 trước khi UI cập nhật; assertion số nguyên sau đó phát hiện sai khác. Đã neo toàn bộ chuỗi và chạy lại đủ25TC với expected không đổi. Không tính vấn đề này là bug website. Kết quả cuối và trace nằm trong RESULTS.md.

## BUG01 Query số nguyên quá dài gây HTTP500

- Loại: lỗi hệ thống, validation đầu vào. Mức độ đề xuất Medium; ưu tiên sửa trước nộp. Không có bằng chứng mất dữ liệu hay chiếm quyền.
- Yêu cầu: BR02, BR20; test caseTC27, scenarioSC11.
- Môi trường tái hiện: Windows, Python3.11, Flask3.1.3, Waitress3.0.2, SQLite tạm; JMeter5.6.3, Java17.0.12. Bản nền commit825e5b4; SHA256 app/core.py trước/sau trong environment.json từng run.
- Tiền điều kiện: server test đang chạy, không cần đăng nhập; không cần dữ liệu đặc biệt ngoài seed.
- Bước: gửi `GET /api/products?page=` với giá trị là ký tự9 lặp5000lần. Có thể chạy sampleTC27 trong `functional.jmx` trên server QA hoặc chạy toàn bộ functional runner.
- Expected, chốt trước sửa: HTTP400, success=false, `errors.page = "page phải là số nguyên từ 1 đến 1000000"`.
- Actual trước sửa: HTTP500; message `Lỗi nội bộ máy chủ`; JMeter assertion `Unexpected HTTP 500`.
- Nguyên nhân: `int(value)` chạy trước kiểm tra miền giá trị; Python3.11 ném ValueError khi chuỗi số dài vượt giới hạn4300chữ số; handler chung biến thành500.
- Sửa: trong `app/core.py`, bỏ số0 đầu, kiểm tra độ dài phần chữ số có nghĩa trước khi chuyển int. Nếu vượt miền thì đi qua validation400 hiện có. Giữ khả năng nhận nhiều số0 đầu cho giá trị nhỏ hợp lệ.
- Retest: TC27 nhận400 và đúng errors.page. Test backend mới kiểm tra page/page_size/category_id/min_price/max_price với5000chữ số và page có5000số0+1; bộ12test methods đạt.
- Trạng thái: đã sửa và kiểm thử lại trên phạm vi trên.
- Minh chứng gốc: `qa/results/jmeter-functional-20261111T132408602076Z/samples.jtl`, dòngTC27 và `results.json`; bản lưu nộp nằm trong `qa/evidence/<mã lưu>/baseline-functional/`. Kết quả sau sửa xem thư mục `functional/` trong cùng bản lưu, được dẫn từ RESULTS.md.

Không dựng lỗi giả. Không sửa expected400 thành500 để làm test Pass. JMX sau đó có thêm log response nhằm hỗ trợ phân tích, nhưng assertionTC27 không thay đổi.

## Các vấn đề không phải bug nghiệp vụ

Các vấn đề Selenium bên dưới thuộc giai đoạn trước khi chuyển sang Playwright. Giữ nguyên log lịch sử để truy vết; không coi chúng là lỗi hoặc kết quả chạy của bộ Playwright hiện tại. BUG01 ở backend và minh chứng JMeter vẫn áp dụng.

| Mã | Loại | Hiện tượng và cách xác định | Khắc phục |
|---|---|---|---|
| ENV01 | Môi trường | Java launcher biến dấu tiếng Việt trong đường dẫn tuyệt đối thành `?`, chưa chạy được JMeter sample nào | Runner dùng đường dẫn tương đối từ repo; chạy lại được19samples |
| SCRIPT01 | Kịch bản | So sánh text cả toast gồm nút Đóng với nội dung thông báo | Đọc span toast-text, giữ nguyên expected message |
| ENV02 | Browser test profile | Sau login, popup quản lý mật khẩu chặn nhập/click; trang tối giản vẫn nhập được, bỏ popup trong profile test thì TC12 đạt | Tắt credentials/password manager/leak detection trong profile test riêng |
| SCRIPT02 | Đồng bộ UI | TC17 StaleElementReference khi hủy đơn khiến DOM thay mới trong lúc đọc | Explicit wait tìm lại phần tử và retry StaleElementReference, không bỏ assertion |

Lượt Selenium debug đầu 16 Pass/9 Fail, sau chỉnh còn 24 Pass/1 Fail do SCRIPT02. Đây là lỗi thiết lập/kịch bản sau phân tích, không báo 9 bug website. Kết quả cuối được chọn riêng trong RESULTS.md; log debug được lưu trong `qa/evidence/20261111T133958022281Z/script-debug/`. Không cộng các retries vào tổng 36 TC.
