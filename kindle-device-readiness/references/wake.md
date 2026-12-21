---
title: Chẩn đoán Kindle mất cảm ứng sau khi ngủ
summary: Đối chiếu nhật ký nguồn và Wi-Fi với thời điểm bị đứng trước khi chọn bản sửa.
tags: [area/kindle, area/diagnostics]
---

# Máy hiện trang đọc nhưng không nhận chạm

Hỏi màn hình nào còn hiển thị, thời điểm gần nhất, đang cắm sạc hay dùng pin, đánh thức bằng nút nguồn hay bao da. Ghi nhận việc cắm cáp có làm máy phản hồi trở lại không. Nếu máy đang ở giao diện Kindle gốc hoặc kẹt logo, dùng quy trình khởi động lại theo model trong [skill thiết bị](../SKILL.md).

Khi có thể, thoát KOReader rồi cắm USB. Chạy từ thư mục skill. Thay đường dẫn bằng ổ Kindle đã xác nhận.

```sh
python3 scripts/check_wake.py /Volumes/Kindle --books
```

Công cụ chỉ đọc. Bỏ `--books` để bỏ qua việc đọc toàn bộ EPUB. Trên bản sao, dung lượng trống là của ổ chứa bản sao. Chỉ số EPUB kiểm tra CRC, đường dẫn OPF và sự hiện diện của mục spine, chưa kiểm tra hiển thị. SQLite dùng `quick_check` với tệp đóng. Tệp thiếu, nhật ký lỗi hoặc cơ sở dữ liệu còn giao dịch chờ cần được kiểm tra riêng.

## Cách đọc kết quả

- `latest_power_log` dùng bản nén mới nhất ở `system/logbackup`. Giờ dạng `YYMMDD:HHMMSS` theo đồng hồ máy. Giá trị trống có thể do thiếu nhật ký. Giữ bản gốc riêng tư vì có thể chứa thông tin mạng và lịch sử đọc.
- Nếu `peak_per_second` lên đến hàng trăm dòng kiểm tra sạc trong một giây, xem các phút kế tiếp có lặp lại và có cảnh báo `luajit` cho `isCharging` không. Kiểm tra `_schedule_kindle` trong AutoSuspend. Khi đã quá hạn tự ngủ mà hệ thống chưa ngủ, việc hẹn lại với khoảng chờ bằng hoặc dưới 0 có thể khiến vòng xử lý không nhận chạm. Đối chiếu [KOReader #16194](https://github.com/koreader/koreader/issues/16194).
- `last_wifi_change_marker` là lần cuối nhật ký ghi `restarting_on_wifi_change`. So sánh với các dòng `wireless_disabled`, `wifid`, thời điểm ngủ và thức. Đếm cảnh báo dừng SSH riêng trong `crash.log`. Các nhật ký có thể bao phủ những khoảng khác nhau. Một đỉnh tải hoặc một cảnh báo đơn lẻ chưa đủ kết luận.
- Nếu triệu chứng phù hợp, đi tiếp tới [bảo trì KOReader](../../kindle-koreader-setup/references/pw3.md). Nếu máy vẫn đứng cả ngoài KOReader, tiếp tục kiểm tra hệ thống, pin và cảm ứng trước khi thay plugin.
