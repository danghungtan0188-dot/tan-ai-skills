# Dựng từ footage có sẵn

Giữ mọi file gốc. Bản xem thử vào `mk/<dự án>/xem-thu.mp4`, bản xuất vào `mk/<dự án>/xuat/`.
Video người nói cần cắt theo lời → `video-use`. Nhiều clip thô kiểu sự kiện → `dung-video-su-kien`.

## Nhận tư liệu

Ghi vào `edl.md`: đường dẫn, độ dài, fps, độ phân giải, có tiếng không (ffprobe), ngôn ngữ, khuôn mặt/thông tin cá nhân cần
đồng ý, quyền dùng nhạc/giọng/logo. Hỏi đoạn nào phải giữ nguyên lời trước khi cắt phỏng vấn, lời khen của khách.
Kiểm watermark/logo đơn vị khác trong clip (đã gặp: clip có "HTVL HD", "www.tnclc…") — cắt khung hoặc bỏ clip, báo người dùng.

## Bảng quyết định dựng (EDL) — lập trước mọi lần render dài

| Vào–ra | Clip nguồn | Giữ / bỏ | Thay đổi hình | Thay đổi tiếng | Chữ / đồ họa | Lý do |
|---|---|---|---|---|---|---|

Mỗi đoạn một ý. Video ngắn: kết quả hoặc nỗi đau trong 1–2 s đầu, bỏ khoảng chết, một lời kêu gọi ở cuối.

## Thông số

| Bản | Khung | fps | Ghi chú |
|---|---|---|---|
| TikTok / Reels / Shorts | 1080×1920 | giữ fps nguồn | mặt và chữ ở giữa vùng an toàn |
| Bảng tin vuông | 1080×1080 | giữ fps nguồn | đổi khung có chủ đích, không cắt chữ |
| YouTube / web | 1920×1080 | giữ fps nguồn | chỉ khi nguồn ngang |

Không đổi fps trừ khi buộc phải (ATT phát sóng 25 fps). Giữ một bản gốc chất lượng cao + bản H.264 cho từng nền tảng (`mk_xuat.py`).
Phụ đề SRT luôn xuất file riêng kể cả khi đã đốt vào hình.

## Cắt bằng FFmpeg

`-threads 2`, mỗi lệnh chỉ `-i` một file một lần (đọc một file hai lần thì treo — hook chặn), cắt trúng khung chìa khóa
khi chép thẳng (`-c copy`), còn lại mã hóa lại `libx264 -preset faster -crf 18-20`. Sửa một chỗ sau khi giao: chỉ dựng lại
đoạn giữa hai khung chìa khóa rồi nối, không dựng lại cả phim.
