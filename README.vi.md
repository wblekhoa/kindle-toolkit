# Bộ skill Kindle

[English](README.md)

Bộ công cụ cho AI agent có terminal cục bộ. Mô tả kết quả bạn cần để AI chọn skill phù hợp với Kindle gốc hoặc KOReader.

| Bạn muốn | Skill |
| --- | --- |
| “Thiết lập Kindle từ đầu để đọc và chép sách qua Wi-Fi.” | [kindle-toolkit](kindle-toolkit/SKILL.md) |
| “Kiểm tra firmware và xem Kindle của tôi có launcher chưa.” | [kindle-device-readiness](kindle-device-readiness/SKILL.md) |
| “KOReader đang chạy. Cài hoặc cập nhật Simple UI giúp tôi.” | [kindle-koreader-setup](kindle-koreader-setup/SKILL.md) |
| “Chỉnh thanh Frontlight để đồng màu trong Night Mode.” | [kindle-ui-customization](kindle-ui-customization/SKILL.md) |
| “Đưa EPUB này vào Kindle gốc qua Send to Kindle.” | [kindle-library](kindle-library/SKILL.md) |
| “Ghép Mac mới rồi chép EPUB vào KOReader qua SFTP.” | [kindle-epub-wifi](kindle-epub-wifi/SKILL.md) |
| Kindle thức dậy nhưng không nhận chạm. | [Chẩn đoán chỉ đọc](kindle-device-readiness/references/wake.md) |
| Sửa lỗi tự ngủ và Wi-Fi, giữ giao diện riêng trên Paperwhite 3. | [Bảo trì KOReader](kindle-koreader-setup/references/pw3.md) |

Phần jailbreak hỗ trợ đánh giá tình trạng thiết bị và chuẩn bị sao lưu. Luồng cài ứng dụng tiếp tục từ Kindle đã có môi trường tương thích.

## Cài trên máy mới

Clone repo và cài các skill. Cần Python 3.9 trở lên.

```sh
git clone https://github.com/wblekhoa/kindle-toolkit.git
cd kindle-toolkit
python3 install.py
```

Dùng `py -3 install.py` trên Windows nếu có Python Launcher. Script cài vào thư mục `skills` của `CODEX_HOME` hoặc `~/.codex/skills`. Dùng `--dest` để chỉ định thư mục skill của AI agent khác. Nếu một skill cùng tên đã được chỉnh trên máy, trình cài báo đường dẫn để đối chiếu trước khi chép.

Trong phiên AI mới, nêu việc bạn cần hoặc gọi trực tiếp skill trong bảng. Nếu đã thiết lập SFTP, chọn **`$kindle-epub-wifi`** rồi đính kèm sách. Với agent không hỗ trợ thư mục skills, đưa repo và yêu cầu agent mở đúng `SKILL.md` theo mục tiêu. Với việc nhiều bước, bắt đầu từ [kindle-toolkit](kindle-toolkit/SKILL.md).

Ví dụ “Đây là máy tính mới. Tôi muốn chép EPUB vào KOReader qua Wi-Fi và không có cáp.” AI sẽ kiểm tra kết nối trên máy tính, hỏi về máy cũ nếu cần, rồi hướng dẫn từng bước qua SFTP hoặc Calibre theo điều kiện thực tế.
