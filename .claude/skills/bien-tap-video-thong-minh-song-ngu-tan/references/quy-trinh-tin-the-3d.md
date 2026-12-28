# Quy trình tin 2–3 phút có thẻ 3D, và lỗi cần tránh

Rút từ video "Gia cố đê phía sau cống kênh Cộng Đồng" (28/12/2026, 2:41, 27 khúc hình, 5 thẻ, 3 banner). Người dùng nhận
bản này với lời "thôi dc rồi"; người dựng tự chấm 8,3/10 và người dùng vẫn chê **giọng đọc chưa tự nhiên, chưa cảm xúc**.

## Thứ tự làm

| # | Việc | Xong khi |
|---|---|---|
| 1 | Kịch bản: câu mở dưới 8 chữ, vào thẳng chuyện; `chuan_loi.py` | 0 lỗi |
| 2 | **Chốt giọng trước mọi thứ**: đọc thử 15–20 s, gửi nghe, chờ người dùng chọn | người dùng nói được |
| 3 | Đọc cả bài, `nghe_lai.py <dự án>` | câu lệch đã nghe lại bằng tai |
| 4 | `soi_lich`: mỗi góc quay một lần, rung dưới ngưỡng | 0 lỗi |
| 5 | Chỗ không có cảnh hợp mới làm thẻ. Vẽ thẻ **sau khi có giọng cuối**, dư 0,3 s | thẻ dài hơn cảnh |
| 6 | Banner: ảnh thử trên khung hình thật, rồi `khuon.py do-hoa` | không che mặt, cách phụ đề |
| 6b | **Gửi gói mẫu**: `phieu_chot.py mau`, chờ, `duyet-mau` | có nguyên văn lời duyệt |
| 7 | `khuon.py dung` → `tron` → `ghep` | |
| 8 | Bảng 32 khung xem mắt, `phieu_chot.py do`, `nghe_lai.py --tron` | |

## Lỗi đã gặp

| Lỗi | Tránh bằng |
|---|---|
| Dựng xong cả phim mới đổi giọng: đọc lại 24 câu, dựng lại 20 cảnh, nối đuôi 2 thẻ | Bước 2 trước bước 4 |
| Giọng "gò": kéo chậm bằng `atempo`, nén `acompressor`, `loudnorm` một lượt | Không kéo, không nén. Ấm bằng `--am`, to nhỏ bằng tăng cố định + `alimiter` |
| Đổi hồ sơ, kiểu đọc, nhịp ghép 5 mẫu vẫn chưa tự nhiên | Hết 2 lần chỉnh thì dừng. Xin **mẫu ghi âm mới** đọc có cảm xúc, hoặc người dùng tự đọc |
| Câu 1–3 chữ quan trọng đọc riêng bị líu ("nứt" → "nít") | Đọc liền với câu sau rồi cắt ở khoảng lặng |
| Đổi giọng làm câu dài ra, thẻ `.mov` hết khung trước cảnh | `khuon.py dung` chặn. Thẻ vẽ theo tham số thời gian nên chỉ vẽ thêm đuôi rồi nối |
| Khai banner trong Excel nhưng chưa `do-hoa`: máy lặng lẽ dựng không banner | `khuon.py dung` chặn |
| Zoom vào giữa làm cắt đỉnh đầu | Có người: tâm zoom dọc (cy) 0–0,1, zoom ≤ 1,16; xem khung đầu và cuối cảnh |
| Chỉ muốn tiếng laser | Excel, ô Tiếng đồ họa: `chỉ laser` |
| Máy sập nguồn 2 lần: nén bản xem nhanh ngay sau khi ghép; nạp whisper lớn 4 luồng | Gửi thẳng bản ghép, không nén thêm; `nghe_lai.py` (small, 2 luồng) |

## Số đã chốt

- 5 thẻ chiếm 58/161 s (36 %) là **hơi nhiều**; lần sau giữ dưới 25 %, và xin một câu nói thật 8–10 s tại hiện trường.
- Tiếng thật: 2 khoảng, mỗi khoảng 5,6 s. Cả bài −14,6 LUFS, đỉnh −1,8 dB.
- Banner `tin-xa --mau do`, hiện sau 0,6 s, dời lên 22 điểm ảnh để không chạm phụ đề.
- Thẻ: mỗi thẻ một màu nền sáng, không quầng quang; tiêu đề mở đổi màu, kiểu chữ theo từng video.
