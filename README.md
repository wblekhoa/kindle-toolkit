# Kindle EPUB qua Wi-Fi

Skill cho AI agent có terminal cục bộ. Thiết lập kết nối SFTP tới Kindle chạy KOReader, chép EPUB qua Wi-Fi và kiểm tra SHA-256 của từng tệp trên Kindle.

## Cài trên máy mới

Clone repo và đưa nguyên thư mục [kindle-epub-wifi](kindle-epub-wifi/) vào nơi lưu skill của AI agent. Với Codex, dùng thư mục skills của `CODEX_HOME` hoặc `~/.codex/skills/` nếu dùng vị trí mặc định. Nếu đang dùng một AI agent ngoài Codex, mở thư mục đã clone và yêu cầu agent đọc [SKILL.md](kindle-epub-wifi/SKILL.md).

Mở một phiên mới trên máy có thể kết nối cùng mạng Wi-Fi với Kindle và gửi yêu cầu:

> Dùng $kindle-epub-wifi để thiết lập chép EPUB lên Kindle của tôi qua Wi-Fi.

Lần đầu, hãy giữ KOReader mở và bật **Network → SSH server** khi agent cần kiểm tra kết nối. Nếu chưa ghép khóa và máy cũ chưa vào được Kindle, bạn có thể cần cắm USB một lần để thêm khóa công khai. Xem [hướng dẫn thiết lập](kindle-epub-wifi/references/setup.md).

## Chép sách

Sau khi ghép, chọn `$kindle-epub-wifi` và đính kèm các tệp EPUB muốn chép. Skill xác minh nội dung sau khi gửi, bỏ qua tệp giống hệt và giữ cả hai bản nếu cùng tên nhưng khác nội dung.
