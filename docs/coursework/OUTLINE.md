# Outline báo cáo bài tập lớn

Đề tài: Kiểm thử và đảm bảo chất lượng website bán linh kiện máy tính PC Parts Shop.

Đây là dàn ý để nhóm tự viết nội dung. Không coi phân công/tiến độ đề xuất là lịch sử công việc đã thực hiện. Điền tên trường, học phần, lớp, giảng viên, nhóm, thành viên và MSSV trước khi nộp. Thời hạn theo đề: tuần 17; báo cáo sau khi nộp bản mềm ít nhất 3 ngày, nhóm đối chiếu lịch chính thức.

## Phần đầu

- Trang bìa và danh sách thành viên.
- Bảng phân công có người phụ trách, sản phẩm bàn giao và phần đóng góp thực tế.
- Mục lục tự động theo Heading 1–3; danh mục bảng/hình nếu cần.

## 1 Giới thiệu đề tài và hệ thống

### 1.1 Đề tài và lý do lựa chọn — 0,5 điểm

Viết lý do chọn bán linh kiện và rủi ro cần kiểm thử: sai tiền giỏ hàng, trừ kho sai, hủy đơn hoàn kho nhiều lần, truy cập trái quyền. Giải thích kiểm thử phát hiện sai khác; QA còn bao gồm quy tắc nghiệp vụ, kế hoạch, quản lý dữ liệu và hồi quy sau sửa lỗi. Dẫn nguồn lý thuyết [1], không khẳng định test Pass chứng minh không còn lỗi.

### 1.2 Mô tả hệ thống — 0,5 điểm

Nêu khách chưa đăng nhập, CUSTOMER, ADMIN. Tóm tắt kiến trúc HTML/CSS/JS → Flask API → SQLite. Lập bảng chức năng: đăng ký, đăng nhập, phân quyền, CRUD sản phẩm, tìm kiếm/lọc, cập nhật giỏ/hồ sơ, đơn hàng, nhập kho, báo cáo doanh thu. Nêu xóa sản phẩm là xóa mềm; chỉ thanh toán COD; kho trừ khi CONFIRMED. Dùng `../BUSINESS_RULES.md` làm nguồn quy tắc, không tự thêm chức năng website chưa có.

## 2 Cơ sở lý thuyết

Chương1–2 cùng đáp ứng mục1 của đề (1,5điểm); phần lựa chọn công cụ ở2.6 đáp ứng0,5điểm. Không tính thêm điểm vì tách chương.

### 2.1 Vòng đời phát triển phần mềm

Giới thiệu SDLC và Waterfall ngắn gọn; liên hệ vai trò kiểm thử. Không khẳng định nhóm thực hiện Waterfall nếu không có bằng chứng.

### 2.2 Kiểm thử và đảm bảo chất lượng phần mềm

Khái niệm kiểm thử, chất lượng, SQA và quan hệ giữa chúng; dẫn nguồn lý thuyết [1].

### 2.3 Nguyên tắc, cấp độ và loại kiểm thử

Nguyên tắc; đơn vị/tích hợp/hệ thống/chấp nhận; chức năng/phi chức năng; phạm vi UI/API/tải của đề tài.

### 2.4 Vòng đời kiểm thử STLC

Phân tích yêu cầu, lập kế hoạch, thiết kế test case, chuẩn bị môi trường, thực thi và kết thúc; nêu đầu ra từng bước.

### 2.5 Kỹ thuật thiết kế

Hộp đen/trắng/xám; tập trung phân vùng tương đương, giá trị biên và chuyển trạng thái. Ví dụ tồn20: số lượng0,1,20,21; giỏ cộng dồn; đánh giá theo PENDING/CONFIRMED/SHIPPING/COMPLETED/CANCELLED. Không dùng biên10/11 cũ.

### 2.6 Kiểm thử tự động và công cụ

Playwright Python + unittest cho UI/API, JMeter cho HTTP chức năng và tải. Nêu lý do lựa chọn, assertion và chỉ số p95/tỷ lệ lỗi; phiên bản thực tế và kết quả nằm Chương4. Tham khảo [2][3][4].

## 3 Lập kế hoạch kiểm thử — 2,5 điểm

### 3.1 Test Plan — 0,5 điểm

Tóm tắt `TEST_PLAN.md`: mục tiêu, trong/ngoài phạm vi, môi trường, tài khoản, dữ liệu, quy trình, trách nhiệm, tiến độ 14 ngày và exit criteria. Phân biệt kế hoạch dự kiến với việc thực tế đã làm.

### 3.2 Test Scenario — 0,5 điểm

Đưa bảng SC01–SC13 từ `TEST_SCENARIOS.md`. Giải thích luồng mua hàng SC04→SC05 và phân quyền SC02. Thêm SC13 đánh giá sau mua hàng. Mỗi SC phải liên kết được TC; dùng TRACEABILITY.md.

### 3.3 Test Case — 1,5 điểm

Dùng `TEST_CASES.md` hoặc `test-cases.csv` làm phụ lục. Trình bày vài case tiêu biểu trong thân bài: TC12 số lượng/thành tiền, TC13/14/15 biên, TC32 chuyển trạng thái sai, TC34 hoàn kho một lần. Mỗi case có mã, mục tiêu, điều kiện, dữ liệu, bước, expected cụ thể, Pass/Fail, SC và BR. Mô tả cách chọn dữ liệu trước chạy. Liên kết BR→SC→TC→hàm/sample→minh chứng.

### 3.4 Liên kết yêu cầu và kiểm thử

Dùng TRACEABILITY.md để liên kết BR/UI/NFR → SC → TC → mã tự động hóa → RESULTS.md. Phần này hỗ trợ truy vết, không cộng thêm điểm ngoài thang đề.

## 4 Thực hiện kiểm thử — 3,0 điểm

### 4.1 Chuẩn bị — 0,5 điểm

Dùng `RUN_GUIDE.md`, ghi đúng phiên bản trong `environment.json` của lần chạy. Chụp cấu hình trình duyệt/công cụ khi cần. Giải thích server và DB tạm, reset từng case Playwright, chạy JMeter tuần tự. Đưa lệnh đủ để máy khác chạy lại.

### 4.2 Thực hiện tự động — 1,5 điểm

Trình bày mã assertion TC12: kiểm tra quantity=2 và subtotal/total=6.000.000, tải lại vẫn giữ. Trình bày JMeter Cookie Manager, HTTP Request, JSR223 Assertion và expected negative status. Chụp cây test plan JMeter, kết quả Playwright và dashboard thực tế. Không dùng ảnh thao tác thay thế assertion.

### 4.3 Ghi nhận kết quả — 0,5 điểm

Dùng `RESULTS.md` và `results.csv` sau lần chạy được chọn. Ghi Pass/Fail/Blocked/Not run, actual và evidence cho từng TC. Tỷ lệ đạt = Pass/(Pass+Fail); báo riêng số chưa chạy/bị chặn. Phân biệt 54 test case với số HTTP samples và số lần chạy lại. Dùng `BUG_REPORT.md` cho lỗi thật và các vấn đề kịch bản/môi trường; giữ lần chạy trước và sau sửa.

### 4.4 Đánh giá công cụ — 0,5 điểm

Dựa trên thời gian và vấn đề thực tế: Playwright cần chờ UI, locator và profile browser; JMeter có JTL/dashboard nhưng phải tự kiểm tra JSON. Ghi p95, tải, ramp, số mẫu và môi trường cùng nhau. Không so sánh nhanh hơn kiểm thử thủ công khi chưa đo cùng phạm vi. Chưa chạy lại nhiều lần thì không khẳng định ổn định tuyệt đối.

## 5 Kết luận và hướng phát triển — 1,0 điểm

### 5.1 Kết quả và giới hạn — 0,5 điểm

Tóm tắt nhóm chức năng và kết quả thật; lỗi đã sửa; phạm vi còn thiếu như trình duyệt khác, responsive/mobile, kiểm thử bảo mật chuyên sâu, tải ghi kéo dài. 100 request đọc localhost không chứng minh 100 người dùng đồng thời hay năng lực production.

### 5.2 Hướng cải tiến — 0,5 điểm

Gắn từng đề xuất với giới hạn: thêm biên mật khẩu/địa chỉ/giá, mở rộng dữ liệu biên đánh giá và đổi mật khẩu UI, test đa trình duyệt; thử tải có thời gian giữ tải, dữ liệu lớn hơn; chạy CI, reset dữ liệu, cập nhật locator theo hợp đồng.

## Chuẩn bị trình bày — 2,0 điểm tại buổi báo cáo

- Demo 0,5: theo `DEMO.md`, chạy TC12 có trình duyệt; chỉ ra assertion; chạy JMeter functional; mở HTML/JTL và diễn giải mã lỗi mong đợi.
- Trả lời 1,5: mỗi người giải thích phần mình thực hiện, oracle, lựa chọn dữ liệu, lỗi đã phát hiện và hạn chế. Nhóm phân công lại theo người thật; không dùng phần việc đề xuất như bằng chứng đóng góp.

## Tài liệu tham khảo và phụ lục

[1] ISTQB, CTFL Syllabus v4.0.1, mục 1 về kiểm thử, 4.2 về kỹ thuật hộp đen: https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf

[2] Playwright Python, Installation và Assertions: https://playwright.dev/python/docs/intro ; https://playwright.dev/python/docs/test-assertions

[3] Python 3.11, unittest: https://docs.python.org/3.11/library/unittest.html

[4] Apache JMeter, Getting Started, Component Reference và dashboard: https://jmeter.apache.org/usermanual/get-started.html ; https://jmeter.apache.org/usermanual/component_reference.html ; https://jmeter.apache.org/usermanual/generating-dashboard.html

[5] Quy tắc nghiệp vụ của dự án: `docs/BUSINESS_RULES.md`; mã nguồn https://github.com/riphampy/Ki-m-th-ph-n-m-m (nhóm ghi commit đã dùng).

Ghi ngày truy cập nguồn và định dạng trích dẫn nhất quán. Phụ lục: case catalog, nguồn Playwright/JMX, hướng dẫn, kết quả, bug report. Đánh số Bảng 3.1, Hình 4.1… và dẫn chiếu trong nội dung.
