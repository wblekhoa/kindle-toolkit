<img src="assets/cover.vi.png" alt="Hình minh hoạ: lời nhắn nhờ đổi bố cục trang chủ trên Kindle, bên cạnh máy đọc sách vẽ tay đang mở trang đầu Moby-Dick" width="100%">

# Bộ skill Kindle

[English](README.md) · **Tiếng Việt**

Bạn nói điều mình cần, AI agent sẽ thiết lập Kindle, tuỳ biến giao diện đọc, tìm lý do máy không phản hồi hoặc gửi sách qua Wi-Fi. Phần thiết lập và tuỳ biến chạy qua [KOReader](https://github.com/koreader/koreader), một ứng dụng đọc sách miễn phí. Với Kindle gốc, AI kiểm tra máy và gửi sách.

## Thử hỏi

- "KOReader đang chạy. Cài Simple UI giúp tôi."
- "Đổi icon và bố cục trang chủ giúp tôi."
- "Kindle của tôi có launcher chưa?"
- "Kindle thức dậy nhưng không nhận chạm. Bị sao vậy?"
- "Gửi EPUB này vào Kindle của tôi."

Bạn cần một AI agent chạy được lệnh trên máy tính, như Codex hoặc Claude Code.

## Làm được gì

| Bạn muốn | Skill |
| --- | --- |
| “Thiết lập Kindle từ đầu để đọc và chép sách qua Wi-Fi.” | [kindle-toolkit](kindle-toolkit/SKILL.md) |
| “Kiểm tra firmware và xem Kindle của tôi có launcher chưa.” | [kindle-device-readiness](kindle-device-readiness/SKILL.md) |
| “KOReader đang chạy. Cài hoặc cập nhật Simple UI giúp tôi.” | [kindle-koreader-setup](kindle-koreader-setup/SKILL.md) |
| “Chỉnh bố cục, tab, icon, preset đọc, Frontlight, Night Mode và màn hình ngủ.” | [kindle-ui-customization](kindle-ui-customization/SKILL.md) |
| “Đưa EPUB này vào Kindle gốc qua Send to Kindle.” | [kindle-library](kindle-library/SKILL.md) |
| “Ghép Mac mới rồi chép EPUB vào KOReader qua SFTP.” | [kindle-epub-wifi](kindle-epub-wifi/SKILL.md) |
| Kindle thức dậy nhưng không nhận chạm. | [Chẩn đoán chỉ đọc](kindle-device-readiness/references/wake.md) |
| Sửa lỗi tự ngủ và Wi-Fi, giữ giao diện riêng trên Paperwhite 3. | [Bảo trì KOReader](kindle-koreader-setup/references/pw3.md) |

### Không làm gì

Bộ skill không jailbreak Kindle giúp bạn. Nó kiểm tra tình trạng máy và chuẩn bị sao lưu; việc cài KOReader và phần bổ sung bắt đầu khi Kindle đã có môi trường tương thích. Với Kindle gốc, bạn vẫn gửi sách được qua Send to Kindle.

## Cài đặt

Clone repo và cài các skill. Cần Python 3.9 trở lên.

```sh
git clone https://github.com/wblekhoa/kindle-toolkit.git
cd kindle-toolkit
python3 install.py
```

Lệnh này cài cho Codex (`~/.codex/skills`, hoặc `skills` trong `CODEX_HOME`). Với Claude Code, chỉ thêm thư mục của nó:

```sh
python3 install.py --dest ~/.claude/skills
```

Agent khác cũng làm như vậy với thư mục skill của mình. Trên Windows, dùng `py -3 install.py` nếu có Python Launcher. Nếu một skill cùng tên đã được chỉnh trên máy, trình cài báo đường dẫn để đối chiếu trước khi chép.

### Cập nhật

Trong thư mục `kindle-toolkit`:

```sh
git pull
python3 install.py --update
```

Với Claude Code, thêm `--dest ~/.claude/skills`. Skill nào khác bản mới sẽ được chuyển vào `kindle-toolkit-backups`, cạnh thư mục skills, trước khi cài bản mới. Kết nối đã ghép với Kindle được giữ nguyên.

## Cách dùng

Trong phiên AI mới, nêu việc bạn cần hoặc gọi trực tiếp skill trong bảng. Nếu đã thiết lập SFTP, chọn **`$kindle-epub-wifi`** rồi đính kèm sách. Với agent không hỗ trợ thư mục skills, đưa repo và yêu cầu agent mở đúng `SKILL.md` theo mục tiêu. Với việc nhiều bước, bắt đầu từ [kindle-toolkit](kindle-toolkit/SKILL.md).

Ví dụ “Đây là máy tính mới. Tôi muốn chép EPUB vào KOReader qua Wi-Fi và không có cáp.” AI sẽ kiểm tra kết nối trên máy tính, hỏi về máy cũ nếu cần, rồi hướng dẫn từng bước qua SFTP hoặc Calibre theo điều kiện thực tế.

## Giấy phép

[MIT](LICENSE), trừ một phần: các đoạn mã của Simple UI được trích trong [prepare_pw3.py](kindle-koreader-setup/scripts/prepare_pw3.py) vẫn theo GPL-3.0-or-later của dự án đó. KOReader (AGPL-3.0) và Simple UI (GPL-3.0-or-later) là các dự án riêng, không đóng kèm ở đây. Công cụ cho Paperwhite 3 tải bản sửa của họ khi bạn chạy, và các tệp KOReader, Simple UI mà nó tạo ra giữ giấy phép gốc.

<sub>Dự án không liên kết với Amazon. Kindle là nhãn hiệu của Amazon.com, Inc. hoặc các công ty liên kết. Máy trên ảnh bìa là hình vẽ.</sub>
