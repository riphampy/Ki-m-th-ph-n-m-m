# Bộ hỗ trợ bài tập lớn kiểm thử

Bắt đầu từ [RUN_GUIDE.md](RUN_GUIDE.md) để chạy công cụ; dùng [OUTLINE.md](OUTLINE.md) để nhóm tự viết báo cáo.

| Nội dung | Tệp |
|---|---|
| Dàn ý theo từng mục và điểm của đề | [OUTLINE.md](OUTLINE.md) |
| Phân công Hiển, Trúc, Châu và mốc bàn giao | [PHAN_CONG.md](PHAN_CONG.md) |
| Kế hoạch, phạm vi, tài khoản, tiến độ2tuần, tiêu chí | [TEST_PLAN.md](TEST_PLAN.md) |
| 12scenario có mã và liên kếtTC | [TEST_SCENARIOS.md](TEST_SCENARIOS.md) |
| 36test case đầy đủ trường | [TEST_CASES.md](TEST_CASES.md), [CSV](test-cases.csv), [JSON](test-cases.json) |
| Hướng dẫn cài/chạy Playwright/JMeter | [RUN_GUIDE.md](RUN_GUIDE.md) |
| Kết quả theoTC và minh chứng lần chạy được chọn | [RESULTS.md](RESULTS.md), [CSV](results.csv) |
| Lỗi thật, bản sửa và retest | [BUG_REPORT.md](BUG_REPORT.md) |
| Demo và chuẩn bị hỏi đáp | [DEMO.md](DEMO.md) |
| Playwright25TC | [playwright_suite.py](../../qa/playwright_suite.py), [runner](../../qa/run_playwright.py) |
| JMeter chức năng và tải | [functional.jmx](../../qa/jmeter/functional.jmx), [catalog-load.jmx](../../qa/jmeter/catalog-load.jmx), [runner](../../qa/run_jmeter.py) |

Các link nguồn code từ thư mục này đi lên hai cấp tới gốc repo. Nội dung báo cáo chính, thông tin trường/lớp/thành viên, phân công thực tế và phần trình bày nhóm tự hoàn thiện. Không tạo DOCX theo yêu cầu của nhóm.

Mỗi lần chạy mới lưu ở `qa/results/` (Git ignore). Các minh chứng được chọn để nộp lưu ở `qa/evidence/` và được dẫn trong RESULTS.md. Để chọn bộ run mới:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m qa.collect_results --playwright qa/results/playwright-TIMESTAMP --functional qa/results/jmeter-functional-TIMESTAMP --load qa/results/jmeter-catalog-load-TIMESTAMP
```

Thay TIMESTAMP bằng thư mục thực tế, không dùng chung timestamp giữa công cụ. Lệnh tạo bản lưu mới và cập nhật bảng kết quả; không tự làm test chuyển Pass. Expected trong case catalog tách khỏi actual của run.
