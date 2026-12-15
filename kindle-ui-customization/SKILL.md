---
name: kindle-ui-customization
description: Use when designing, reviewing, or changing an existing KOReader or Simple UI interface or reading experience, including layout, tabs, icons, stats, presets, frontlight, Night Mode, screensavers, and E Ink refresh or ghosting.
---

# Thiết kế và tùy biến giao diện Kindle

Khi mục tiêu là rà soát hoặc đề xuất UX, dùng ảnh và trạng thái hiện tại để đưa phương án. Khi mục tiêu là sửa hoặc test, áp dụng đúng thay đổi và kiểm tra trong các trạng thái người dùng yêu cầu. Việc cài mới plugin thuộc [kindle-koreader-setup](../kindle-koreader-setup/SKILL.md).

1. Xác định màn hình, hành động cần cải thiện và các trạng thái cần giữ. Chụp ảnh nền trước sửa, đọc phiên bản plugin, kích thước màn hình và nguồn cấu hình đang chạy. Kiểm tra cài đặt Simple UI và KOReader trước. Chỉnh bằng cài đặt, preset hoặc bản vá nhỏ khi đủ. Nếu cần sửa Lua của plugin, lấy đúng phiên bản đang chạy và giữ thay đổi hẹp. [Tài liệu Simple UI](https://simpleui.notion.site/main) · [KOReader User Patches](https://github.com/koreader/koreader/wiki/User-patches)
2. Thiết kế theo giới hạn E Ink. Dùng cùng hệ nét icon, vùng chạm đủ rộng, phân cấp chữ rõ, khoảng thở quanh nhóm và khoảng đáy trước thanh số trang. Ưu tiên bố cục phân trang dễ đọc. Với tiếng Việt, thử tên sách dài và dấu tiếng Việt ở cỡ chữ thật. Các yêu cầu thường gặp có kiểm tra riêng ở [toàn bộ trạng thái giao diện](references/qa.md).
3. Sao lưu đúng tệp trước khi cài. Kiểm tra Lua bằng trình thông dịch hoặc trình nạp tương thích khi có, và thử render trên môi trường có sẵn. Khi triển khai lên máy, chỉ đưa tệp liên quan, khởi động lại KOReader nếu thay đổi yêu cầu tải lại, và so sánh phiên bản hoặc hash với bản đã thử. Với tính năng đọc sách, giữ nguyên vị trí đọc khi thử menu hoặc đổi màu.
4. Thử thao tác trên Kindle thật trong các chế độ liên quan. Đối chiếu ảnh trước và sau kèm chuỗi thao tác tối thiểu. Khi kiểm tra ghosting, dùng quan sát trực tiếp hoặc ảnh chụp tấm nền. Ghi rõ nếu chỉ có ảnh framebuffer hoặc máy chưa kết nối. Trả thiết lập đã đổi tạm và nêu phần đã xác minh trong báo cáo.

Nếu Kindle gốc chưa chạy được KOReader, đi theo [kiểm tra thiết bị](../kindle-device-readiness/SKILL.md) trước khi lên phương án cài giao diện.
