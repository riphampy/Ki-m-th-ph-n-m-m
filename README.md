# PC Parts Shop — website phục vụ kiểm thử

Backend Flask + Flask-SQLAlchemy + SQLite, chạy bằng Waitress. Có 36 API nghiệp vụ, session/cookie, Swagger UI chạy từ tài nguyên cục bộ, seed cố định và frontend HTML/CSS/JavaScript thuần. Không dùng Docker, JWT hay CSRF token.

## Bộ bài tập lớn kiểm thử

Xem [docs/coursework/README.md](docs/coursework/README.md): outline theo thang điểm, Test Plan, 13 scenario, 54 test case, mã Playwright/JMeter, hướng dẫn chạy, kết quả và bug report. Bộ mới bổ sung kiểm thử tự động UI/API/tải vào các kiểm tra backend trước đây. Không cần chạy server demo: runner tạo server và database tạm riêng.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -X utf8 -m playwright install chromium
.\.venv\Scripts\python.exe -X utf8 -m qa.run_playwright
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan functional
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan catalog-load
```

Hai lệnh JMeter cần Java và JMeter5.6.3 theo [hướng dẫn](docs/coursework/RUN_GUIDE.md). Chạy lần lượt khi thu thập kết quả chính thức. Không có DOCX: nhóm tự viết nội dung báo cáo theo outline.

## Cài đặt và chạy trên Windows

Cần Python 3.10+ và Git. Mở PowerShell trong thư mục `pc-parts-shop`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Nếu PowerShell không cho kích hoạt venv, không cần thay đổi execution policy:

```powershell
.\.venv\Scripts\python -X utf8 -m pip install -r requirements.txt
.\.venv\Scripts\python run.py
```

`-X utf8` tránh lỗi hiển thị của pip cũ khi đường dẫn Windows có dấu. Server nghe `127.0.0.1:5000`, 16 worker threads. Lần chạy đầu tự tạo `shop.db` và seed; các lần sau giữ nguyên dữ liệu. Dừng bằng Ctrl+C.

- Cửa hàng: http://localhost:5000/
- Swagger UI: http://localhost:5000/apidocs
- Swagger JSON: http://localhost:5000/apispec_1.json
- [Hợp đồng API cho frontend](docs/API.md)
- [Quy tắc nghiệp vụ BR01…](docs/BUSINESS_RULES.md)
- [Kết quả kiểm tra và giới hạn](docs/VERIFICATION.md)

Trong Swagger, gọi `/api/auth/login` trước rồi gọi API cần đăng nhập. Cookie được trình duyệt gửi tự động trên cùng origin. Dùng nhất quán `localhost` hoặc `127.0.0.1`; cookie giữa hai host khác nhau.

## Tài khoản và seed

| Email | Mật khẩu mẫu | Vai trò |
|---|---|---|
| admin@test.com | Admin@123 | ADMIN |
| customer1@test.com | Customer@123 | CUSTOMER |
| customer2@test.com | Customer@123 | CUSTOMER |
| customer3@test.com | Customer@123 | CUSTOMER |

Các mật khẩu trên chỉ là fixture công khai của bài tập. Mật khẩu lưu trong DB dưới dạng hash Werkzeug.

Seed gồm 4 danh mục (ID 1 CPU, 2 RAM, 3 VGA, 4 PSU), mỗi danh mục 25 sản phẩm, 10 đơn ở 5 trạng thái, 2 đánh giá từ đơn hoàn thành. Sản phẩm ID 1/26/51/76 tồn kho 0; ID 2/27/52/77 tồn kho 1; ID 3/28/53/78 tồn kho 5. Giá và biến thể cấu hình là dữ liệu mô phỏng, không phải báo giá/catalog thương mại chính xác. Đơn mẫu có thời gian cố định trong tháng 1–3/2026.

## Reset và tạo đơn mẫu

Mặc định `APP_ENV=test`. Hai API test không yêu cầu đăng nhập:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/test/reset
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/test/seed-orders -ContentType 'application/json' -Body '{"count":20}'
```

Reset xóa toàn bộ dữ liệu nghiệp vụ và seed lại, bao gồm ID cố định; cookie của client gọi reset được xóa. Các client khác nên đăng xuất/đăng nhập lại sau reset. Không gọi reset giữa một bài đo tải; thực hiện ở bước setup. Seed-orders tạo thêm đơn, không reset; thứ tự trạng thái lặp PENDING → CONFIRMED → SHIPPING → COMPLETED → CANCELLED, trừ kho với ba trạng thái giữa. Nếu thiếu kho, toàn bộ yêu cầu rollback.

Để tắt API test:

```powershell
$env:APP_ENV = 'prod'
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python run.py
```

Khi `APP_ENV=prod`, cả hai API trả 404. Không có `SECRET_KEY` thì ứng dụng sinh khóa mới mỗi lần khởi động, các session cũ hết hiệu lực. Không đọc `.env` tự động; đặt biến qua PowerShell. `prod` chỉ là cờ tắt API test, không tự thay đổi/xóa tài khoản mẫu.

## Tóm tắt validation

Chuỗi thông thường được trim hai đầu trước khi kiểm tra; mật khẩu giữ nguyên. Body phải là JSON object, không nhận trường ngoài hợp đồng. Trả lỗi tại trường đầu tiên vi phạm trong `errors`. Số nguyên JSON không chấp nhận chuỗi, bool hay số thực; tham số query số nguyên nhận chuỗi chữ số.

| Trường | Quy tắc |
|---|---|
| Họ tên/người nhận | 2–50 ký tự, không chỉ khoảng trắng |
| Email | Đúng dạng local@domain.tld, tối đa 100, không phân biệt hoa thường, duy nhất |
| Mật khẩu | 8–32; ít nhất một A–Z, a–z, 0–9, ký tự đặc biệt không phải khoảng trắng/chữ/số (underscore được chấp nhận) |
| Điện thoại | Đúng 10 chữ số ASCII, đầu 03/05/07/08/09 |
| Địa chỉ | 10–200 ký tự |
| Tên sản phẩm | 3–100; duy nhất trong cùng danh mục, không phân biệt hoa thường |
| Hãng/mô tả | Hãng bắt buộc 1–50; mô tả 0–1000 |
| Giá/giá nhập | Số nguyên 1.000–500.000.000 VND |
| Tồn kho | Số nguyên 0–9.999 |
| Số lượng giỏ | Số nguyên ≥1; cộng dồn không vượt tồn kho hiện tại |
| Số lượng nhập | 1–1.000; tồn kho sau nhập ≤9.999 |
| Đánh giá | Điểm nguyên 1–5; bình luận 10–500 |
| Phân trang | page ≥1, page_size 1–50, mặc định 12 |
| Kho thấp | stock ≤ threshold, mặc định 5, threshold 0–9.999 |
| Ngày báo cáo | YYYY-MM-DD, ngày có thật, from ≤ to, tính cả hai đầu |

## Luồng nghiệp vụ

| Thao tác | Kết quả |
|---|---|
| Sai mật khẩu 5 lần liên tiếp | Khóa tài khoản, 403; đúng trước lần thứ 5 reset bộ đếm |
| Đặt đơn từ giỏ | Kiểm tra kho, snapshot giá/tên, xóa giỏ, chưa trừ kho |
| PENDING → CONFIRMED | Admin; kiểm tra toàn bộ dòng, trừ kho nguyên tử |
| CONFIRMED → SHIPPING → COMPLETED | Admin; không nhảy bước/đi ngược |
| Customer hủy | Chỉ đơn PENDING của chính mình |
| Admin hủy | PENDING hoặc CONFIRMED; CONFIRMED hoàn kho đúng một lần |
| Xóa sản phẩm | Xóa mềm; API công khai trả 404, đơn cũ giữ snapshot |
| Đánh giá | Một khách hàng/sản phẩm; chỉ được gửi và sửa khi có đơn chứa sản phẩm đã hoàn thành |
| Doanh thu/top sản phẩm | Chỉ đơn COMPLETED; doanh thu theo thời điểm hoàn thành UTC |

Mọi request ghi dữ liệu dùng `BEGIN IMMEDIATE`, giữ khóa ghi trước khi đọc kiểm tra nghiệp vụ. SQLite bật WAL, foreign keys, busy_timeout 30 giây. Khi xung đột nghiệp vụ trả 409, khi DB bận quá thời gian chờ trả 503. Cơ chế khóa dựa trên [giao dịch SQLite](https://www.sqlite.org/isolation.html); Waitress dùng [worker threads](https://docs.pylonsproject.org/projects/waitress/en/stable/api.html).

## Chạy kiểm thử tự động

Chạy các lệnh dưới đây từ thư mục gốc dự án, sau khi tạo `.venv` và cài dependencies kiểm thử theo phần đầu README. Bộ bài tập lớn gồm **54 TC: 43 Playwright, 10 JMeter chức năng và 1 JMeter tải**. Lệnh `unittest discover` chỉ chạy các kiểm thử bổ trợ trong `tests/`, không chạy bộ 54 TC này.

### Playwright — 43 TC giao diện và API

Chạy toàn bộ TC01–TC25 và TC37–TC54:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_playwright
```

Chạy riêng TC12 và hiện trình duyệt khi demo:

```powershell
$env:HEADLESS = '0'
.\.venv\Scripts\python.exe -X utf8 -m qa.run_playwright --case TC12
Remove-Item Env:HEADLESS
```

Mặc định chạy ẩn trình duyệt. Runner tự tạo server và DB tạm, reset dữ liệu trước mỗi TC; không cần chạy `run.py` trước và không xóa `shop.db`. Playwright thao tác/kiểm tra trình duyệt; unittest tổ chức thực thi; runner của nhóm xuất báo cáo HTML.

### JMeter — 10 TC chức năng và 1 TC tải

Cần Java và JMeter 5.6.3 theo [RUN_GUIDE.md](docs/coursework/RUN_GUIDE.md). Chạy lần lượt:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan functional
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan catalog-load --users 10 --loops 10 --ramp 5 --p95-ms 2000
```

`functional` chạy TC26–TC35; `catalog-load` chạy TC36 với 10 người dùng, mỗi người 10 lượt, ramp-up 5 giây và ngưỡng p95 2.000 ms. Runner tự chuẩn bị server và DB tạm riêng. Các TC chức năng có bước chuẩn bị và phụ thuộc dữ liệu, nên chạy cả plan thay vì tách tùy ý từng request.

### Mở báo cáo và minh chứng

Sau mỗi lần chạy, mở đúng thư mục được in sau dòng `Evidence:` trong `qa/results/`:

| Bộ kiểm thử | Tệp cần xem |
|---|---|
| Playwright | `report.html`: trạng thái từng TC, thời gian, liên kết ảnh, trace và đối chiếu JSON |
| Playwright | `TCxx-checks.json`: dữ liệu đối chiếu được helper ghi nhận; không liệt kê đầy đủ mọi assertion trực tiếp |
| Playwright | `TCxx-trace.zip`: mở bằng Playwright Trace Viewer để xem lại diễn biến |
| JMeter | `dashboard/index.html`: thống kê các request và thời gian phản hồi |
| JMeter | `results.json`: trạng thái theo mã TC; `samples.jtl` và `jmeter.log`: minh chứng chi tiết |

Không sửa minh chứng cũ bằng tay. Mỗi lần chạy tạo thư mục mới; kết quả trong [RESULTS.md](docs/coursework/RESULTS.md) là bộ kết quả đã chọn lưu, không tự đổi theo mỗi lần demo. Số request JMeter khác số TC; thời gian chạy toàn runner khác thời gian phản hồi API.

### Kiểm thử bổ trợ bằng unittest

Chạy 14 kiểm thử backend và 4 kiểm tra cơ chế ghi minh chứng, **không cộng vào tổng 54 TC**:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -v
```

Chỉ chạy smoke test backend:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest tests.test_backend.BackendTests.test_smoke_register_checkout_confirm_cancel -v
```

Các kiểm thử backend dùng DB tạm, bao phủ đăng ký → đăng nhập → giỏ → đặt đơn → xác nhận → trừ kho → hủy → hoàn kho, validation, phân quyền, báo cáo, reset, API prod và 100 request HTTP qua Waitress. Test đồng thời xác nhận 2 đơn tranh 1 sản phẩm kiểm tra không bán quá kho. Request ghi SQLite được tuần tự hóa; kết quả thử 100 request không phải cam kết throughput cho mọi kịch bản.

Xem [hướng dẫn chạy chi tiết](docs/coursework/RUN_GUIDE.md), [liên kết TC với mã kiểm thử](docs/coursework/TRACEABILITY.md) và [locator giao diện](docs/UI_LOCATORS.md).

## Cấu trúc

```text
app/                 Models, validators, auth, catalog, orders, inventory, reviews, reports
app/seed.py          Seed/reset cố định
app/api_docs.py      Hợp đồng Swagger và dữ liệu sinh tài liệu API
frontend/            14 trang HTML, CSS/JS dùng chung
scripts/export_api.py Sinh lại docs/API.md và docs/openapi.json
tests/               Kiểm thử backend và cơ chế ghi minh chứng (bổ trợ)
qa/                  Bộ Playwright/JMeter, runner và tổng hợp kết quả
qa/results/          Kết quả từng lần chạy tại máy (không commit)
qa/evidence/         Minh chứng các lần chạy đã chọn lưu
docs/coursework/     Test Plan, scenario, TC, kết quả, bug report, hướng dẫn chạy
docs/                API, BUSINESS_RULES, VERIFICATION
run.py               Waitress cổng 5000
```

## Đưa lên GitHub

Repository đã cấu hình origin: https://github.com/riphampy/Ki-m-th-ph-n-m-m . Nhánh chính `main`. Sau khi rà soát và commit thay đổi cần đưa lên:

```powershell
git push origin main
```

Không commit `.venv`, `shop.db`, `.env`, mật khẩu thật hoặc token.

## Giả định đã chốt

- Đăng ký yêu cầu đủ họ tên, email, mật khẩu, điện thoại, địa chỉ; cập nhật hồ sơ/sản phẩm cho phép cập nhật từng phần.
- Tên sản phẩm đã xóa mềm vẫn chiếm khóa duy nhất trong danh mục.
- Mọi timestamp và nhóm ngày/tháng báo cáo dùng UTC; kỳ không có doanh thu không xuất hiện trong response.
- Sản phẩm bị xóa sau khi đặt đơn: admin không thể xác nhận, nhưng có thể hủy PENDING; nếu đã xác nhận vẫn chuyển trạng thái/hoàn kho được.
- Nếu admin đã nhập/điều chỉnh kho sát 9.999 làm hoàn kho vượt trần, hủy trả 409 và giữ nguyên toàn bộ; cần điều chỉnh kho trước khi hủy.
- Giỏ chứa sản phẩm đã xóa vẫn hiển thị `is_active=false` để frontend cho phép xóa; không thể cập nhật số lượng hoặc đặt hàng dòng đó.

## Giao diện frontend

Không cần Node.js, npm hoặc build step để sử dụng. Flask phục vụ trực tiếp `frontend/`; chỉ chạy `python run.py` rồi mở http://localhost:5000/.

| Đường dẫn | Chức năng | Quyền |
|---|---|---|
| /index.html (hoặc /) | Tìm/lọc/sắp xếp/phân trang sản phẩm | Công khai |
| /product.html?id=4 | Chi tiết, thêm giỏ, xem/viết/sửa/xóa đánh giá | Công khai; thao tác tùy vai trò |
| /login.html | Đăng nhập | Công khai |
| /register.html | Đăng ký customer | Công khai |
| /cart.html | Cập nhật giỏ, xóa dòng/toàn bộ | CUSTOMER |
| /checkout.html | Thông tin người nhận, COD, đặt hàng | CUSTOMER |
| /orders.html | Đơn hàng của tôi | CUSTOMER |
| /order-detail.html?id=1 | Snapshot đơn, hủy hoặc chuyển trạng thái | Chủ đơn hoặc ADMIN |
| /profile.html | Hồ sơ và đổi mật khẩu | Đăng nhập |
| /admin/index.html | Doanh thu ngày/tháng, top 10, tồn kho thấp | ADMIN |
| /admin/products.html | Thêm/sửa/xóa mềm sản phẩm | ADMIN |
| /admin/inventory.html | Tạo phiếu nhập và xem lịch sử | ADMIN |
| /admin/orders.html | Lọc đơn, xác nhận/giao/hoàn thành/hủy | ADMIN |
| /admin/users.html | Khóa/mở khóa customer | ADMIN |

- [Danh mục đầy đủ data-testid theo trang](docs/UI_LOCATORS.md).
- [Định hướng giao diện](docs/FRONTEND_DESIGN.md).
- API được gọi bằng fetch với credentials=same-origin. Không lưu cookie/token/mật khẩu trong localStorage. SessionStorage chỉ giữ thông báo qua chuyển trang.
- Thông báo API và lỗi từng trường giữ nguyên message/errors từ server. Form dùng novalidate để không chặn kiểm thử biên bằng validation native.
- Riêng nhập lại mật khẩu mới được so sánh ở frontend vì backend không có trường này.
- Toast không tự ẩn; có nút Đóng. Xóa/hủy/khóa dùng dialog HTML; loading hiện trong suốt các request đang chờ.
- Ngày giờ hiển thị theo giờ Việt Nam; khoảng báo cáo vẫn tính theo UTC. Dashboard mặc định từ 01/01 năm hiện tại đến hôm nay.
- Minh họa linh kiện là SVG theo danh mục, không phải ảnh model thực; không tải ảnh/font ngoài.
- Đã kiểm tra thủ công bằng trình duyệt các luồng chính; bộ Playwright bổ sung sau đó ở `qa/playwright_suite.py`, kết quả ở `docs/coursework/RESULTS.md`.
- Dữ liệu kiểm tra giao diện đã tạo tài khoản `frontend.qa.20261111@test.com`, đơn #11 (hủy), đơn #12 (hoàn thành), phiếu nhập #1 và sản phẩm #101 (đã xóa mềm). Có thể gọi API reset theo phần trên để trở về seed chuẩn trước bài test; không reset tự động sau khi kiểm tra để tránh xóa dữ liệu người dùng.
