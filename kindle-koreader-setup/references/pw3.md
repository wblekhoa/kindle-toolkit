---
title: Bảo trì KOReader trên Paperwhite 3
summary: Tạo bản vá cục bộ, giữ giao diện riêng và kiểm tra lại trước khi cài qua USB.
tags: [area/kindle, area/maintenance]
---

# Bảo trì Paperwhite 3

Bộ tạo bản vá dành cho **KindlePaperWhite3**, firmware **5.16.2.1.1 (409747 002)**, **KOReader v2026.07.1**. Luôn đọc [chẩn đoán](../../kindle-device-readiness/references/wake.md) trước. Với bản mới hơn, kiểm tra xem upstream đã sửa chưa. Với bản tùy chỉnh, so sánh mã trước khi thay tệp. Không cài chồng toàn bộ Simple UI nếu có chỉnh sửa riêng chưa chuyển sang bản mới.

## Tạo gói để kiểm tra

Thoát KOReader, cắm USB và xác minh đúng thiết bị. Từ thư mục skill, chọn đúng các tùy chọn cần dùng. Thư mục đầu ra phải mới, nằm trên máy tính và ngoài repo. Các bản vá plugin cần mạng. AutoSuspend và SSH dùng lệnh `patch` có sẵn.

```sh
python3 scripts/prepare_pw3.py /Volumes/Kindle/koreader "$HOME/Kindle-repair-01" --autosuspend
```

| Tùy chọn | Phạm vi |
| --- | --- |
| `--autosuspend` | [#16567](https://github.com/koreader/koreader/pull/16567) hẹn lại sau 240 giây khi tác vụ kiểm tra nguồn đã quá hạn, giữ nguyên thời gian tự ngủ. |
| `--ssh` | [#15868](https://github.com/koreader/koreader/pull/15868), [#15878](https://github.com/koreader/koreader/pull/15878) và [#16550](https://github.com/koreader/koreader/pull/16550) sửa cách dừng Dropbear và thời gian chờ thoát. Giữ cấu hình xác thực và tự khởi động. |
| `--wifi` | Chuyển riêng mô-đun Wi-Fi của [Simple UI 3.2.0](https://github.com/doctorhetfield-cmd/simpleui.koplugin/releases/tag/3.2.0) về bản 3.1.0 tương thích. Nút nhanh dùng sự kiện kết nối của KOReader và bỏ qua chạm lặp trong 2,25 giây. |
| `--menus` | Mở rộng hai menu tùy chỉnh sẵn có, giữ mục cũ. Library Menu thêm Wi-Fi Info và Battery Stats. Reading Menu thêm Save Reading Progress và Refresh Screen. Giữ nguyên chu kỳ tự lưu để hạn chế ghi trên FAT32. |

Có thể kết hợp các tùy chọn. Công cụ xác minh SHA-256 của nguồn tải, giữ tệp gốc trong `before/`, ghi bản đề xuất trong `after/` và liệt kê thay đổi trong `manifest.json`. Khi mọi bản sửa đã có sẵn, AutoSuspend và SSH bỏ qua tệp tương ứng. Nếu bộ tạo từ chối một bản khác, kiểm tra thủ công và giữ nguyên các chốt kiểm tra. Không đăng gói đầu ra, cấu hình cử chỉ hay nhật ký lên GitHub.

## Cài và hoàn tác

1. Sao lưu cấu hình, plugin tùy chỉnh, launcher và các tệp tiến độ liên quan ra nơi riêng tư. Kiểm tra hash bản sao. So sánh từng thay đổi, kiểm tra Lua bằng trình nạp tương thích và đối chiếu tên hành động trong dispatcher. Với menu nhanh, kiểm tra đúng cử chỉ và plugin thống kê pin đang bật.
2. Chỉ khi người dùng yêu cầu cài, kiểm tra lại hash hiện tại khớp `before` và đường dẫn mới còn trống. Chép từng tệp trong `after/` theo đường dẫn tương đối từ gốc Kindle, mô-đun Wi-Fi mới trước các tệp gọi nó. Đọc lại từng tệp và đối chiếu `after`. Không thay cả thư mục.
3. Nếu còn các tệp kiểm thử một lần, đối chiếu từng `2-*-qa.lua` với thư mục ghi trong mã và cả hai dấu `started`, `done`. Khi xác nhận đã hoàn tất, sao lưu rồi đổi đuôi từng tệp sang `.lua.disabled` nếu tên đích còn trống. Lưu danh sách đổi tên riêng. Không tắt bản vá nhập tiến độ hay bản vá giao diện. Lần bảo trì tham chiếu có sáu tệp đã hoàn tất.
4. Nếu lỗi, thoát KOReader, kiểm tra hash để tránh ghi đè thay đổi mới. Chép lại tệp từ `before/`, đổi đuôi mô-đun mới sang `.disabled` sau khi đã khôi phục các tệp gọi nó, hoàn tác các đổi tên đã ghi và xác minh hash. Ngắt USB an toàn.

## Kiểm tra thực tế

- Mở lại KOReader và sách đang đọc. Kiểm tra vị trí, ghi chú và giao diện. Thử hai menu theo cử chỉ hiện có. Cấu hình tham chiếu dùng nhấn giữ góc trên phải ở thư viện, góc dưới phải khi đọc.
- Thử bật, tắt và chạm nhanh hai lần vào nút Wi-Fi. Kiểm tra trạng thái thực, kết nối lại bằng [skill SFTP](../../kindle-epub-wifi/SKILL.md) và thử sau khi ngủ.
- Thử cả nút nguồn và tự ngủ khi không cắm sạc. Đánh thức, chạm lật trang, theo dõi pin và so sánh nhật ký mới với lần trước. Phân biệt kiểm thử mô phỏng, đối chiếu tệp trên USB và kết quả trực tiếp trên Kindle.

## Kiểm thử trong repo

Chạy `python3 -m unittest discover -s tests -v` từ gốc repo. Với gói có bản sửa AutoSuspend, kiểm tra mã Lua trước khi chạy. Mở terminal tại thư mục gói chứa `before/` và `after/`, chạy `lua /path/to/kindle-toolkit/tests/autosuspend.lua`. Mô phỏng kiểm tra 10 tình huống trên mỗi bản. Sau 1.000 lần hẹn lại liên tiếp, đồng hồ mô phỏng của bản cũ đứng yên và bản đã sửa tiến thêm 240.000 giây.
