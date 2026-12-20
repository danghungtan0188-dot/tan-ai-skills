# 20 kiểu phụ đề (`scripts/phu_de_kieu.py`)

Xuất file `.ass` (libass có sẵn trong ffmpeg), mở được trong ffmpeg, mpv, Aegisub, VLC. Không cần trình duyệt, không cần render nặng.

## Lệnh

```powershell
python scripts/phu_de_kieu.py --ds                                             # liệt kê 20 kiểu
python scripts/phu_de_kieu.py loi.json ra.ass --kieu karaoke-vang
python scripts/phu_de_kieu.py loi.json ra.ass --kieu danh-dau --khung 9:16 --tu-khoa "bầu cử,20/12"
python scripts/phu_de_kieu.py loi.srt ra.ass --kieu ban-tin-hop
python scripts/phu_de_kieu.py loi.json ra.ass --kieu to-tu-vang --video vao.mp4 --ra-video ra.mp4 --xem   # chạy khô
python scripts/phu_de_kieu.py --bang bang.jpg --khung 9:16                     # bảng xem thử (chụp khung)
```

## Đầu vào

- **JSON mốc từng chữ:** dạng của faster-whisper/whisperX `[{"start","end","text","words":[{"word","start","end"}]}]` hoặc `{"segments": [...]}`. Chữ thiếu mốc (whisperX hay bỏ mốc ở số) được nội suy từ hai bên.
- **SRT:** chỉ có giờ từng câu, nên giờ từng chữ là ước lượng theo độ dài chữ. Script sẽ cảnh báo. Với SRT, dùng kiểu chế độ `cau`; muốn karaoke hay tô từ thì lấy mốc bằng whisper trước (`moc_tung_chu.py`, `video-use/helpers/transcribe.py`).
- Lời đã có kịch bản thì dùng chữ kịch bản (đúng chính tả), chỉ lấy **mốc giờ** từ whisper, không lấy chữ whisper nghe.

## 20 kiểu

| Chế độ | Kiểu | Hợp khi |
|---|---|---|
| Cả câu | `ban-tin`, `ban-tin-hop`, `tai-lieu`, `phong-van`, `phu-de-tren`, `tin-nong`, `mo-dan`, `bung-dong`, `bong-do` | Bản tin, phóng sự, tài liệu, tuyên truyền |
| Karaoke | `karaoke-vang`, `karaoke-xanh` | Mạng xã hội, bài hát, khẩu hiệu |
| Tô từ đang nói | `to-tu-vang`, `to-tu-do`, `danh-dau`, `danh-dau-hong`, `nay-tu`, `neon`, `vien-tim` | Reels/TikTok, video giải thích |
| Từng chữ hiện dần | `tung-tu` | Lời chậm, nhấn từng ý |
| Một chữ to giữa khung | `mot-tu` | Video ngắn nhịp nhanh |

Tin buồn, tưởng niệm: dùng `ban-tin`, `tai-lieu`, `mo-dan`; tránh karaoke, nảy từ, neon, bút dạ quang.

## Luật chống lỗi (đều có test)

- Tối đa 2 dòng một khối. Số ký tự mỗi dòng tính theo khung và cỡ chữ, không quá 42 (chuẩn phụ đề truyền hình).
- Chia khối theo câu; câu dài chia đều thành ít khối nhất, không để một chữ mồ côi.
- Khung dọc (9:16, 4:5): chữ to thêm 30%, đẩy lên khoảng 22% từ đáy để khỏi bị nút bấm TikTok/Reels/Shorts che.
- Karaoke: tổng thời gian tô bằng đúng độ dài khối, chữ bắt đầu tô đúng lúc nói (tính tích lũy, không trôi giờ).
- Tô từ, từng chữ: mỗi sự kiện bắt đầu đúng giờ chữ đó, không chồng nhau. `tung-tu` giữ chỗ cho chữ chưa nói (trong suốt), nên dòng không nhảy.
- Giữ nguyên chữ và dấu tiếng Việt (NFC). Ký tự `{ } \` trong lời bị thay để không phá thẻ ASS.
- Font: Arial, Segoe UI, Times New Roman của Windows (đủ dấu). Test render thật kiểm chữ hiện ra và nằm trong khung.

## Chưa kiểm

- Chưa dùng trên video thật của kênh; bảng xem thử dùng lời mẫu tự viết, mốc giả 0,32 s/chữ.
- Máy không phải Windows cần cài font tương đương, hoặc đổi `font` trong `assets/phu-de-kieu/kieu.json`.
- Phụ đề đè lên mặt người: chạy thêm `phu_de_tranh_mat.py`, hoặc chọn `phu-de-tren`/`phong-van`.
