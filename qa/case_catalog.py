"""Predefined test design. Expected results must never be populated from run output."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = [
 ('SC01', 'Xác thực và đăng ký', 'Khách đăng ký, đăng nhập đúng/sai, kiểm tra vai trò và lỗi dữ liệu.'),
 ('SC02', 'Phân quyền', 'Khách chưa đăng nhập và CUSTOMER truy cập chức năng ADMIN.'),
 ('SC03', 'Tìm kiếm và lọc', 'Tìm tên một phần, không có kết quả, lọc giá bao gồm biên, khoảng giá sai.'),
 ('SC04', 'Giỏ hàng', 'Thêm, sửa, xóa; số lượng biên; kiểm tra số lượng, thành tiền và dữ liệu sau tải lại.'),
 ('SC05', 'Đơn hàng', 'Checkout COD, xóa giỏ, chuyển trạng thái, trừ kho và hoàn kho đúng một lần.'),
 ('SC06', 'Hồ sơ', 'Sửa tên và kiểm tra dữ liệu còn tồn tại sau tải lại.'),
 ('SC07', 'Quản lý sản phẩm', 'ADMIN thêm, sửa, xóa mềm; kiểm tra giá hợp lệ và ngoài biên.'),
 ('SC08', 'Nhập kho', 'Tạo phiếu nhập và đối chiếu tồn kho tăng đúng số lượng.'),
 ('SC09', 'Báo cáo', 'Đối chiếu doanh thu COMPLETED với bộ dữ liệu chuẩn.'),
 ('SC10', 'Quản lý người dùng', 'Khóa/mở khóa khách hàng và đăng nhập lại.'),
 ('SC11', 'Dữ liệu bất thường API', 'Số nguyên query quá dài và kiểu bool thay vì quantity.'),
 ('SC12', 'Tải đọc danh mục', 'Nhiều virtual users đọc danh mục, kiểm tra nội dung JSON, lỗi và p95.')]

# TC, SC, requirements, objective, input, steps, expected, technique
ROWS = [
('TC01','SC01','BR08 BR10','Đăng nhập CUSTOMER','customer1@test.com / Customer@123','Mở login; nhập email/mật khẩu; bấm Đăng nhập','Đến index.html; tên Khách hàng 1; có liên kết Giỏ hàng','Phân vùng hợp lệ'),
('TC02','SC01','BR10','Đăng nhập ADMIN','admin@test.com / Admin@123','Mở login; đăng nhập admin','Đến admin/index.html; tên Quản trị viên; có quản lý sản phẩm','Phân vùng vai trò'),
('TC03','SC01','BR08','Mật khẩu sai','customer1@test.com / wrong','Mở login; gửi thông tin sai một lần','Ở login.html; hiện Email hoặc mật khẩu không đúng','Phân vùng không hợp lệ'),
('TC04','SC01','BR03 BR04 BR05 BR06 BR07','Đăng ký và đăng nhập tài khoản mới','Người kiểm thử; ui.qa@test.com; Testing@123; 0912345678; 123 Nguyễn Trãi, Hà Nội','Điền đủ form đăng ký; gửi; đăng nhập bằng tài khoản mới','Đến login.html; Đăng ký thành công; sau login hiện Người kiểm thử','Luồng hợp lệ'),
('TC05','SC01','BR04','Email trùng không phân biệt hoa thường','Form hợp lệ như TC04 nhưng email CUSTOMER1@TEST.COM','Điền form; gửi','Lỗi email: Email đã được sử dụng','Phân vùng trùng'),
('TC06','SC01','BR06','Mật khẩu dưới biên','Form TC04 nhưng password Abcd1!a (7 ký tự)','Điền form; gửi','Lỗi password: Mật khẩu phải có từ 8 đến 32 ký tự','Giá trị biên 7 < 8'),
('TC07','SC02','BR02 BR10','Chặn giao diện ADMIN với CUSTOMER','customer1@test.com','Đăng nhập; mở admin/products.html','Bạn không có quyền truy cập; không có nút thêm sản phẩm','Bảng quyền'),
('TC08','SC03','BR18','Tìm không phân biệt hoa thường','i5-12400f','Mở index; nhập tìm kiếm; bấm Tìm kiếm','Đúng 1 thẻ Intel Core i5-12400F, ID4','Phân vùng tìm kiếm'),
('TC09','SC03','BR18','Không có kết quả','NO_SUCH_PART_QA','Tìm từ khóa','Không tìm thấy sản phẩm phù hợp; 0 thẻ sản phẩm','Phân vùng rỗng'),
('TC10','SC03','BR18 BR19','Lọc kết hợp và bao gồm biên','CPU=1; Intel; min=3000000 (hiện 3,000,000); max=3400000 (hiện 3,400,000); price_asc','Chọn danh mục/hãng; nhập giá; sắp xếp/chuyển trang chưa áp dụng vẫn 100 sản phẩm; áp dụng; sửa nháp rồi tìm kiếm/sắp xếp; xóa bộ lọc','Sau áp dụng đúng 2 thẻ ID4 giá3000000 và ID5 giá3400000 theo giá tăng; sửa nháp chưa áp dụng không đổi bộ lọc; xóa lọc trở lại100 sản phẩm','Biên bao gồm và kết hợp điều kiện'),
('TC11','SC03','BR18','Khoảng giá đảo ngược','min=2000; max=1000','Nhập giá; áp dụng; sắp xếp lại','Giá tối thiểu không được lớn hơn giá tối đa; lọc sai không thay thế bộ lọc đã áp dụng','Phân vùng không hợp lệ'),
('TC12','SC04','BR21 BR22','Cập nhật số lượng và tổng tiền','ID4 đơn giá 3000000; từ 1 lên 2','Login; thêm 1; mở giỏ; sửa 2; cập nhật; tải lại','quantity=2; subtotal=6000000; total=6000000; tải lại vẫn đúng','Luồng cập nhật và lưu dữ liệu'),
('TC13','SC04','BR22','Khóa số lượng ở biên dưới','ID4 đang có 1; nhập 0 và -1','Login; thêm 1; nhập 0/-1; nhấn giảm; cập nhật; tải lại','Ô nhập giữ 1; không giảm dưới 1; dữ liệu vẫn 1 và total=3000000','Biên dưới 1'),
('TC14','SC04','BR22','Số lượng bằng tồn kho','ID4; tồn103; quantity=103','Login; thêm 103; mở giỏ; nhấn tăng','quantity=103; không tăng vượt 103; total=309000000','Biên trên bằng tồn kho103'),
('TC15','SC04','BR22','Khóa số lượng khi nhập vượt tồn kho','ID4 tồn103; nhập104','Login; mở chi tiết; nhập104; nhấn tăng; thêm; mở giỏ','Không còn liên kết quay lại trùng; ô nhập giới hạn103; giỏ quantity=103 và total=309000000','Biên104 > tồn103; chặn tại giao diện'),
('TC16','SC04','BR23','Xóa dòng giỏ','ID4; quantity=1','Login; thêm; mở giỏ; xóa; xác nhận','Không còn dòng ID4; total=0','Luồng xóa'),
('TC17','SC05','BR24 BR25 BR28','Đặt COD và hủy đơn PENDING','ID4; quantity=2; thông tin giao hàng seed','Login; thêm 2; checkout; xác nhận; xem đơn11; hủy; xác nhận; mở giỏ','Đơn11 Chờ xác nhận, quantity=2, total=6000000; sau hủy Đã hủy; giỏ=0','Chuyển trạng thái'),
('TC18','SC06','BR11','Cập nhật tên hồ sơ','Khách QA cập nhật','Login; hồ sơ; sửa tên; lưu; tải lại','Tên điều hướng và input sau tải lại đều Khách QA cập nhật','Lưu dữ liệu'),
('TC19','SC07','BR13 BR14 BR15','Thêm sản phẩm giá biên thấp','CPU Playwright QA; QA; CPU; price=1000; stock=10','Admin; sản phẩm; thêm; nhập; lưu; mở chi tiết101','ID101 đúng tên; price=1000; stock=10; chi tiết công khai tồn tại','Biên hợp lệ 1000'),
('TC20','SC07','BR14','Sửa giá sản phẩm','ID4; price=4500000','Admin; tìm i5-12400f; sửa giá; lưu; mở chi tiết4','Giá quản trị và công khai đều 4500000','Cập nhật'),
('TC21','SC07','BR17','Xóa mềm sản phẩm','ID4','Admin; tìm i5-12400f; xóa; xác nhận; mở chi tiết4','Danh sách tìm kiếm 0 sản phẩm; Không tìm thấy dữ liệu hoặc sản phẩm đã bị xóa','Xóa mềm'),
('TC22','SC07','BR14','Giá dưới biên','Form TC19 nhưng price=999','Admin; thêm sản phẩm; nhập; lưu','Giá phải là số nguyên từ 1000 đến 500000000','Biên 999'),
('TC23','SC08','BR32','Nhập kho tăng tồn','ID4 tồn seed103; quantity=3; unit_cost=1000','Admin; nhập kho; chọn4; nhập; lưu; xem chi tiết4','Phiếu1 quantity=3; unit_cost=1000; tồn kho106','Bảo toàn số lượng'),
('TC24','SC09','BR38 BR39','Báo cáo doanh thu UI','2026-01-01 đến 2026-03-31','Admin; chọn khoảng ngày; xem báo cáo','Tổng22800000; 06/01=4200000 và1đơn; 11/01=18600000 và1đơn','Đối chiếu oracle seed'),
('TC25','SC10','BR09','Khóa và mở khóa','User2 customer1','Admin; người dùng; khóa2; xác nhận; mở khóa2; logout; login customer1','Đã khóa rồi Đang hoạt động; đăng nhập lại thành công Khách hàng 1','Chuyển trạng thái'),
('TC26','SC02','BR02 BR10','API ADMIN chưa login','GET /api/admin/users','Gửi GET khi chưa có cookie','HTTP401; success=false; Bạn chưa đăng nhập','Bảng quyền'),
('TC27','SC11','BR02 BR20','Query số nguyên quá dài','GET /api/products?page= + 5000 chữ số9','Gửi GET','HTTP400; success=false; errors.page=Trang phải là số nguyên từ 1 đến 1000000','Ngoại lệ và vượt miền'),
('TC28','SC02','BR02 BR10','API ADMIN bằng CUSTOMER','Cookie customer1; GET /api/admin/users','Đăng nhập customer; GET danh sách user','HTTP403; Bạn không có quyền thực hiện chức năng này','Bảng quyền'),
('TC29','SC11','BR22','Từ chối bool quantity','POST /api/cart/items {product_id:4,quantity:true}','Dùng cookie customer; POST','HTTP400; errors.quantity=Số lượng phải là số nguyên từ 1 trở lên','Phân vùng kiểu dữ liệu'),
('TC30','SC04','BR21 BR22','API thêm giỏ tính tiền','POST cart/items {product_id:4,quantity:2}','Sau TC29 giỏ rỗng; POST','HTTP201; 1 dòng; quantity=2; subtotal=total=6000000','Luồng hợp lệ'),
('TC31','SC05','BR24 BR25','API checkout và xóa giỏ','Giỏ từ TC30; Khách JMeter; 0912345678; 123 Nguyễn Trãi, Hà Nội','POST /orders; GET /cart','HTTP201; id11; PENDING; total6000000; GET giỏ HTTP200, items=[],total0','Giao dịch'),
('TC32','SC05','BR26','Không nhảy bước','Đơn11 PENDING; target SHIPPING; cookie admin','PUT status; GET đơn11','HTTP409; Không thể chuyển từ Chờ xác nhận sang Đang giao; đơn vẫn PENDING','Chuyển trạng thái không hợp lệ'),
('TC33','SC05','BR27','Xác nhận trừ kho','Đơn11 có2 sản phẩm4; tồn103','PUT CONFIRMED; GET product4','HTTP200 status CONFIRMED; stock101','Bảo toàn tồn kho'),
('TC34','SC05','BR29 BR30','Hủy và hoàn kho một lần','Đơn11 CONFIRMED; tồn101','PUT cancel; GET product4; PUT cancel lần2; GET product4','Lần1 HTTP200 CANCELLED kho103; lần2 HTTP409 Không được hủy đơn ở trạng thái Đã hủy; kho vẫn103','Chuyển trạng thái và lặp thao tác'),
('TC35','SC09','BR38 BR39','API báo cáo chỉ COMPLETED','GET revenue?from=2026-01-01&to=2026-03-31','Dùng cookie admin; GET','HTTP200; đúng2 kỳ: 2026-01-06 revenue4200000 order_count1; 2026-01-11 revenue18600000 order_count1','Oracle seed độc lập'),
('TC36','SC12','BR17 BR20 NFR01','Tải đọc danh mục','10 users; ramp5s; 10 loops; GET products?page_size=12','Server DB tạm sạch; chạy catalog-load.jmx non-GUI; tổng100 samples; thống kê','100 samples; lỗi0%; mỗi response HTTP200 success=true total100 và12items active giá>=1000; p95<=2000ms','Tải đọc với ngưỡng đề xuất trước chạy')]


def main():
    out = ROOT / 'docs/coursework'
    out.mkdir(exist_ok=True)
    scenarios = '# Test scenarios\n\n| Mã | Nhóm | Luồng cần kiểm tra | Test case |\n|---|---|---|---|\n'
    for code, title, flow in SCENARIOS:
        scenarios += f'| {code} | {title} | {flow} | ' + ', '.join(r[0] for r in ROWS if r[1] == code) + ' |\n'
    (out/'TEST_SCENARIOS.md').write_text(scenarios, encoding='utf-8')
    cases = []
    md = '# Test cases\n\nNguồn oracle: `docs/BUSINESS_RULES.md` và hợp đồng UI. Thiết kế được tách khỏi kết quả chạy; không ghi đè expected bằng actual.\n\nNFR01 là mục tiêu đề xuất cho bài tập trên localhost, không phải SLA của khách hàng: tải đọc 10 users × 10 loops, ramp 5s, lỗi 0%, p95 ≤ 2000ms. Không suy rộng thành năng lực production.\n\n'
    for row in ROWS:
        code, sc, br, objective, data, steps, expected, technique = row
        tool = 'Playwright' if int(code[2:]) <= 25 else 'JMeter'
        pre = 'Server QA database tạm; reset trước từng TC; Chromium context mới; dữ liệu seed 4 users, 100 sản phẩm, 10 đơn, 2 đánh giá hợp lệ.' if tool == 'Playwright' else 'Server QA database tạm; functional.jmx chạy tuần tự từ reset. TC30→TC31→TC32→TC33→TC34 dùng chung giỏ/đơn11. Không chạy lẻ sample phụ thuộc.'
        if code == 'TC36':
            pre = 'Server QA database tạm sạch riêng; không chạy Playwright hoặc tác vụ ghi đồng thời; Waitress16threads; ghi cấu hình máy trước chạy.'
        case = dict(id=code, scenario=sc, requirements=br, objective=objective, preconditions=pre, data=data, steps=steps, expected=expected, criteria='Pass khi tất cả assertion nêu trong expected đều đạt; Fail khi có sai khác. Blocked nếu thiếu môi trường/tiền điều kiện; Not run nếu chưa thực thi, ghi rõ lý do.', technique=technique, tool=tool, automation='qa/playwright_suite.py::test_' + code + '_*' if tool == 'Playwright' else 'qa/jmeter/' + ('catalog-load.jmx' if code == 'TC36' else 'functional.jmx') + '::' + code)
        cases.append(case)
        md += f'## {code} {objective}\n\n' + '\n'.join(f'- **{label}:** {case[key]}' for key, label in [('scenario','Scenario'),('requirements','Yêu cầu'),('preconditions','Tiền điều kiện'),('data','Dữ liệu'),('steps','Các bước theo thứ tự'),('expected','Kết quả mong đợi'),('criteria','Tiêu chí'),('technique','Kỹ thuật'),('automation','Tự động hóa')]) + '\n\n'
    (out/'TEST_CASES.md').write_text(md, encoding='utf-8')
    (out/'test-cases.json').write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding='utf-8')
    with (out/'test-cases.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    assert len(cases) == len({c['id'] for c in cases}) == 36


if __name__ == '__main__':
    main()
