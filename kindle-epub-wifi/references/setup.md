# Thiết lập lần đầu hoặc đổi máy

## Chọn cách kết nối

Kiểm tra công cụ và thử cấu hình SFTP đã lưu trên máy tính trước. Nếu kết nối được, tiếp tục chép các EPUB đã chọn. Máy đã ghép mà đổi IP thì `check` tự tìm lại, không cần hỏi IP.

Khi ghép lần đầu, nhờ người dùng một việc: “Mở KOReader → bánh răng → Network → SSH server, bật server và giữ màn hình sáng.” Sau đó tự tìm địa chỉ bằng lệnh dưới đây. Lệnh chỉ dò một cổng trong mạng nội bộ và không đăng nhập.

```sh
python3 scripts/kindle_transfer.py find
```

SSH server của KOReader thường hiện `dropbear`. Nếu có nhiều kết quả, đối chiếu với **Network → Network info** trên Kindle. Chỉ hỏi IP khi lệnh không thấy máy nào và các bước nó gợi ý đã thử xong. Đọc lỗi cụ thể trước khi đề nghị ghép khóa.

Khi Kindle đã phản hồi nhưng máy mới cần ghép khóa, dùng câu trả lời đã có về máy cũ và cáp. Nếu còn thiếu, hỏi “Máy cũ từng kết nối với Kindle có còn dùng được không, hay bạn đang chỉ có máy mới?” rồi chọn một nhánh:

| Tình huống | Việc tiếp theo |
| --- | --- |
| Có máy cũ và kênh SFTP vẫn hoạt động | Tạo khóa trên máy mới. Dùng kênh máy cũ để thêm khóa công khai và đối chiếu fingerprint. Nếu AI chỉ điều khiển được máy mới, hướng dẫn đúng thao tác cần làm trên máy cũ rồi tự thử lại từ máy mới. |
| Chỉ có máy mới, người dùng chọn ghép SFTP qua USB | Nhờ cắm Kindle khi bước thêm khóa đã sẵn sàng. Khi thấy ổ Kindle, tự thêm khóa, rồi hướng dẫn tháo cáp an toàn, mở KOReader và bật SSH server. |
| Chỉ có máy mới, muốn chép qua Wi-Fi ngay và dùng được Calibre | Đi tới [hướng dẫn Calibre không dây](../../kindle-library/references/calibre-wireless.md). Nhánh này không cần USB hay khóa SSH. |

Nếu kênh kết nối đang lỗi, hướng dẫn một thao tác khắc phục và chờ dấu hiệu xác nhận. Tiếp tục kiểm tra hoặc chép sách từ đó. Với yêu cầu chỉ thiết lập, xác minh kết nối và thư mục trước khi mời người dùng đính kèm EPUB.

## Chuẩn bị máy cục bộ

- Xác định hệ điều hành và phiên bản công cụ. Trên macOS, thử OpenSSH tích hợp và Python 3 đã cài. Trên Windows, kiểm tra OpenSSH Client và `py -3` hoặc `python`. Trên Linux, kiểm tra gói `openssh-client` hoặc gói OpenSSH client tương đương và Python 3. Dùng trình quản lý gói sẵn có hoặc bộ cài chính thức cho thành phần còn thiếu. Nếu hệ điều hành hiện yêu cầu cấp quyền, để người dùng xử lý lời nhắc đó.
- Chạy công cụ từ máy có quyền truy cập mạng cục bộ của Kindle. Nếu AI đang ở máy ảo hoặc phiên cloud không truy cập LAN, chuyển sang agent chạy trực tiếp trên máy người dùng.
- Trên Kindle, mở KOReader và bật Wi-Fi trên cùng mạng với máy tính. Vào **bánh răng → Network → SSH server** và đọc IP/cổng đang hiển thị. Mặc định thường là `2222`, tài khoản trên Kindle là `root`. Dùng địa chỉ hiện tại của đúng thiết bị. [KOReader SSH](https://github.com/koreader/koreader/wiki/SSH)

## Ghép khóa cho máy mới

1. Kiểm tra cấu hình Kindle chuyên dụng đã có. Nếu chưa có khóa dành riêng, tạo cặp ECDSA P-256 bằng `ssh-keygen -t ecdsa -b 256 -f <đường-dẫn-tệp-khóa-mới>`. Chọn tên chưa tồn tại và giữ khóa bí mật trên máy này. Nếu có passphrase, nạp khóa qua `ssh-agent` trước khi chạy script.
2. Dùng nhánh SFTP đã chọn để thêm một dòng từ file `.pub` vào `/mnt/us/koreader/settings/SSH/authorized_keys`. Kiểm tra đường dẫn trong mục **SSH public key** nếu vị trí khác. Giữ nguyên các dòng hiện có và tránh thêm lại cùng khóa. Khi đi qua USB, dùng đường dẫn `koreader/settings/SSH/authorized_keys` trên ổ Kindle. Nếu hệ điều hành chưa hiện ổ, nhờ người dùng thoát KOReader về thư viện Kindle gốc rồi cắm lại. Giữ **Login without password (DANGEROUS)** ở trạng thái tắt. [Ghép khóa công khai trong KOReader](https://github.com/koreader/koreader/wiki/SSH#secure-your-ssh-server-with-a-ecdsa-key-pair)
3. Tạo file `~/.ssh/kindle_epub_wifi.conf` riêng cho thiết bị. Thay IP và cổng bằng giá trị đã xác minh. Nếu dùng khóa hoặc file known hosts ở chỗ khác, điền đường dẫn thực tế.

   ```sshconfig
   Host kindle-koreader
       HostName <IP-hien-tai>
       Port 2222
       User root
       IdentityFile ~/.ssh/kindle_epub_wifi_ecdsa
       IdentitiesOnly yes
       UserKnownHostsFile ~/.ssh/kindle_epub_wifi_hosts
       StrictHostKeyChecking yes
   ```

4. Đăng ký khóa máy chủ đã xác minh vào file known hosts riêng. Có thể lấy fingerprint đã ghép trên máy cũ bằng `ssh-keygen -lf <known-hosts-file>` và đối chiếu với khóa trả về từ IP/cổng hiện tại. Nếu chưa có bản ghi, nhờ người dùng xác nhận khóa qua một nguồn đáng tin cậy trước khi ghép. Nếu IP đổi nhưng fingerprint vẫn khớp, cập nhật địa chỉ và bản ghi cho IP mới. Nếu fingerprint lệch, xác minh lại Kindle và nguyên nhân thay đổi trước khi sửa bản ghi.
5. Chạy `python3 scripts/kindle_transfer.py check`. Mở thư mục đích từ trình quản lý tệp nếu cần đối chiếu. Giữ cấu hình và khóa riêng trên máy đã ghép. Gói skill dùng để chia sẻ gồm hướng dẫn và script.

## Khi công cụ báo lỗi

| Lỗi | Xử lý |
| --- | --- |
| `No route to host` trên macOS dù cùng mạng | macOS có thể đang chặn ứng dụng chạy AI. Mở **System Settings → Privacy & Security → Local Network**, bật cho ứng dụng đó (Codex có thể hiện tên ChatGPT), rồi mở lại ứng dụng. |
| Timeout hoặc connection refused | Giữ Kindle sáng màn hình. Trong KOReader, tắt **SSH server**, đợi 3 giây rồi bật lại, vì dấu tích có thể vẫn hiện khi server đã dừng. Kiểm tra hai máy cùng mạng, không phải mạng khách. |
| IP đổi liên tục | Script tự tìm lại. Nếu muốn cố định, đặt địa chỉ dành riêng (DHCP reservation) cho Kindle trong router. |
| Cắm USB nhưng máy tính không thấy ổ Kindle | Rút cáp, thoát hẳn KOReader về thư viện Kindle gốc, rồi cắm lại tới khi Kindle hiện **USB Drive Mode**. |
| Permission denied (publickey) | Kiểm tra khóa được chọn, khóa công khai đúng trong tệp authorized_keys, và trạng thái ssh-agent nếu khóa có passphrase. |
| Host key verification failed | Xác minh thiết bị và fingerprint trên kênh tin cậy để cập nhật đúng bản ghi. |
| Thư mục đích thiếu hoặc không ghi được | Xem thư mục sách thực tế trong KOReader và dùng `--remote-dir` khi đã xác minh. |
| SFTP thành công, Home chưa hiện sách | Mở thư mục sách trong trình quản lý tệp. Nếu cần làm mới danh sách, thử mở lại KOReader sau khi người dùng đã lưu trang đọc. [Chuyển tệp trong KOReader](https://koreader.rocks/user_guide/) |
