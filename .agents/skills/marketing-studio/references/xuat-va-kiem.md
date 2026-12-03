# Xuất đa nền tảng và kiểm

## Xuất — `mk_xuat.py <master.mp4> [--khung 9:16,1:1,16:9] [--xem]`

- Từ một bản gốc tạo đủ khổ: khổ khác tỉ lệ thì đặt hình gốc giữa nền mờ của chính nó (không méo, không cắt chữ).
  Muốn khổ dọc thật sự (chữ to, bố cục riêng) thì dựng bản dọc riêng bằng HyperFrames — nền mờ chỉ là bản phụ.
- Tiếng −14 LUFS, đỉnh −1,5 dBTP, loudnorm 2 lượt linear. Chép `.srt` cùng tên nếu có.
- H.264 `yuv420p`, `+faststart`, AAC 48 kHz 192–256 kbps, nhãn màu BT.709.
- `--xem` in lệnh sẽ chạy, không ghi file (chạy thử).

## Kiểm — `mk_kiem.py <video.mp4> [--khung 9:16] [--lufs -14]`

Đo thật, không tin lời script dựng ("báo lỗi to khi bản render nói dối"):

| Mục | Cách đo | ĐẠT | SỬA | CHẶN |
|---|---|---|---|---|
| Khung hình | ffprobe | đúng khổ yêu cầu | — | sai khổ |
| fps, thời lượng | ffprobe | có, > 0 | — | không đọc được |
| Có tiếng | ffprobe + ebur128 | có luồng tiếng, I > −40 | — | câm |
| Độ to | ebur128 | trong ±1 LU so với mục tiêu | lệch 1–3 LU | lệch > 3 LU |
| Đỉnh thật | ebur128 true peak | ≤ −1 dBTP | −1…0 | > 0 (vỡ tiếng) |
| Khung đen | blackdetect | không có | có ≤ 0,5 s (thường là mờ đầu/cuối) | > 0,5 s giữa phim |
| Bảng khung | 12 khung đều | người xem soi: chữ trong vùng an toàn, không lộ watermark | | |

Ghi `qc.md` cạnh video. Có CHẶN → không giao. Bảng khung (`*-bang.jpg`) luôn phải **mở ra xem** — "không lỗi" chưa phải "xong".
Bản phát sóng ATT dùng `kenh/scripts/kiem_phat_song.py` (EBU R128 −23 LUFS, nhấp nháy, độ sáng).
