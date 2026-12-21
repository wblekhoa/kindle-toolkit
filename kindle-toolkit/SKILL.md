---
name: kindle-toolkit
description: Use for multi-step Kindle setup or when the requested outcome could involve more than one Kindle skill. Selects the entry point and orders only the prerequisites the goal requires.
---

# Chọn skill theo mục tiêu Kindle

Xác định kết quả muốn đạt và đích hiện tại từ lời yêu cầu và ngữ cảnh. Đích có thể là Kindle gốc, KOReader đang chạy, hoặc một máy tính cần ghép với Kindle. Nếu đích đã rõ và chỉ có một việc, mở đúng skill chuyên trách. Với nhiều việc, bắt đầu ở bước đầu tiên còn thiếu, rồi mở từng skill khi tới bước đó.

| Mục tiêu hoặc tình huống | Skill bắt đầu |
| --- | --- |
| Nhận diện model, kiểm tra firmware/trạng thái jailbreak, sao lưu, hoặc máy/launcher chưa khởi động được | [kindle-device-readiness](../kindle-device-readiness/SKILL.md) |
| Kindle hiện trang đọc sau khi thức nhưng mất cảm ứng, đứng máy hoặc hao pin | [kindle-device-readiness](../kindle-device-readiness/SKILL.md) |
| Cài hoặc cập nhật KOReader, Simple UI hay plugin trên máy có môi trường tương thích | [kindle-koreader-setup](../kindle-koreader-setup/SKILL.md) |
| Thiết kế hoặc chỉnh bố cục, màu, icon, preset đọc, Frontlight, màn hình ngủ hoặc refresh E Ink | [kindle-ui-customization](../kindle-ui-customization/SKILL.md) |
| Chép qua USB, dùng Send to Kindle hoặc Calibre, chọn kênh khi chưa rõ trình đọc, tìm hoặc tổ chức sách | [kindle-library](../kindle-library/SKILL.md) |
| Gửi EPUB trực tiếp vào **KOReader qua SFTP**, hoặc ghép máy tính khác cho kết nối này | [kindle-epub-wifi](../kindle-epub-wifi/SKILL.md) |

- Nếu người dùng nói “máy mới”, xác định họ vừa đổi Kindle hay máy tính. Kindle mới cần kiểm tra thiết bị khi cài ứng dụng. Máy tính mới chỉ cần ghép lại SFTP nếu Kindle đã có KOReader.
- Nếu người dùng nói “qua Wi-Fi” và đích là Kindle gốc hoặc họ gọi tên Send to Kindle, dùng skill thư viện. Nếu phiên hiện tại đã xác lập luồng KOReader SFTP, dùng lại kết nối đó.
- Tận dụng ngữ cảnh và tự kiểm tra những gì máy tính biết được. Khi còn thiếu thông tin quyết định, chủ động hỏi một câu cụ thể, ví dụ “Kindle đang mở KOReader hay ở màn hình Kindle gốc?”. Đính kèm EPUB trong luồng chép sách đã xác lập là đầu vào cho tác vụ đó. EPUB đính kèm để đọc, dịch hoặc kiểm tra giữ nguyên mục đích của yêu cầu.
- Với bước người dùng cần làm trực tiếp trên Kindle, nêu đường dẫn menu, dấu hiệu thành công và điều họ cần gửi lại. Sau phản hồi, tự thử lại kết nối hoặc tiếp tục từ bước đang chờ. Nếu người dùng gặp lỗi, giúp họ xử lý lỗi hiện tại trước khi đưa bước tiếp theo.
- Chỉ triển khai các thay đổi người dùng đã yêu cầu. Khi được nhờ phân tích hoặc đề xuất, đọc và kiểm tra hiện trạng rồi đưa phương án. Báo thao tác đã làm, cách xác minh và phần còn chờ kiểm tra trên Kindle.
