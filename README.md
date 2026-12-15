# Bộ skill Kindle

Bộ công cụ cho AI agent có terminal cục bộ. Dùng cho Kindle gốc hoặc Kindle chạy KOReader.

| Skill | Công việc |
| --- | --- |
| [kindle-toolkit](kindle-toolkit/SKILL.md) | Điều phối một yêu cầu có nhiều bước, từ kiểm tra máy tới chép sách. |
| [kindle-device-readiness](kindle-device-readiness/SKILL.md) | Xác định model, firmware, trạng thái jailbreak hoặc launcher, sao lưu và khôi phục lỗi. |
| [kindle-koreader-setup](kindle-koreader-setup/SKILL.md) | Chọn đúng bản KOReader, cài hoặc cập nhật trên máy đã hỗ trợ, kiểm tra Simple UI và plugin. |
| [kindle-ui-customization](kindle-ui-customization/SKILL.md) | Thiết kế Home, Library, Collections, Stats, Frontlight, Night Mode, preset và màn hình ngủ. Kiểm tra trên E Ink. |
| [kindle-library](kindle-library/SKILL.md) | Chọn kênh USB, Calibre, Send to Kindle hoặc SFTP và quản lý thư viện. |
| [kindle-epub-wifi](kindle-epub-wifi/SKILL.md) | Ghép máy tính mới, chép EPUB trực tiếp và xác minh SHA-256 qua SFTP. |

Phần jailbreak hỗ trợ đánh giá tình trạng thiết bị và chuẩn bị sao lưu. Luồng cài ứng dụng tiếp tục từ Kindle đã có môi trường tương thích.

## Cài trên máy mới

Clone repo rồi chạy lệnh sau từ thư mục gốc. Cần Python 3.9 trở lên.

```sh
python3 install.py
```

Dùng `py -3 install.py` trên Windows nếu có Python Launcher. Script cài vào thư mục `skills` của `CODEX_HOME` hoặc `~/.codex/skills`. Dùng `--dest` để chỉ định thư mục skill của AI agent khác. Nếu một skill cùng tên đã được chỉnh trên máy, trình cài báo đường dẫn để đối chiếu trước khi chép.

Mở phiên AI mới và nhập:

> Dùng $kindle-toolkit để kiểm tra Kindle của tôi và thiết lập chép sách qua Wi-Fi.

Nếu máy đã ghép SFTP, chọn **`$kindle-epub-wifi`** rồi đính kèm EPUB. Nếu muốn dùng AI agent không hỗ trợ thư mục skills, cho agent đọc [kindle-toolkit/SKILL.md](kindle-toolkit/SKILL.md) cùng các thư mục trong repo.
