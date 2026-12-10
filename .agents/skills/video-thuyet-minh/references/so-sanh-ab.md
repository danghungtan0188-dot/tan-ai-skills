# Khuôn video so sánh A – B (dọc 9:16)

Video ngắn giải thích hai thứ hay bị nhầm, hoặc so sánh cũ với mới: quy định cũ và quy định mới, trước và sau khi làm đường, lúa thường và lúa hữu cơ.
Lệnh: `scripts/so_sanh_ab.py`. Chỉ dùng PIL và ffmpeg, chạy nhẹ trên máy yếu.

## Bố cục 1080×1920

| Vùng | Vị trí | Nội dung |
|---|---|---|
| Hai thẻ | y 110–790, mỗi thẻ 400×680 | Ảnh (nếu có) hoặc chữ A/B to, tên ở dưới. Huy hiệu đúng/sai hiện ở câu cuối |
| VS | tâm giữa hai thẻ | Vòng tròn hồng |
| Nhãn kênh | y 838 | "KÊNH · TIÊU ĐỀ" chữ nhỏ |
| Chữ chạy | y 900–1240, rộng 860 | Mỗi lần một câu, từ khóa tô hồng và gạch chân. Cỡ chữ 60, tự lùi xuống 44, tối đa 3 dòng, các dòng dài gần bằng nhau |
| Điểm khác | y 1280–1540 | Ý ngắn cộng dồn dưới mỗi bên |
| Trống | y 1540 trở xuống | Chừa chỗ cho chữ và nút của TikTok, Reels |

## Nhịp

- Câu 1 vào lúc 0,55 s.
- Câu sau vào sau câu trước 0,32 s nếu cùng bên, 0,42 s nếu đổi bên.
- Câu đang nói về A thì thẻ A phóng 1,05 lần, thẻ B thu 0,96 lần và mờ 55 %. Nói về B thì ngược lại. Câu nói chung (`ca-hai`) thì hai thẻ bằng nhau.
- Câu cuối được giữ đến hết video, video dài thêm 1,5 s sau khi giọng đọc xong.
- Độ dài mỗi câu lấy từ file giọng thật (ffprobe), không ước lượng. Chưa có giọng thì ước 0,30 s mỗi từ, chỉ để xem nhịp.
- Không kéo giãn khoảng nghỉ để video dài hơn. Video ngắn thì thêm câu.

## Các bước

```powershell
python scripts/so_sanh_ab.py so-sanh.json --ra ra.mp4 --xem            # in bảng nhịp, không ghi gì
python scripts/so_sanh_ab.py so-sanh.json --tach-loi giong/            # ghi loi-01.txt… để đọc giọng
#   đọc từng file bằng tan-giong-doc-ban-tin, đặt tên loi-01.wav, loi-02.wav…
python scripts/so_sanh_ab.py so-sanh.json --ra ra.mp4 --khung 2.0      # chụp một khung để soi trước
python scripts/so_sanh_ab.py so-sanh.json --ra ra.mp4 --giong giong/   # dựng thật
```

`so-sanh.json`:

```json
{"kenh": "ATT NEWS", "tieu_de": "Giấy phép xây dựng: cũ hay mới?",
 "a": {"ten": "Quy định cũ", "dau": "sai"},
 "b": {"ten": "Quy định mới", "anh": "anh/moi.jpg", "dau": "dung"},
 "loi": [
   {"chu": "Trước đây nhà ở nông thôn *phải xin phép*", "ben": "a", "diem": "Phải xin phép"},
   {"chu": "Nay nhà dưới 7 tầng *được miễn*", "ben": "b", "diem": "Miễn giấy phép",
    "doc": "Nay nhà dưới bảy tầng được miễn"},
   {"chu": "Nhớ *hỏi xã* trước khi xây", "ben": "ca-hai"}]}
```

- `chu` là chữ hiện trên màn hình, từ khóa bọc trong `*...*`.
- `doc` là chữ đưa vào giọng đọc. Bỏ trống thì dùng `chu` (bỏ dấu `*`). Ghi số bằng chữ ở đây nếu giọng đọc số sai.
- `ben` nhận `a`, `b`, `ca-hai` hoặc để trống.
- `diem` (cần `ben` là a hoặc b) là ý ngắn hiện dưới thẻ, tối đa 2 dòng.
- `dau` nhận `dung` hoặc `sai` (tùy chọn): huy hiệu đúng/sai hiện ở câu cuối. Bỏ trống khi hai bên không có bên nào sai, như cũ và mới.
- `mau` (tùy chọn, `#RRGGBB`) là màu riêng của mỗi bên.

## Luật

- Dàn ý 8–12 câu, dài 25–40 s: mở bằng A, mở bằng B, câu hỏi, 2–3 câu về A, 2–3 câu về B, so trực tiếp, chốt.
- Số liệu và tên trên màn hình phải có trong nguồn (kiểm bằng `kiem_caption.py --kich-ban`).
- Ảnh trên thẻ phải là ảnh có quyền dùng, ghi nguồn như video thường. Không có ảnh thì để chữ A/B.
- Lỗi đầu vào (thiếu tên, `ben` sai, dấu `*` lẻ, câu quá dài cho 3 dòng, thiếu file giọng) làm lệnh dừng với exit 2 và báo rõ chỗ sai.
- Trước khi giao: xem bảng khung (5 khung) và nghe lại giọng so với kịch bản.

Nguồn ý tưởng: bố cục và nhịp học từ [Cuongyd196/auto-compare-video](https://github.com/Cuongyd196/auto-compare-video) (MIT). Mã ở đây viết lại bằng Python, không chép mã gốc.
