---
name: kindle-koreader-setup
description: Use when installing, updating, or repairing the KOReader application or supported plugins such as Simple UI, including AutoSuspend and Wi-Fi fixes on a Kindle with a compatible runtime. For changing the appearance or behavior of an installed UI, use kindle-ui-customization.
---

# Cài và bảo trì KOReader

“Cài Simple UI” cần xử lý gói plugin. “Chỉnh Simple UI” khi plugin đang chạy thuộc [kindle-ui-customization](../kindle-ui-customization/SKILL.md). Nếu chỉ thay đổi giao diện, giữ nguyên phiên bản ứng dụng trừ khi phát hiện phụ thuộc bắt buộc.

Với lỗi AutoSuspend, nút Wi-Fi hoặc dịch vụ SSH trên Paperwhite 3, xem [quy trình bảo trì và hoàn tác](references/pw3.md). Kiểm tra phiên bản và các tùy chỉnh trước khi chọn phạm vi.

1. Đọc model, firmware, launcher và phiên bản KOReader hiện tại. Nếu còn thiếu hoặc máy chưa xác nhận chạy được ứng dụng, dùng [kindle-device-readiness](../kindle-device-readiness/SKILL.md). Nếu KOReader chạy ổn và yêu cầu là chép sách hay chỉnh giao diện, đi thẳng tới skill đó.
2. Chọn bản phát hành KOReader ổn định khớp **model và ABI firmware**. Dùng bảng hiện hành của upstream. Những họ gói từng dùng gồm `kindle-legacy`, `kindle`, `kindlepw2` và `kindlehf`. Khi nâng cấp, so sánh với họ gói đã cài. Kiểm tra checksum do upstream công bố nếu có. [Bảng chọn gói Kindle](https://github.com/koreader/koreader/wiki/Installation-on-Kindle-devices#err-there-are-four-kindle-packages-to-choose-from-which-do-i-pick) · [KOReader Releases](https://github.com/koreader/koreader/releases)
3. Xác minh đúng Kindle, dung lượng và bản sao lưu. Khi cài qua USB, kiểm tra cấu trúc ZIP rồi chép cây `koreader` và mục launcher `extensions/koreader` theo cấu trúc bản phát hành và launcher đang có. Giữ đường dẫn ở gốc bộ nhớ Kindle, tránh thư mục lồng thêm. Ngắt USB an toàn rồi mở KOReader bằng launcher đã kiểm tra. Khi cập nhật bản đã chạy, ưu tiên luồng cập nhật của KOReader khi phù hợp. Nếu có patch hoặc plugin sửa riêng, so sánh bản đang chạy với bản mới trước khi thay. [Tài liệu KOReader](https://koreader.rocks/user_guide/)
4. Với Simple UI, lấy release từ repo tác giả. Kiểm tra yêu cầu KOReader và các plugin cần bật trong bản đó, gồm CoverBrowser nếu release yêu cầu. Sao lưu plugin hiện tại và cấu hình người dùng. Đặt plugin vào đúng thư mục plugins đã xác minh, khởi động lại KOReader rồi xác minh plugin load. [Simple UI Releases](https://github.com/doctorhetfield-cmd/simpleui.koplugin/releases) · [Hướng dẫn Simple UI](https://simpleui.notion.site/How-to-Install-Simple-UI-9854a6c6b3038307b0ad010a04a9416c)
5. Xác minh launcher mở được KOReader, đối chiếu phiên bản, mở một tệp đã chọn và thoát về giao diện Kindle. Nếu vừa cài plugin, kiểm tra màn hình liên quan. Với lỗi khởi động, lấy crash log nếu có và quay lại bản sao lưu của phần vừa thay đổi.

Nếu người dùng cần chuyển sách không dây sau cài đặt, dùng [kindle-epub-wifi](../kindle-epub-wifi/SKILL.md). Với thay đổi giao diện cụ thể, dùng [kindle-ui-customization](../kindle-ui-customization/SKILL.md).
