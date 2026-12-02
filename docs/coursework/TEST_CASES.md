# Test cases

Nguồn oracle: `docs/BUSINESS_RULES.md` và hợp đồng UI. Thiết kế được tách khỏi kết quả chạy; không ghi đè expected bằng actual.

NFR01 là mục tiêu đề xuất cho bài tập trên localhost, không phải SLA của khách hàng: tải đọc 10 users × 10 loops, ramp 5s, lỗi 0%, p95 ≤ 2000ms. Không suy rộng thành năng lực production.

## TC01 Đăng nhập CUSTOMER

- **Scenario:** SC01
- **Yêu cầu:** BR08 BR10
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** customer1@test.com / Customer@123
- **Các bước theo thứ tự:** Mở login; nhập email/mật khẩu; bấm Đăng nhập
- **Kết quả mong đợi:** Đến index.html; tên Khách hàng 1; có liên kết Giỏ hàng
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng hợp lệ
- **Tự động hóa:** qa/playwright_suite.py::test_TC01_*

## TC02 Đăng nhập ADMIN

- **Scenario:** SC01
- **Yêu cầu:** BR10
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** admin@test.com / Admin@123
- **Các bước theo thứ tự:** Mở login; đăng nhập admin
- **Kết quả mong đợi:** Đến admin/index.html; tên Quản trị viên; có quản lý sản phẩm
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng vai trò
- **Tự động hóa:** qa/playwright_suite.py::test_TC02_*

## TC03 Mật khẩu sai

- **Scenario:** SC01
- **Yêu cầu:** BR08
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** customer1@test.com / wrong
- **Các bước theo thứ tự:** Mở login; gửi thông tin sai một lần
- **Kết quả mong đợi:** Ở login.html; hiện Email hoặc mật khẩu không đúng
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng không hợp lệ
- **Tự động hóa:** qa/playwright_suite.py::test_TC03_*

## TC04 Đăng ký và đăng nhập tài khoản mới

- **Scenario:** SC01
- **Yêu cầu:** BR03 BR04 BR05 BR06 BR07
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** Người kiểm thử; ui.qa@test.com; Testing@123; 0912345678; 123 Nguyễn Trãi, Hà Nội
- **Các bước theo thứ tự:** Điền đủ form đăng ký; gửi; đăng nhập bằng tài khoản mới
- **Kết quả mong đợi:** Đến login.html; Đăng ký thành công; sau login hiện Người kiểm thử
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Luồng hợp lệ
- **Tự động hóa:** qa/playwright_suite.py::test_TC04_*

## TC05 Email trùng không phân biệt hoa thường

- **Scenario:** SC01
- **Yêu cầu:** BR04
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** Form hợp lệ như TC04 nhưng email CUSTOMER1@TEST.COM
- **Các bước theo thứ tự:** Điền form; gửi
- **Kết quả mong đợi:** Lỗi email: Email đã được sử dụng
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng trùng
- **Tự động hóa:** qa/playwright_suite.py::test_TC05_*

## TC06 Mật khẩu dưới biên

- **Scenario:** SC01
- **Yêu cầu:** BR06
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** Form TC04 nhưng password Abcd1!a (7 ký tự)
- **Các bước theo thứ tự:** Điền form; gửi
- **Kết quả mong đợi:** Lỗi password: Mật khẩu phải có từ 8 đến 32 ký tự
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Giá trị biên 7 < 8
- **Tự động hóa:** qa/playwright_suite.py::test_TC06_*

## TC07 Chặn giao diện ADMIN với CUSTOMER

- **Scenario:** SC02
- **Yêu cầu:** BR02 BR10
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** customer1@test.com
- **Các bước theo thứ tự:** Đăng nhập; mở admin/products.html
- **Kết quả mong đợi:** Bạn không có quyền truy cập; không có nút thêm sản phẩm
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Bảng quyền
- **Tự động hóa:** qa/playwright_suite.py::test_TC07_*

## TC08 Tìm không phân biệt hoa thường

- **Scenario:** SC03
- **Yêu cầu:** BR18
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** i5-12400f
- **Các bước theo thứ tự:** Mở index; nhập tìm kiếm; bấm Tìm kiếm
- **Kết quả mong đợi:** Đúng 1 thẻ Intel Core i5-12400F, ID4
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng tìm kiếm
- **Tự động hóa:** qa/playwright_suite.py::test_TC08_*

## TC09 Không có kết quả

- **Scenario:** SC03
- **Yêu cầu:** BR18
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** NO_SUCH_PART_QA
- **Các bước theo thứ tự:** Tìm từ khóa
- **Kết quả mong đợi:** Không tìm thấy sản phẩm phù hợp; 0 thẻ sản phẩm
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng rỗng
- **Tự động hóa:** qa/playwright_suite.py::test_TC09_*

## TC10 Lọc kết hợp và bao gồm biên

- **Scenario:** SC03
- **Yêu cầu:** BR18 BR19
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** CPU=1; Intel; min=3000000 (hiện 3,000,000); max=3400000 (hiện 3,400,000); price_asc
- **Các bước theo thứ tự:** Chọn danh mục/hãng; nhập giá; sắp xếp/chuyển trang chưa áp dụng vẫn 100 sản phẩm; áp dụng; sửa nháp rồi tìm kiếm/sắp xếp; xóa bộ lọc
- **Kết quả mong đợi:** Sau áp dụng đúng 2 thẻ ID4 giá3000000 và ID5 giá3400000 theo giá tăng; sửa nháp chưa áp dụng không đổi bộ lọc; xóa lọc trở lại100 sản phẩm
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên bao gồm và kết hợp điều kiện
- **Tự động hóa:** qa/playwright_suite.py::test_TC10_*

## TC11 Khoảng giá đảo ngược

- **Scenario:** SC03
- **Yêu cầu:** BR18
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** min=2000; max=1000
- **Các bước theo thứ tự:** Nhập giá; áp dụng; sắp xếp lại
- **Kết quả mong đợi:** Giá tối thiểu không được lớn hơn giá tối đa; lọc sai không thay thế bộ lọc đã áp dụng
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng không hợp lệ
- **Tự động hóa:** qa/playwright_suite.py::test_TC11_*

## TC12 Cập nhật số lượng và tổng tiền

- **Scenario:** SC04
- **Yêu cầu:** BR21 BR22
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4 đơn giá 3000000; từ 1 lên 2
- **Các bước theo thứ tự:** Login; thêm 1; mở giỏ; sửa 2; cập nhật; tải lại
- **Kết quả mong đợi:** quantity=2; subtotal=6000000; total=6000000; tải lại vẫn đúng
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Luồng cập nhật và lưu dữ liệu
- **Tự động hóa:** qa/playwright_suite.py::test_TC12_*

## TC13 Khóa số lượng ở biên dưới

- **Scenario:** SC04
- **Yêu cầu:** BR22
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4 đang có 1; nhập 0 và -1
- **Các bước theo thứ tự:** Login; thêm 1; nhập 0/-1; nhấn giảm; cập nhật; tải lại
- **Kết quả mong đợi:** Ô nhập giữ 1; không giảm dưới 1; dữ liệu vẫn 1 và total=3000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên dưới 1
- **Tự động hóa:** qa/playwright_suite.py::test_TC13_*

## TC14 Số lượng bằng tồn kho

- **Scenario:** SC04
- **Yêu cầu:** BR22
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4; tồn103; quantity=103
- **Các bước theo thứ tự:** Login; thêm 103; mở giỏ; nhấn tăng
- **Kết quả mong đợi:** quantity=103; không tăng vượt 103; total=309000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên trên bằng tồn kho103
- **Tự động hóa:** qa/playwright_suite.py::test_TC14_*

## TC15 Khóa số lượng khi nhập vượt tồn kho

- **Scenario:** SC04
- **Yêu cầu:** BR22
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4 tồn103; nhập104
- **Các bước theo thứ tự:** Login; mở chi tiết; nhập104; nhấn tăng; thêm; mở giỏ
- **Kết quả mong đợi:** Không còn liên kết quay lại trùng; ô nhập giới hạn103; giỏ quantity=103 và total=309000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên104 > tồn103; chặn tại giao diện
- **Tự động hóa:** qa/playwright_suite.py::test_TC15_*

## TC16 Xóa dòng giỏ

- **Scenario:** SC04
- **Yêu cầu:** BR23
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4; quantity=1
- **Các bước theo thứ tự:** Login; thêm; mở giỏ; xóa; xác nhận
- **Kết quả mong đợi:** Không còn dòng ID4; total=0
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Luồng xóa
- **Tự động hóa:** qa/playwright_suite.py::test_TC16_*

## TC17 Đặt COD và hủy đơn PENDING

- **Scenario:** SC05
- **Yêu cầu:** BR24 BR25 BR28
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4; quantity=2; thông tin giao hàng seed
- **Các bước theo thứ tự:** Login; thêm 2; checkout; xác nhận; xem đơn11; hủy; xác nhận; mở giỏ
- **Kết quả mong đợi:** Đơn11 Chờ xác nhận, quantity=2, total=6000000; sau hủy Đã hủy; giỏ=0
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Chuyển trạng thái
- **Tự động hóa:** qa/playwright_suite.py::test_TC17_*

## TC18 Cập nhật tên hồ sơ

- **Scenario:** SC06
- **Yêu cầu:** BR11
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** Khách QA cập nhật
- **Các bước theo thứ tự:** Login; hồ sơ; sửa tên; lưu; tải lại
- **Kết quả mong đợi:** Tên điều hướng và input sau tải lại đều Khách QA cập nhật
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Lưu dữ liệu
- **Tự động hóa:** qa/playwright_suite.py::test_TC18_*

## TC19 Thêm sản phẩm giá biên thấp

- **Scenario:** SC07
- **Yêu cầu:** BR13 BR14 BR15
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** CPU Playwright QA; QA; CPU; price=1000; stock=10
- **Các bước theo thứ tự:** Admin; sản phẩm; thêm; nhập; lưu; mở chi tiết101
- **Kết quả mong đợi:** ID101 đúng tên; price=1000; stock=10; chi tiết công khai tồn tại
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên hợp lệ 1000
- **Tự động hóa:** qa/playwright_suite.py::test_TC19_*

## TC20 Sửa giá sản phẩm

- **Scenario:** SC07
- **Yêu cầu:** BR14
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4; price=4500000
- **Các bước theo thứ tự:** Admin; tìm i5-12400f; sửa giá; lưu; mở chi tiết4
- **Kết quả mong đợi:** Giá quản trị và công khai đều 4500000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Cập nhật
- **Tự động hóa:** qa/playwright_suite.py::test_TC20_*

## TC21 Xóa mềm sản phẩm

- **Scenario:** SC07
- **Yêu cầu:** BR17
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4
- **Các bước theo thứ tự:** Admin; tìm i5-12400f; xóa; xác nhận; mở chi tiết4
- **Kết quả mong đợi:** Danh sách tìm kiếm 0 sản phẩm; Không tìm thấy dữ liệu hoặc sản phẩm đã bị xóa
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Xóa mềm
- **Tự động hóa:** qa/playwright_suite.py::test_TC21_*

## TC22 Giá dưới biên

- **Scenario:** SC07
- **Yêu cầu:** BR14
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** Form TC19 nhưng price=999
- **Các bước theo thứ tự:** Admin; thêm sản phẩm; nhập; lưu
- **Kết quả mong đợi:** Giá phải là số nguyên từ 1000 đến 500000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Biên 999
- **Tự động hóa:** qa/playwright_suite.py::test_TC22_*

## TC23 Nhập kho tăng tồn

- **Scenario:** SC08
- **Yêu cầu:** BR32
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** ID4 tồn seed103; quantity=3; unit_cost=1000
- **Các bước theo thứ tự:** Admin; nhập kho; chọn4; nhập; lưu; xem chi tiết4
- **Kết quả mong đợi:** Phiếu1 quantity=3; unit_cost=1000; tồn kho106
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Bảo toàn số lượng
- **Tự động hóa:** qa/playwright_suite.py::test_TC23_*

## TC24 Báo cáo doanh thu UI

- **Scenario:** SC09
- **Yêu cầu:** BR38 BR39
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** 2026-01-01 đến 2026-03-31
- **Các bước theo thứ tự:** Admin; chọn khoảng ngày; xem báo cáo
- **Kết quả mong đợi:** Tổng22800000; 06/01=4200000 và1đơn; 11/01=18600000 và1đơn
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Đối chiếu oracle seed
- **Tự động hóa:** qa/playwright_suite.py::test_TC24_*

## TC25 Khóa và mở khóa

- **Scenario:** SC10
- **Yêu cầu:** BR09
- **Tiền điều kiện:** Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.
- **Dữ liệu:** User2 customer1
- **Các bước theo thứ tự:** Admin; người dùng; khóa2; xác nhận; mở khóa2; logout; login customer1
- **Kết quả mong đợi:** Đã khóa rồi Đang hoạt động; đăng nhập lại thành công Khách hàng 1
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Chuyển trạng thái
- **Tự động hóa:** qa/playwright_suite.py::test_TC25_*

## TC26 API ADMIN chưa login

- **Scenario:** SC02
- **Yêu cầu:** BR02 BR10
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** GET /api/admin/users
- **Các bước theo thứ tự:** Gửi GET khi chưa có cookie
- **Kết quả mong đợi:** HTTP401; success=false; Bạn chưa đăng nhập
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Bảng quyền
- **Tự động hóa:** qa/jmeter/functional.jmx::TC26

## TC27 Query số nguyên quá dài

- **Scenario:** SC11
- **Yêu cầu:** BR02 BR20
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** GET /api/products?page= + 5000 chữ số9
- **Các bước theo thứ tự:** Gửi GET
- **Kết quả mong đợi:** HTTP400; success=false; errors.page=Trang phải là số nguyên từ 1 đến 1000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Ngoại lệ và vượt miền
- **Tự động hóa:** qa/jmeter/functional.jmx::TC27

## TC28 API ADMIN bằng CUSTOMER

- **Scenario:** SC02
- **Yêu cầu:** BR02 BR10
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** Cookie customer1; GET /api/admin/users
- **Các bước theo thứ tự:** Đăng nhập customer; GET danh sách user
- **Kết quả mong đợi:** HTTP403; Bạn không có quyền thực hiện chức năng này
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Bảng quyền
- **Tự động hóa:** qa/jmeter/functional.jmx::TC28

## TC29 Từ chối bool quantity

- **Scenario:** SC11
- **Yêu cầu:** BR22
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** POST /api/cart/items {product_id:4,quantity:true}
- **Các bước theo thứ tự:** Dùng cookie customer; POST
- **Kết quả mong đợi:** HTTP400; errors.quantity=Số lượng phải là số nguyên từ 1 trở lên
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Phân vùng kiểu dữ liệu
- **Tự động hóa:** qa/jmeter/functional.jmx::TC29

## TC30 API thêm giỏ tính tiền

- **Scenario:** SC04
- **Yêu cầu:** BR21 BR22
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** POST cart/items {product_id:4,quantity:2}
- **Các bước theo thứ tự:** Sau TC29 giỏ rỗng; POST
- **Kết quả mong đợi:** HTTP201; 1 dòng; quantity=2; subtotal=total=6000000
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Luồng hợp lệ
- **Tự động hóa:** qa/jmeter/functional.jmx::TC30

## TC31 API checkout và xóa giỏ

- **Scenario:** SC05
- **Yêu cầu:** BR24 BR25
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** Giỏ từ TC30; Khách JMeter; 0912345678; 123 Nguyễn Trãi, Hà Nội
- **Các bước theo thứ tự:** POST /orders; GET /cart
- **Kết quả mong đợi:** HTTP201; id11; PENDING; total6000000; GET giỏ HTTP200, items=[],total0
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Giao dịch
- **Tự động hóa:** qa/jmeter/functional.jmx::TC31

## TC32 Không nhảy bước

- **Scenario:** SC05
- **Yêu cầu:** BR26
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** Đơn11 PENDING; target SHIPPING; cookie admin
- **Các bước theo thứ tự:** PUT status; GET đơn11
- **Kết quả mong đợi:** HTTP409; Không thể chuyển từ Chờ xác nhận sang Đang giao; đơn vẫn PENDING
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Chuyển trạng thái không hợp lệ
- **Tự động hóa:** qa/jmeter/functional.jmx::TC32

## TC33 Xác nhận trừ kho

- **Scenario:** SC05
- **Yêu cầu:** BR27
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** Đơn11 có2 sản phẩm4; tồn103
- **Các bước theo thứ tự:** PUT CONFIRMED; GET product4
- **Kết quả mong đợi:** HTTP200 status CONFIRMED; stock101
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Bảo toàn tồn kho
- **Tự động hóa:** qa/jmeter/functional.jmx::TC33

## TC34 Hủy và hoàn kho một lần

- **Scenario:** SC05
- **Yêu cầu:** BR29 BR30
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** Đơn11 CONFIRMED; tồn101
- **Các bước theo thứ tự:** PUT cancel; GET product4; PUT cancel lần2; GET product4
- **Kết quả mong đợi:** Lần1 HTTP200 CANCELLED kho103; lần2 HTTP409 Không được hủy đơn ở trạng thái Đã hủy; kho vẫn103
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Chuyển trạng thái và lặp thao tác
- **Tự động hóa:** qa/jmeter/functional.jmx::TC34

## TC35 API báo cáo chỉ COMPLETED

- **Scenario:** SC09
- **Yêu cầu:** BR38 BR39
- **Tiền điều kiện:** Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.
- **Dữ liệu:** GET revenue?from=2026-01-01&to=2026-03-31
- **Các bước theo thứ tự:** Dùng cookie admin; GET
- **Kết quả mong đợi:** HTTP200; đúng2 kỳ: 2026-01-06 revenue4200000 order_count1; 2026-01-11 revenue18600000 order_count1
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Oracle seed độc lập
- **Tự động hóa:** qa/jmeter/functional.jmx::TC35

## TC36 Tải đọc danh mục

- **Scenario:** SC12
- **Yêu cầu:** BR17 BR20 NFR01
- **Tiền điều kiện:** Server QA database tạm sạch riêng; không chạy Playwright hoặc tác vụ ghi đồng thời; Waitress16threads; ghi cấu hình máy trước chạy.
- **Dữ liệu:** 10 users; ramp5s; 10 loops; GET products?page_size=12
- **Các bước theo thứ tự:** Server DB tạm sạch; chạy catalog-load.jmx non-GUI; tổng100 samples; thống kê
- **Kết quả mong đợi:** 100 samples; lỗi0%; mỗi response HTTP200 success=true total100 và12items active giá>=1000; p95<=2000ms
- **Tiêu chí:** Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.
- **Kỹ thuật:** Tải đọc với ngưỡng đề xuất trước chạy
- **Tự động hóa:** qa/jmeter/catalog-load.jmx::TC36

