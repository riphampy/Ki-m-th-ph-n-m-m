# Test scenarios

| Mã | Nhóm | Luồng cần kiểm tra | Test case |
|---|---|---|---|
| SC01 | Xác thực và đăng ký | Khách đăng ký, đăng nhập đúng/sai, kiểm tra vai trò và lỗi dữ liệu. | TC01, TC02, TC03, TC04, TC05, TC06 |
| SC02 | Phân quyền | Khách chưa đăng nhập và CUSTOMER truy cập chức năng ADMIN. | TC07, TC26, TC28 |
| SC03 | Tìm kiếm và lọc | Tìm tên một phần, không có kết quả, lọc giá bao gồm biên, khoảng giá sai. | TC08, TC09, TC10, TC11 |
| SC04 | Giỏ hàng | Thêm, sửa, xóa; số lượng biên; kiểm tra số lượng, thành tiền và dữ liệu sau tải lại. | TC12, TC13, TC14, TC15, TC16, TC30 |
| SC05 | Đơn hàng | Checkout COD, xóa giỏ, chuyển trạng thái, trừ kho và hoàn kho đúng một lần. | TC17, TC31, TC32, TC33, TC34 |
| SC06 | Hồ sơ | Sửa tên và kiểm tra dữ liệu còn tồn tại sau tải lại. | TC18 |
| SC07 | Quản lý sản phẩm | ADMIN thêm, sửa, xóa mềm; kiểm tra giá hợp lệ và ngoài biên. | TC19, TC20, TC21, TC22 |
| SC08 | Nhập kho | Tạo phiếu nhập và đối chiếu tồn kho tăng đúng số lượng. | TC23 |
| SC09 | Báo cáo | Đối chiếu doanh thu COMPLETED với bộ dữ liệu chuẩn. | TC24, TC35 |
| SC10 | Quản lý người dùng | Khóa/mở khóa khách hàng và đăng nhập lại. | TC25 |
| SC11 | Dữ liệu bất thường API | Số nguyên query quá dài và kiểu bool thay vì quantity. | TC27, TC29 |
| SC12 | Tải đọc danh mục | Nhiều virtual users đọc danh mục, kiểm tra nội dung JSON, lỗi và p95. | TC36 |
