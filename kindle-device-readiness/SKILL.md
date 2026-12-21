---
name: kindle-device-readiness
description: Use when identifying a Kindle model or firmware, checking existing jailbreak or launcher readiness, backing up before changes, diagnosing freezes, unresponsive touch or battery drain after wake, or recovering a Kindle or launcher that fails to start.
---

# Kiểm tra và sao lưu Kindle

Khi Kindle đã hiện trang đọc nhưng không nhận chạm, dùng [chẩn đoán sau khi ngủ](references/wake.md) và chạy công cụ chỉ đọc trước khi sửa. Đối chiếu thời điểm xảy ra với nhật ký nguồn và Wi-Fi.

Với lỗi khởi động thiết bị hoặc launcher, kiểm tra và sao lưu tại đây trước. Nếu Kindle khởi động bình thường và người dùng đã xác định cần cài hoặc cập nhật gói KOReader/plugin, chuyển sang [kindle-koreader-setup](../kindle-koreader-setup/SKILL.md).

1. Đọc Device Info trên Kindle hoặc thông tin từ kết nối/ổ USB đã xác minh. Ghi model và thế hệ chính xác, firmware nguyên chuỗi, dung lượng trống, trạng thái Kindle gốc, launcher và KOReader. Tránh dùng tên “Paperwhite” để suy ra thế hệ. Báo cáo không cần serial đầy đủ. [Nhận diện Kindle](https://digprjsurvey.amazon.com/csad/help/node/Tnx3eeuXDtZL0Q91ms)
2. Phân biệt máy nguyên bản, máy có launcher xác nhận mở được, và trạng thái chưa xác minh. Một thư mục ứng dụng hay phiên bản firmware riêng lẻ chỉ là dấu hiệu. Kiểm tra bằng launcher đã có, hoặc mở KOReader và đọc phiên bản khi người dùng yêu cầu tiếp tục. Đánh giá jailbreak ở mức nhận diện và điều kiện tương thích. Với máy nguyên bản, dùng [luồng chép sách Kindle gốc](../kindle-library/SKILL.md), hoặc chuẩn bị phương án KOReader sau khi thiết bị có môi trường chạy phù hợp.
3. Sao lưu đúng phạm vi trước khi thay đổi. Đối với cài hoặc nâng cấp KOReader, lưu cấu hình, plugin và user patches có chỉnh sửa, cùng mục launcher liên quan. Với thư viện, bảo toàn sách và sidecar `.sdr` cạnh sách. Với sửa giao diện nhỏ, sao lưu đúng tệp thay đổi. Lưu bản sao cục bộ có dấu thời gian, đọc lại và kiểm tra hash các tệp trọng yếu. Giữ thông tin xác thực và dữ liệu đọc bên ngoài repo dùng để chia sẻ. [Sao lưu KOReader](https://koreader.rocks/user_guide/)
4. Khi KOReader lỗi khởi động, ghi lại lỗi hoặc xem crash log nếu có quyền truy cập. Nếu lỗi xuất hiện sau một thay đổi, khôi phục đúng plugin, bản vá hoặc cấu hình từ bản sao lưu rồi khởi động lại KOReader. Nếu máy đang treo ở giao diện Kindle, dùng quy trình restart theo model. Factory reset, nạp firmware hoặc xóa dữ liệu là quyết định riêng của người dùng. [Khởi động lại Kindle](https://digprjsurvey.amazon.com/csad/help/node/G9WDGDTCSDQMSU7Z)

Bàn giao model, firmware, trạng thái đã thấy và thao tác hồi phục khả dụng. Tiếp tục sang [cài KOReader](../kindle-koreader-setup/SKILL.md) khi launcher hoặc môi trường tương thích đã được xác nhận.
