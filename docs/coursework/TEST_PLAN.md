# Test Plan TP01

## Mục tiêu và cơ sở

Xác minh chức năng tối thiểu của đề BTL và các rủi ro giao dịch quan trọng bằng kiểm thử tự động có assertion. Oracle là BR01–BR46 và UI01–UI05 trong `docs/BUSINESS_RULES.md`, nội dung UI trong hợp đồng locator và dữ liệu seed cố định. Mục tiêu tải NFR01 đề xuất trước chạy: 10 virtual users, ramp5s, 10 vòng/người, 100 GET danh mục, lỗi0% và p95≤2000ms. Nhóm xác nhận mục tiêu này trong báo cáo; không gọi đó là SLA khách hàng.

## Phạm vi

Trong phạm vi: 43 ca Playwright UI/API TC01–TC25 và TC37–TC54 và 10 ca API JMeter TC26–TC35; TC36 đo tải đọc. Thêm SC13 đánh giá sau mua hàng, quyền tạo/sửa và điểm trung bình hợp lệ. Bao gồm đăng nhập, đăng ký, phân quyền, thêm/sửa/xóa sản phẩm, tìm kiếm/lọc, giỏ hàng, checkout/hủy, hồ sơ, nhập kho, doanh thu, khóa/mở khóa. Bộ backend cũ được chạy hồi quy bổ trợ và không cộng 14 test methods của nó vào tổng 54 TC.

Ngoài phạm vi bộ 54 TC: thanh toán online (không có chức năng), email thật, kiểm thử xâm nhập, nhiều trình duyệt/điện thoại, tải ghi lâu dài, hạ tầng production, toàn bộ biên dữ liệu. Đổi mật khẩu và tranh chấp kho đã có một số test backend nhưng chưa nằm trong Playwright/JMeter catalog này. Không tuyên bố bao phủ tất cả website.

## Môi trường và dữ liệu

- Windows, Python3.11, dependency theo `requirements-test.txt`; Playwright1.65.2, Chromium do Playwright cài đặt; Java17, JMeter5.6.3. Phiên bản thực tế ghi trong mỗi `environment.json`.
- Waitress16threads, Flask/SQLite WAL. Mỗi runner tạo server127.0.0.1 cổng tự chọn và DB tạm riêng; không truy cập `shop.db` hay website cổng5000.
- Playwright reset seed trước từng TC, browser context mới; không chạy parallel các TC trên cùng DB.
- JMeter functional một thread/một vòng, reset đầu test plan. Các bước giỏ/đơn có phụ thuộc được ghi trong catalog. JMeter tải dùng server sạch riêng, không reset trong mỗi request.
- Admin `admin@test.com / Admin@123`; khách `customer1@test.com / Customer@123`. Tài khoản thử đăng ký `ui.qa@test.com / Testing@123` chỉ nằm trong DB tạm.
- Seed100 sản phẩm,4users,10đơn,2review hợp lệ. Product4 giá3.000.000,tồn103; product5 giá3.400.000. Hai đơn COMPLETED cho doanh thu22.800.000 trong quý1/2026.

## Quy trình

1. Nhóm duyệt phạm vi, quy tắc, expected, dữ liệu và mã TC trước lần chạy chấm chính thức.
2. Cài môi trường; chạy một ca Playwright và JMeter functional để kiểm tra công cụ. Lỗi browser/Java/locator ghi riêng.
3. Chạy đầy đủ Playwright; chạy JMeter functional; sau đó chạy tải để tránh nhiễu giữa các công cụ.
4. Lưu thư mục run riêng; phân tích assertion và lỗi; không xóa lần thất bại để thay bằng lần đạt.
5. Ghi bug của ứng dụng bằng bước tái hiện/expected/actual/môi trường; sửa và chạy lại case lỗi cùng hồi quy liên quan.
6. Chọn rõ run làm kết quả cuối; tổng hợp theo TC không đếm trùng lần chạy; so sánh trước/sau nếu có.
7. Nhóm tự viết báo cáo và diễn tập demo trên máy trình bày.

## Phân công nhóm ba người

| Thành viên | Trách nhiệm | Sản phẩm |
|---|---|---|
| Hiển — nhóm trưởng, phụ trách kỹ thuật | Chốt yêu cầu/kế hoạch; hướng dẫn môi trường; phụ trách TC26–TC35, bug/retest; duyệt assertion và tổng hợp kết quả | Test Plan; kiểm thử API; bug report; bảng kết quả cuối; phần báo cáo 3.1, 4.3, 5 |
| Trúc — thiết kế kiểm thử và Playwright | Rà soát SC01–SC10, TC01–TC25; chạy và giải thích Playwright; thu thập ảnh/log; biên tập báo cáo | Scenario/case UI; minh chứng Playwright; phần báo cáo 1.1–1.2, 3.2–3.3, phần Playwright của 4.1–4.2 và 4.4 |
| Châu — JMeter tải đọc và tài liệu công cụ | Phụ trách SC12/TC36 theo JMX có sẵn; cấu hình workload đã chốt; chạy, lưu JTL/dashboard; đọc số liệu | Minh chứng TC36; bảng thông số và kết quả tải; phần báo cáo 2.6 cùng phần JMeter tải của 4.1–4.2 và 4.4 |

Hiển rà soát kỹ thuật phần Trúc và Châu; Trúc kiểm tra tính đầy đủ của bảng kết quả và tài liệu Hiển. Châu tự chạy và giải thích bài tải; Hiển hỗ trợ lỗi cài đặt/Java hoặc sửa Groovy phức tạp. Chi tiết đầu việc, mốc bàn giao và nghiệm thu trong [PHAN_CONG.md](PHAN_CONG.md). Đây là phân công dự kiến, không phải xác nhận đóng góp đã hoàn thành.

## Tiến độ hai tuần đề xuất

| Ngày tương đối | Công việc | Đầu ra kiểm tra được |
|---|---|---|
| 1 | Xác định yêu cầu và rủi ro | BR/phạm vi được nhóm duyệt |
| 2 | Chọn công cụ, cài môi trường | Lệnh chạy thử và phiên bản |
| 3–4 | Viết SC và TC, dữ liệu/expected | Mỗi TC đủ trường; SC có mã |
| 5–6 | Xây Playwright, rà locator/assertion | Chạy được case UI tiêu biểu |
| 7 | Chạy UI đầy đủ, phân loại lỗi | Báo cáo và ảnh theo TC |
| 8–9 | Xây JMeter API và tải | JMX có assertion, tải chốt trước chạy |
| 10 | Chạy API và tải | JTL/dashboard, môi trường và thông số |
| 11 | Tái hiện và sửa lỗi | Bug report, bản sửa |
| 12 | Retest/hồi quy | Kết quả trước/sau, traceability |
| 13 | Viết và rà báo cáo | Phần1–4, phụ lục, trích dẫn |
| 14 | Demo và hỏi đáp nội bộ | Chạy lại được, mọi người trả lời được |

Nhóm gắn ngày cụ thể theo lịch học; bảng này không chứng minh đã làm việc đủ14ngày.

## Tiêu chí bắt đầu và hoàn thành

Bắt đầu khi chạy được app, fixture seed đúng, browser/Java/JMeter sẵn sàng và TC có expected đã duyệt.

Hoàn thành thực thi khi 36/54 TC có trạng thái nhất quán, actual và đường dẫn minh chứng; Blocked/Not run phải ghi nguyên nhân. Không có TC thiếu trạng thái. Mọi Fail được phân loại lỗi app/kịch bản/môi trường. Bug đã sửa phải liên kết retest. Chạy lại demo được trên máy nhóm.

Mục tiêu chấp nhận chức năng: không còn lỗi chưa xử lý làm sai quyền, số tiền hoặc tồn kho trong phạm vi đã kiểm thử; nếu chưa đạt vẫn báo cáo Fail trung thực. TC36 đạt khi đủ100samples, lỗi0 vàp95≤2000ms. Không đổi ngưỡng sau chạy để làm kết quả Pass.

Thống kê: Pass/(Pass+Fail); Blocked/Not run báo riêng. Một TC JMeter có nhiều sample chỉ tính một lần; mọi sample của TC phải đạt. Ghi riêng lần chạy trước/sau, không cộng thành số TC mới.

## Rủi ro thực hiện

Thiếu mạng tải Chromium: cài browser trước buổi demo bằng `python -m playwright install chromium`. Đường dẫn Windows có dấu với Java: runner dùng đường dẫn tương đối. Locator đổi: cập nhật theo UI_LOCATORS, giữ nguyên oracle nghiệp vụ. Máy bị tải nền: chạy lại workload đã chốt, giữ log và nêu điều kiện. Không reset server demo đang chứa dữ liệu người dùng.

Bổ sung phân công: Hiển phụ trách TC37–TC49 (quyền đánh giá, API và dữ liệu cũ); Trúc phụ trách TC50–TC54 và phối hợp phần UI của TC37–TC49; Châu tiếp tục TC36. TC39 có ba trạng thái đầu vào nhưng chỉ tính một test case.
