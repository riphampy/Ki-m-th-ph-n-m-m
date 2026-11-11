# Kịch bản demo và hỏi đáp

## Chuẩn bị trước buổi báo cáo

1. Cài dependency/browser/driver/Java/JMeter trên máy trình bày; chạy thử khi còn mạng.
2. Đọc RUN_GUIDE; bảo đảm có nguồn code, case catalog, run evidence và backup offline. Chốt commit và phiên bản.
3. Điền người trình bày từng phần; chạy thử toàn bộ demo. Không cần reset website cổng5000.

## Demo đề xuất khoảng 8 đến 10 phút

| Thời lượng | Nội dung | Điều phải chỉ ra |
|---|---|---|
| 1phút | Giới thiệu website và phạm vi | CUSTOMER/ADMIN; dữ liệu seed; DB tạm |
| 2phút | Mở TC12 rồi chạy Selenium `--case TC12` với HEADLESS=0 | Dữ liệu1→2; expected6triệu; assertion số lượng và tiền sau refresh |
| 1phút | Mở report.html của lần vừa chạy | MãTC, Pass/Fail, ảnh, thời gian, actual |
| 2phút | Mở functional.jmx trong GUI; chạy CLI functional | Cookie Manager; assertion status/JSON; HTTP403 đúng yêu cầu được tính Pass |
| 1phút | Giải thích BUG01 và retest | Trước500, sau400; giữ nguyên expected; không tạo lỗi giả |
| 1–2phút | Mở dashboard tải TC36 | 10users,ramp5s,100samples,error%,p95; giới hạn localhost |
| 1phút | Kết luận giới hạn và cải tiến | Phạm vi chưa kiểm tra; không khẳng định hệ thống hết lỗi |

## Câu hỏi mỗi thành viên cần trả lời được

- Test scenario khác test case thế nào? Chỉ ra SC04 và TC12/13/14/15.
- Expected lấy từ đâu? Giải thích BR21/22, giá seed và phép nhân 3triệu×2.
- Vì sao vừa kiểm tra số lượng vừa kiểm tra thành tiền? UI nhập2 nhưng server chưa lưu vẫn có thể trông hợp lệ.
- Vì sao Selenium không thay JMeter và ngược lại? Trình duyệt/DOM khác HTTP/tải.
- Vì sao HTTP403 có thể Pass? Vì đây là kết quả mong đợi của case truy cập trái quyền và thông báo cũng được đối chiếu.
- Vì sao số samples khác số TC? TC34 cần4request; SETUP không phải case mới; retries không tăng tổng36.
- Vì sao không chạy các case Selenium song song trên chung DB? Reset gây nhiễu dữ liệu nhau.
- Vì sao p95 không bằng trung bình? Nó mô tả phần đuôi phân phối; nêu phương pháp và số mẫu.
- TC36 có chứng minh100người dùng đồng thời không? Không; cấu hình chính là10users với10loops, và thời gian request ngắn.
- BUG01 khác lỗi script/Java ra sao? BUG01 lệch BR20; các vấn đề locator/popup/path thuộc hạ tầng kiểm thử.
- Sau sửa lỗi chạy lại gì? Case tái hiện và bộ hồi quy kiểm tra caller dùng chung hàm số nguyên.
- Các test Pass còn thiếu gì? Đa browser, review/đổi mật khẩu UI, tải dài, security, dữ liệu biên bổ sung.

Mỗi người bổ sung câu trả lời theo phần thực sự làm. Không học thuộc số liệu của máy khác; mở run tương ứng khi trình bày.
