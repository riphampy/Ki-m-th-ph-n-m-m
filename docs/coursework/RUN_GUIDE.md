# Hướng dẫn chạy Selenium và JMeter

Chạy các lệnh PowerShell từ thư mục `pc-parts-shop`. Không cần chạy `run.py`: hai runner tự mở Waitress ở cổng trống và DB tạm, sau đó dọn tài nguyên. Dữ liệu website đang dùng ở cổng5000 không bị reset. Không chạy tải cùng lúc Selenium khi lấy số liệu chính thức.

## 1 Cài đặt một lần

Yêu cầu Python3.11, Java17, JMeter5.6.3. Chrome và ChromeDriver được Selenium Manager tìm/tải phiên bản tương thích ở lần đầu, cần mạng. Ghi phiên bản thực tế từ file môi trường vào báo cáo; bộ này đã được xây với Selenium4.52.0.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install -r requirements-test.txt
java -version
```

Nếu `.venv` đã có, bỏ lệnh tạo môi trường. Không cần activate nên tránh lỗi ExecutionPolicy.

Tải bản binary ZIP từ https://jmeter.apache.org/download_jmeter.cgi, kiểm tra SHA512 theo trang Apache, giải nén vào `.tools` để có `.tools/apache-jmeter-5.6.3/bin/ApacheJMeter.jar`. Máy hiện tại đã có công cụ trong `.tools`; thư mục này không được commit vì là dependency tải ngoài.

Nếu JMeter đặt nơi khác, thêm `--jmeter-home 'C:\Tools\apache-jmeter-5.6.3'` vào lệnh runner. Dùng đường dẫn công cụ không dấu nếu Java trên máy bị lỗi mã hóa. Selenium Manager có thể cần tải browser/driver vài phút ở lần đầu. Khi offline, chuẩn bị cache trước hoặc dùng Chrome đã cài với `$env:CHROME_BINARY='C:\...\chrome.exe'` và driver tương thích trên PATH.

## 2 Selenium

Chạy toàn bộ 25 TC UI, mặc định Chrome headless, cửa sổ1440×1000:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_selenium
```

Demo có cửa sổ và chạy riêng TC12:

```powershell
$env:HEADLESS='0'
.\.venv\Scripts\python.exe -X utf8 -m qa.run_selenium --case TC12
Remove-Item Env:HEADLESS
```

Runner tạo `qa/results/selenium-<UTC timestamp>/` với:

- `report.html`: bảng kết quả và liên kết ảnh.
- `results.json`, `results.csv`: trạng thái, actual assertion, thời gian và chi tiết lỗi.
- `TCxx.png`, `TCxx.html`: screenshot và DOM lúc kết thúc case, cả khi Fail nếu browser vẫn chạy.
- `console.log`: unittest trace và lỗi; `environment.json`: phiên bản, commit nền và SHA256 nguồn đang chạy. SHA dùng để phân biệt thay đổi chưa commit.

Mỗi TC dùng browser profile mới, reset DB tạm rồi thao tác UI thực. Login trong test cũng qua UI. API reset chỉ chuẩn bị dữ liệu; không dùng API để thay thế bước giỏ/checkout cần kiểm tra. Các ngày báo cáo gán vào input ngày bằng WebDriver JavaScript để tránh phụ thuộc định dạng ngày của Windows; click submit và kiểm tra kết quả vẫn qua UI. Helper dùng explicit waits, không sleep cố định để giả lập thành công. Popup lưu/kiểm tra mật khẩu bị tắt trong profile test để không chặn thao tác.

Ví dụ assertion TC12 nằm trong `qa/selenium_suite.py`: sau cập nhật số lượng kiểm tra thành tiền và tổng6.000.000, refresh rồi kiểm tra quantity2 và total6.000.000. Không chỉ click rồi kết thúc.

## 3 JMeter API chức năng

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan functional
```

Chạy10TC TC26–TC35, tổng19HTTP samples gồm3sample SETUP. Các bước của TC31/32/33/34 có nhiều request. Cookie Manager giữ session giữa login và request, mỗi virtual user có cookie riêng. Functional phải giữ1thread/1loop vì dùng đơn11 và luồng phụ thuộc.

Mỗi HTTP sampler có JSR223 Assertion bằng Groovy: kiểm tra HTTP status, JSON `success`, dữ liệu/thông báo cụ thể. Với case âm, HTTP400/401/403/409 là expected; sau khi tất cả assertion đạt, `prev.setSuccessful(true)` đánh dấu sample đạt. Điều này **không đổi JSON success=false của server**, không được xóa assertion để che lỗi. Một HTTP200 sai dữ liệu vẫn Fail.

Mở `qa/results/jmeter-functional-<timestamp>/dashboard/index.html`, `samples.jtl`, `jmeter.log`, `results.json`, `environment.json`. Cột `success` trong JTL là kết quả sample sau assertion, không phải trường JSON `success`.

## 4 JMeter tải đọc

Chạy sau khi functional đã xong:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan catalog-load --users 10 --loops 10 --ramp 5 --p95-ms 2000
```

TC36 có100samples, lỗi0%, p95≤2000ms theo NFR01 đề xuất. p95 trong runner dùng nearest-rank: sắp thời gian, chọn vị trí ceil(0,95×n). Dashboard JMeter có thể dùng quy tắc percentile khác; khi báo cáo ghi nguồn thống kê. Không trộn thời gian khởi động Java/tạo dashboard vào response time.

Thử mở rộng (lần chạy riêng, không thay thế kết quả TC36 gốc):

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.run_jmeter --plan catalog-load --users 100 --loops 10 --ramp 10 --p95-ms 2000
```

100threads không đảm bảo100request cùng ở trạng thái active trong toàn bộ bài. Đây là workload đọc hữu hạn, không phải stress/soak test. Báo số users, ramp, loops, samples, error%, p95, throughput, CPU/RAM/mạng và hạn chế localhost. Không so sánh các cấu hình có nền tải khác nhau như phép đo kiểm soát.

## 5 Mở JMeter GUI để thuyết trình

Terminal1 mở server QA tạm ở5001:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.server --port 5001
```

Terminal2:

```powershell
.\.tools\apache-jmeter-5.6.3\bin\jmeter.bat -t qa\jmeter\functional.jmx -Jhost=127.0.0.1 -Jport=5001
```

Mở Thread Group → HTTP Request → JSR223 Assertion để giải thích. Có thể thêm View Results Tree trong GUI để debug/demo và bấm Start; khi đo tải dùng CLI runner, không dùng GUI. Không đổi host sang server có dữ liệu thật: functional.jmx có bước reset. Nhấn Ctrl+C terminal1 khi xong; DB tạm được bỏ đi.

Để cập nhật JMX từ mã nguồn thiết kế: `.\.venv\Scripts\python.exe -X utf8 -m qa.build_jmeter`. Muốn sửa case catalog, sửa `qa/case_catalog.py` rồi chạy `-m qa.case_catalog`; kết quả chạy nằm riêng, không ghi ngược vào expected.

## 6 Hồi quy backend và đọc kết quả

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -v
```

12test methods backend là kiểm thử bổ trợ, không cộng vào tổng36TC Selenium/JMeter. Chọn các lần chạy mới nhất phù hợp để lập bảng trạng thái từng TC; không gộp tất cả retries thành số case mới.

Quy ước: Pass=mọi assertion đạt; Fail=có sai khác (phân loại app/script sau phân tích); Blocked=không đủ môi trường/tiền điều kiện; Not run=chưa thực thi. Lưu lý do và log cho hai trạng thái sau. Tỷ lệ đạt=Pass/(Pass+Fail), không âm thầm bỏ case Fail hoặc chưa chạy khỏi thống kê.

## 7 Khắc phục lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không tải được driver | Kiểm tra mạng/proxy, chạy trước ngày demo, giữ cache Selenium |
| Ô nhập không nhận phím sau login | Giữ prefs tắt password manager trong profile test; không dùng profile cá nhân |
| Unable to access jarfile với ký tự `?` | Dùng runner có đường dẫn tương đối, hoặc đặt JMeter tại C:\Tools |
| Locator timeout | Mở PNG/HTML/log; kiểm tra role/dữ liệu/trang; không tăng sleep để che lỗi |
| HTTP500 ở TC27 trên code cũ | Xem BUG01; cập nhật bản sửa `app/core.py`, chạy retest |
| Dashboard kết quả cũ | Mỗi run dùng thư mục mới; mở đúng timestamp trong log |

Nguồn: Selenium https://www.selenium.dev/documentation/ ; JMeter https://jmeter.apache.org/usermanual/get-started.html và https://jmeter.apache.org/usermanual/component_reference.html .
