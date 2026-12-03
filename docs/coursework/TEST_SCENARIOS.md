# Test scenarios

| Mã | Nhóm | Luồng cần kiểm tra | Test case |
|---|---|---|---|
| SC01 | Xác thực và đăng ký | Khách đăng ký, đăng nhập đúng/sai, kiểm tra vai trò và lỗi dữ liệu. | TC01, TC02, TC03, TC04, TC05, TC06 |
| SC02 | Phân quyền | Khách chưa đăng nhập và CUSTOMER truy cập chức năng ADMIN. | TC07, TC26, TC28 |
| SC03 | Tìm kiếm và lọc | Tìm tên, lọc giá có định dạng, áp dụng bộ lọc; hình danh mục và cuộn lên đầu khi phân trang. | TC08, TC09, TC10, TC11, TC50, TC51 |
| SC04 | Giỏ hàng | Thêm/sửa/xóa; biên số lượng theo tồn kho, cộng dồn, thiếu kho trước checkout; đối chiếu tiền và lưu dữ liệu. | TC12, TC13, TC14, TC15, TC16, TC30, TC47, TC48, TC49 |
| SC05 | Đơn hàng | Checkout COD, xóa giỏ, chuyển trạng thái, trừ kho và hoàn kho đúng một lần. | TC17, TC31, TC32, TC33, TC34 |
| SC06 | Hồ sơ | Sửa tên và kiểm tra dữ liệu còn tồn tại sau tải lại. | TC18 |
| SC07 | Quản lý sản phẩm | ADMIN thêm/sửa/xóa mềm; giá biên; lọc tên/danh mục/giá và xóa bộ lọc. | TC19, TC20, TC21, TC22, TC52, TC53, TC54 |
| SC08 | Nhập kho | Tạo phiếu nhập và đối chiếu tồn kho tăng đúng số lượng. | TC23 |
| SC09 | Báo cáo | Đối chiếu doanh thu COMPLETED với bộ dữ liệu chuẩn. | TC24, TC35 |
| SC10 | Quản lý người dùng | Khóa/mở khóa khách hàng và đăng nhập lại. | TC25 |
| SC11 | Dữ liệu bất thường API | Số nguyên query quá dài và kiểu bool thay vì quantity. | TC27, TC29 |
| SC12 | Tải đọc danh mục | Nhiều virtual users đọc danh mục, kiểm tra nội dung JSON, lỗi và p95. | TC36 |
| SC13 | Đánh giá sau mua hàng | Xác minh người mua, sản phẩm và trạng thái đơn trước khi tạo/sửa đánh giá; chống gửi trùng và loại đánh giá cũ không hợp lệ khỏi điểm trung bình. | TC37, TC38, TC39, TC40, TC41, TC42, TC43, TC44, TC45, TC46 |
