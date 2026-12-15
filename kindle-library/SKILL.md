---
name: kindle-library
description: Use when choosing a Kindle book delivery method, sending to stock Kindle or transferring by USB or Calibre, organizing an existing library, or troubleshooting missing books. For an established KOReader EPUB-over-SFTP workflow, use kindle-epub-wifi.
---

# Đưa sách vào Kindle và quản lý thư viện

Chọn nhánh theo đích và kênh đã xác lập. “Send to Kindle” là luồng thư viện Kindle gốc. Khi người dùng muốn chép EPUB trực tiếp vào KOReader qua Wi-Fi hoặc đang tiếp tục một lượt gửi SFTP, chuyển ngay sang [kindle-epub-wifi](../kindle-epub-wifi/SKILL.md).

1. Xác định đích là **Kindle gốc** hay **KOReader**. Tìm tệp người dùng đính kèm hoặc chọn, kiểm tra định dạng và giữ nguồn. Với EPUB, kiểm tra ZIP và mục bắt buộc của EPUB trước khi chuyển. Khi thiết bị có nhiều thư mục sách, xác minh đích trong trình quản lý tệp hoặc cấu hình của nó.
2. Chọn kênh theo đích và ý định người dùng.

   - **KOReader qua Wi-Fi:** dùng [kindle-epub-wifi](../kindle-epub-wifi/SKILL.md) để ghép máy tính, chép EPUB qua SFTP và kiểm tra SHA-256. Nếu đã có thư viện Calibre và kết nối không dây đang dùng, có thể dùng chức năng kết nối Calibre của KOReader. [KOReader User Guide](https://koreader.rocks/user_guide/)
   - **KOReader qua USB:** thoát về Kindle gốc khi máy tính chưa thấy ổ USB, rồi chép EPUB vào thư mục sách đã xác minh. Ví dụ một thiết lập dùng `documents/EPUB`. Đọc lại bản đã chép và so hash trước khi tháo thiết bị an toàn.
   - **Kindle gốc:** kiểm tra định dạng và cách chuyển đúng với model. Với EPUB, Send to Kindle là luồng chuyển đổi qua Amazon trên model và tài khoản được hỗ trợ. Chỉ tải sách lên dịch vụ Amazon khi người dùng chọn kênh đó. Với USB, dùng tệp ở định dạng mà Kindle gốc của model đó đọc trực tiếp. [Hướng dẫn chuyển tệp của Amazon](https://digprjsurvey.amazon.com/csad/help/node/TCUBEdEkbIhK07ysFu)

3. Đối chiếu số tệp gửi và tệp có sẵn. Khi trùng tên, bỏ qua nếu nội dung giống hệt hoặc giữ cả hai bản nếu khác. Với sách đã có tiến độ đọc, giữ đường dẫn và sidecar `.sdr`. Khi tổ chức bộ sưu tập, ưu tiên tạo hoặc chỉnh Collection thay vì di chuyển tệp đã đọc. Mở thử sách hoặc xác nhận trong Library nếu có quyền thao tác. Chép thành công và xuất hiện trên Home là hai bước kiểm tra riêng.

Nếu thư viện Kindle gốc chưa hiện sách, kiểm tra nguồn nhập, định dạng, tài khoản/thiết bị được chọn và đồng bộ khi phù hợp. Nếu KOReader chưa hiện sách mới trên Home, mở trực tiếp thư mục đích trước khi kết luận lỗi. [Khắc phục sách chưa xuất hiện trong Library Kindle](https://digprjsurvey.amazon.com/csad/help/node/TsdpGRrbNmNohmj2Q9)
