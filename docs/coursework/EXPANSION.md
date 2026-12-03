# Mở rộng bộ kiểm thử ngày 03/12/2026

## Kết quả và phạm vi

18 TC mới (TC37–TC54) đều Pass ngay lần chạy đầu. Chạy cùng25 TC Playwright cũ được43/43 Pass. JMeter chức năng và tải được chạy mới sau Playwright:10/10 TC API,1/1 TC tải đạt. Tổng54 TC:54 Pass,0 Fail,0 Blocked,0 Not run; tỷ lệ Pass/(Pass+Fail)=54/54=100%. Không kết luận toàn bộ hệ thống không còn lỗi.

- Playwright: [báo cáo HTML](../../qa/evidence/20261203T064817626248Z/playwright/report.html), [log](../../qa/evidence/20261203T064817626248Z/playwright/console.log), [môi trường](../../qa/evidence/20261203T064817626248Z/playwright/environment.json).
- JMeter chức năng:19 mẫu HTTP bao gồm3 mẫu thiết lập,0 lỗi;20,971giây toàn bộ runner.
- JMeter tải:10 người dùng ảo, ramp5giây,10 vòng/người;100 mẫu,0 lỗi;p95=16ms so với ngưỡng2000ms đã chốt;25,620giây toàn bộ runner. Thời gian runner gồm khởi động Java và xuất báo cáo, khác thời gian phản hồi.
- Playwright:43 TC chạy57,326giây theo unittest. Thời gian toàn runner xem environment.json; chỉ có một lần chạy đầy đủ lần này, chưa đo tính ổn định dài hạn.
- Các run dùng DB tạm; không reset dữ liệu shop.db. Lượt mới không phát hiện sai khác; không tạo thêm bug giả. BUG01 và lỗi kịch bản cũ vẫn được giữ dưới dạng lịch sử trong BUG_REPORT.md và các archive trước.

## Đối chiếu thay đổi với test

| Phạm vi | Quy tắc | Test |
|---|---|---|
| Đánh giá chỉ sau đơn hoàn thành, đúng khách và sản phẩm | BR35, BR36 | TC37–TC45 |
| Chỉ tính điểm và hiển thị đánh giá hợp lệ | BR37 | TC46 |
| Cộng dồn, tồn kho giảm và hết hàng | BR21, BR22, BR24, BR25 | TC47–TC49 |
| Banner theo danh mục và cuộn khi chuyển trang | UI03, UI04 | TC50–TC51 |
| Bộ lọc quản trị kết hợp, sai khoảng và xóa lọc | BR18, UI01, UI05 | TC52–TC54 |
| Định dạng giá, thời điểm áp dụng ở cửa hàng | BR18, BR19, UI01, UI02 | TC10–TC11 đã cập nhật, không đếm thành TC mới |

SC13 được thêm cho đánh giá sau mua hàng; SC03, SC04, SC07 được mở rộng. Hiện có13 scenario,54 test case. Xem [bảng liên kết](TRACEABILITY.md), [test case đầy đủ](TEST_CASES.md) và [kết quả từng TC](RESULTS.md).

## Minh chứng và cách đếm

TC39 có3 bộ dữ liệu PENDING/CONFIRMED/SHIPPING, vẫn tính1TC; TC50 và TC51 cũng kiểm tra nhiều lựa chọn/hướng trong1TC. TC37–TC54 kết hợp UI và API trực tiếp bằng Playwright, không coi việc chỉ ẩn nút là đủ bảo vệ nghiệp vụ.

Mỗi TC có PNG, DOM HTML, traceZIP và trạng thái trong results.json. Với TC mới, mở TCxx-checks.json để xem request, response, HTTP và các phép đối chiếu actual/expected. Ảnh cuối TC39 chỉ thể hiện trạng thái cuối; checks/trace chứa các bước trước đó. Không cộng14 phương thức unittest backend bổ trợ vào54TC.

TC45/TC46 tạo dữ liệu lịch sử trực tiếp trong DB tạm: một đánh giá1sao không có đơn hoàn thành. Fixture được ghi trong checks.json; không bổ sung endpoint chèn dữ liệu vào website. TC46 còn có người mua hợp lệ5sao, expected trung bình5 và chỉ1 đánh giá công khai, DB vẫn giữ2 bản ghi.

Không có TC hoàn tiền qua giao diện/API vì ứng dụng chưa có quy trình hoàn tiền. Không tuyên bố đã kiểm thử tính năng đó.

## Phiên bản được kiểm thử

Commit nền: `7606465a2bfba81855fe58a74bfa233c1ca628ce`. Phiên bản thực thi còn có các thay đổi cục bộ; không dùng riêng mã commit nền để mô tả nguồn đã kiểm thử. Các thay đổi frontend/admin và CSS có sẵn trước lượt này được giữ nguyên.

[Snapshot mã nguồn](../../qa/evidence/20261203T064817626248Z/source-snapshot.zip) và [manifest SHA256](../../qa/evidence/20261203T064817626248Z/source-manifest.json) lưu phiên bản phục vụ tái hiện. Mã Python/JavaScript trong environment.json được kiểm tra trùng SHA256 trước khi đóng gói. Snapshot không chứa database, tài khoản cá nhân, bộ công cụ cài đặt hoặc cache.

## Dùng để viết báo cáo

- Chương3: TEST_PLAN, TEST_SCENARIOS, TEST_CASES, TRACEABILITY và BR/UI trong BUSINESS_RULES.
- Chương4: RUN_GUIDE, RESULTS, BUG_REPORT, ảnh/trace/checks/JTL/dashboard theo đúng run được chọn.
- Chương5: phạm vi đã đạt và giới hạn localhost, Chromium một phiên bản, dữ liệu seed nhỏ, tải đọc ngắn; đề xuất dựa trên các giới hạn này.
- OUTLINE đã được đồng bộ bố cục5 chương. Phân công là đề xuất; từng thành viên cần tự đọc hiểu/chạy lại và ghi đúng phần việc thực tế.
