# Kết quả thực thi được chọn

> Lưu ý: Giá lọc đã đổi định dạng; BR35/BR37 yêu cầu người mua có đơn hoàn thành; seed mới có 2 đánh giá hợp lệ. Các kết quả dưới đây dùng dữ liệu/quy tắc cũ.

> Lưu ý: đây là kết quả lịch sử trước khi đổi BR22 từ giới hạn 10 sang giới hạn tồn kho và Việt hóa thông báo. TC13–TC15, TC22, TC27, TC29 đã được cập nhật thiết kế; không dùng kết quả cũ này để chứng minh phiên bản mới đạt. Xem lần chạy mới trong `qa/results/` và chọn lại minh chứng trước khi nộp.

- playwright: `playwright-20261126T104028741324Z` → `qa/evidence/20261126T104114021878Z/playwright`
- functional: `functional` → `qa/evidence/20261126T104114021878Z/functional`
- load: `load` → `qa/evidence/20261126T104114021878Z/load`

Các run được chọn có thời điểm riêng trong tên thư mục/environment.json. Khi chuyển công cụ UI, chỉ thay run UI bằng Playwright; kết quả JMeter có thể được tái sử dụng nếu ứng dụng/JMX không đổi. Không coi việc sao chép minh chứng là chạy lại JMeter.

Tổng36TC: Pass=36, Fail=0, Blocked=0, Not run=0. Tỷ lệ đạt Pass/(Pass+Fail): 36/36 = 100.00%.

Số TC khác số lần chạy và số HTTP samples. Playwright25TC, JMeter API10TC gồm19samples (3setup), tải1TC gồm100samples ở cấu hình chính. Không cộng12backend test methods vào36TC. Lần chạy trước sửa chỉ là lịch sử, không cộng trùng vào kết quả cuối.

| TC | SC | Trạng thái | Actual | Minh chứng |
|---|---|---|---|---|
| TC01 | SC01 | Pass | nav-user-name: Khách hàng 1 | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC01.png) |
| TC02 | SC01 | Pass | nav-user-name: Quản trị viên | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC02.png) |
| TC03 | SC01 | Pass | login-error-message: Email hoặc mật khẩu không đúng | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC03.png) |
| TC04 | SC01 | Pass | toast-message: Đăng ký thành công; nav-user-name: Người kiểm thử | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC04.png) |
| TC05 | SC01 | Pass | register-email-error: Email đã được sử dụng | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC05.png) |
| TC06 | SC01 | Pass | register-password-error: Mật khẩu phải có từ 8 đến 32 ký tự | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC06.png) |
| TC07 | SC02 | Pass | access-denied-message: Bạn không có quyền truy cập | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC07.png) |
| TC08 | SC03 | Pass | product-card-name-4: Intel Core i5-12400F | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC08.png) |
| TC09 | SC03 | Pass | index-empty-message: Không tìm thấy sản phẩm phù hợp | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC09.png) |
| TC10 | SC03 | Pass | product-card-price-4: 3000000 VND; product-card-price-5: 3400000 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC10.png) |
| TC11 | SC03 | Pass | filter-min-price-error: Giá tối thiểu không được lớn hơn giá tối đa | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC11.png) |
| TC12 | SC04 | Pass | toast-message: Đã thêm sản phẩm vào giỏ; cart-item-subtotal-4: 6000000 VND; cart-total-amount: 6000000 VND; cart-total-amount: 6000000 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC12.png) |
| TC13 | SC04 | Pass | toast-message: Đã thêm sản phẩm vào giỏ; cart-item-4-quantity-error: quantity phải là số nguyên từ 1 đến 10; cart-total-amount: 3000000 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC13.png) |
| TC14 | SC04 | Pass | toast-message: Đã thêm sản phẩm vào giỏ; cart-total-amount: 30000000 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC14.png) |
| TC15 | SC04 | Pass | product-quantity-error: quantity phải là số nguyên từ 1 đến 10; cart-total-amount: 0 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC15.png) |
| TC16 | SC04 | Pass | toast-message: Đã thêm sản phẩm vào giỏ; cart-total-amount: 0 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC16.png) |
| TC17 | SC05 | Pass | toast-message: Đã thêm sản phẩm vào giỏ; checkout-total-amount: 6000000 VND; order-status-11: Chờ xác nhận; order-detail-quantity-4: 2; order-detail-total-amount: 6000000 VND; order-status-11: Đã hủy; cart-total-amount: 0 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC17.png) |
| TC18 | SC06 | Pass | nav-user-name: Khách QA cập nhật | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC18.png) |
| TC19 | SC07 | Pass | admin-product-name-101: CPU Playwright QA; admin-product-price-101: 1000 VND; admin-product-stock-101: 10; product-name-text: CPU Playwright QA | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC19.png) |
| TC20 | SC07 | Pass | admin-product-price-4: 4500000 VND; product-price-amount: 4500000 VND | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC20.png) |
| TC21 | SC07 | Pass | admin-products-count: 0 sản phẩm đang bán; product-page-error-message: Không tìm thấy dữ liệu hoặc sản phẩm đã bị xóa | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC21.png) |
| TC22 | SC07 | Pass | admin-product-price-error: price phải là số nguyên từ 1000 đến 500000000 | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC22.png) |
| TC23 | SC08 | Pass | admin-inventory-quantity-1: 3; admin-inventory-cost-1: 1000 VND; product-stock-quantity: Còn 106 sản phẩm | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC23.png) |
| TC24 | SC09 | Pass | admin-report-total-amount: 22800000 VND; admin-report-revenue-amount-2026-01-06: 4200000 VND; admin-report-revenue-amount-2026-01-11: 18600000 VND; admin-report-order-count-2026-01-06: 1; admin-report-order-count-2026-01-11: 1 | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC24.png) |
| TC25 | SC10 | Pass | admin-user-status-2: Đã khóa; admin-user-status-2: Đang hoạt động; nav-user-name: Khách hàng 1 | [evidence](../../qa/evidence/20261126T104114021878Z/playwright/TC25.png) |
| TC26 | SC02 | Pass | TC26 guest admin forbidden: HTTP 401, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC27 | SC11 | Pass | TC27 pagination huge integer: HTTP 400, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC28 | SC02 | Pass | TC28 customer admin forbidden: HTTP 403, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC29 | SC11 | Pass | TC29 cart quantity type: HTTP 400, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC30 | SC04 | Pass | TC30 cart add totals: HTTP 201, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC31 | SC05 | Pass | TC31 checkout COD: HTTP 201, success=true, ; TC31 checkout clears cart: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC32 | SC05 | Pass | TC32 reject skipped status: HTTP 409, success=true, ; TC32 status unchanged: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC33 | SC05 | Pass | TC33 confirm order: HTTP 200, success=true, ; TC33 stock decremented: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC34 | SC05 | Pass | TC34 cancel confirmed: HTTP 200, success=true, ; TC34 stock restored: HTTP 200, success=true, ; TC34 repeated cancel rejected: HTTP 409, success=true, ; TC34 stock restored once: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC35 | SC09 | Pass | TC35 revenue seed oracle: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/functional/samples.jtl) |
| TC36 | SC12 | Pass | TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true, ; TC36 catalog read: HTTP 200, success=true,  | [evidence](../../qa/evidence/20261126T104114021878Z/load/samples.jtl) |

Chi tiết traceback/lý do nằm trong results.csv và results.json từng run. JMeter `success=true` trong cột actual là sample đạt assertion, không phải JSON success của API. Với case âm, JSON success=false mới đúng. Xem jmeter.log của run functional cuối để đọc response JSON thực tế.

## Đánh giá công cụ từ lần chạy

Playwright chạy 28.463 giây gồm tạo browser và setup/teardown. Chromium 159.0.8154.6, Playwright 1.65.2. Ảnh/DOM và trace ghi lại thao tác UI. Locator và expect tự chờ kết quả mong đợi; mỗi TC dùng context riêng. Kết quả Selenium cũ chỉ được giữ làm lịch sử, không gán thành kết quả Playwright. Chưa đo độ ổn định dài hạn hay đa trình duyệt.

JMeter functional: 19 samples, 0 sample lỗi, 24.431 giây cho toàn bộ runner gồm khởi động Java/tạo dashboard. Chi tiết thời gian response/throughput nằm trong dashboard và JTL.

JMeter load: 100 samples, 0 sample lỗi, 27.723 giây cho toàn bộ runner gồm khởi động Java/tạo dashboard. p95 response theo nearest-rank = 9ms; ngưỡng đã chốt2000ms. Chi tiết thời gian response/throughput nằm trong dashboard và JTL.

JMeter chạy HTTP nhanh, có báo cáo tải và assertions JSON; cần tự quản lý cookie, dữ liệu, trạng thái phụ thuộc. Không xác minh DOM/JavaScript như Playwright. Không có số liệu so sánh thủ công và tự động cùng phạm vi nên không kết luận tiết kiệm bao nhiêu phần trăm.

Giới hạn: dữ liệu seed nhỏ, localhost, Chrome headless một phiên bản, tải đọc ngắn. Các TC đạt không chứng minh toàn bộ hệ thống không còn lỗi.
