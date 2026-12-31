---
name: kindle-epub-wifi
description: Use when setting up, migrating, or using SFTP to send EPUBs directly to KOReader over Wi-Fi. Also applies to EPUB attachments in an active KOReader transfer workflow.
---

# Chép EPUB vào Kindle qua Wi-Fi

Khi đích KOReader và kênh SFTP đã xác lập, tự thử kết nối đã lưu trước. Với lần đầu, máy tính mới hoặc kết nối lỗi, dùng [luồng hỏi và hướng dẫn ghép máy](references/setup.md#chọn-cách-kết-nối). Nếu người dùng chỉ cần gửi sách không dây và chưa có cách ghép SFTP phù hợp, tiếp tục qua [Calibre trong kindle-library](../kindle-library/references/calibre-wireless.md).

Với yêu cầu chép sách, hãy thực hiện trên máy cục bộ. Nhận đúng các EPUB người dùng đính kèm, kéo vào chat hoặc chỉ định bằng đường dẫn. Nếu tệp đính kèm chưa xuất hiện trên máy cục bộ, xác định cách lấy tệp qua công cụ của host. Một yêu cầu thiết lập chưa kèm EPUB vẫn có thể được hoàn thành tới bước xác minh kết nối.

1. Dùng `ssh`, `sftp` và Python 3.9+ sẵn có. Thử cấu hình Kindle riêng trong `~/.ssh/kindle_epub_wifi.conf`, alias `kindle-koreader`. Nếu đã có cấu hình cũ, ví dụ `~/.ssh/koreader_kindle_sftp.conf`, xác minh đích rồi tái sử dụng bằng `--config`. Đọc [Thiết lập lần đầu](references/setup.md) khi thiếu công cụ, chưa có cấu hình, kết nối lỗi hoặc cần ghép khóa.
2. Từ thư mục skill, chạy `python3 scripts/kindle_transfer.py check` để xác minh máy đích và thư mục ghi được. Trên Windows, dùng `py -3` nếu đó là launcher có sẵn. Mặc định thư mục sách là `/mnt/us/documents/EPUB`. Dùng `--remote-dir` nếu thiết bị đã được xác minh dùng thư mục khác.

   IP của Kindle thường đổi khi đổi mạng hoặc router cấp lại. Khi địa chỉ đã lưu không phản hồi, cả `check` và `send` tự tìm Kindle đã ghép trên mạng hiện tại bằng khóa máy chủ đã ghim, rồi nhớ địa chỉ mới. Đừng hỏi người dùng IP trước khi lệnh này báo không tìm thấy. Khi không thấy, chuyển đúng các bước lệnh in ra cho người dùng, làm từng bước một và thử lại sau mỗi bước.
3. Chép những EPUB đã được chỉ định bằng lệnh sau. Thêm `--config`, `--host`, `--remote-dir` trước `send` khi cần. Giữ mỗi đường dẫn có khoảng trắng trong dấu ngoặc kép.

   ```sh
   python3 scripts/kindle_transfer.py send -- "/path/to/Book one.epub" "/path/to/Book two.epub"
   ```

4. Báo từng EPUB đã chép, đã có bản giống hệt, hoặc gặp lỗi. Script xác minh SHA-256 trên Kindle, bỏ qua tệp trùng nội dung cùng tên và thêm hậu tố cho tệp trùng tên khác nội dung. Sách đã xác minh có thể mở từ thư mục EPUB của KOReader. Chỉ xác nhận mục New Books đã hiển thị hoặc sách mở được khi đã kiểm tra giao diện.

Nếu người dùng chưa chọn EPUB, dừng sau khi xác minh thiết lập và mời họ thả tệp vào chat. Một lần gửi chỉ xử lý những tệp đã được chỉ định. Giữ nguyên sách gốc, sidecar tiến độ đọc và thiết lập đọc trên Kindle.
