# Sticker emoji động (`scripts/sticker.py`)

64 emoji của **Microsoft Fluent Emoji**, giấy phép **MIT** (dùng thương mại được, giữ file `assets/sticker/LICENSE-fluent-emoji.txt`). Mỗi emoji có 2 bản:

- `assets/sticker/fluent/<id>.png`: bản 3D 256 px, dùng cho video (ffmpeg).
- `assets/sticker/fluent/<id>.svg`: bản phẳng, dùng trong HyperFrames, Premiere, CapCut (ffmpeg trên máy không đọc SVG).

Bảng xem cả 64: [assets/sticker/bang.jpg](../assets/sticker/bang.jpg). Danh sách và nhóm: `assets/sticker/danh-sach.json`.

## Lệnh

```powershell
python scripts/sticker.py --ds                          # 64 emoji + 6 kiểu
python scripts/sticker.py --ds --nhom tin-tuc
python scripts/sticker.py vao.mp4 ra.mp4 --dan like,0.85,0.25,180,1.0,3.5,bat --xem      # chạy khô
python scripts/sticker.py vao.mp4 ra.mp4 --dan phao-giay,0.5,0.4,220,0,2,nay --dan tim-do,0.2,0.7,140,1,4,troi
```

`--dan id,x,y,cỡ,bắt_đầu,kết_thúc,kiểu`:

- `x, y`: tâm sticker theo tỉ lệ khung (0..1).
- `cỡ`: px cạnh dài, 24–320 (ảnh gốc 256 px, phóng quá sẽ nhòe).
- Giờ tính bằng giây; sticker hiện ít nhất 0,5 s, tự mờ vào 0,15 s và mờ ra 0,2 s.

| Kiểu | Chuyển động | Hợp khi |
|---|---|---|
| `bat` | bật vào, vượt cỡ 10% rồi về (0,35 s) | nhấn mạnh một ý, like, đúng/sai |
| `nay` | nhún lên xuống | pháo giấy, quà, chúc mừng |
| `troi` | trôi nhẹ | tim, lấp lánh, trang trí |
| `lac` | lắc qua lại | cảnh báo, chuông, loa |
| `xoay` | xoay tròn chậm | ngôi sao, lấp lánh |
| `tinh` | đứng yên | hòm phiếu, ghim địa điểm, biểu đồ |

## Nhóm

cảm xúc (12), bàn tay (9), lễ hội (10), tin tức và cảnh báo (16), mũi tên (4), địa phương (8), số liệu (6).

## Luật dùng

- Bản tin nghiêm túc, tin buồn: không dùng emoji mặt cười, pháo; chỉ dùng biểu tượng trung tính (ghim, lịch, hòm phiếu, biểu đồ) và kiểu `tinh` hoặc `bat`.
- Không đặt sticker lên mặt người: soi khung trước, giống luật chữ trên ảnh.
- Mỗi cảnh tối đa 2–3 sticker. Mạng xã hội có thể dày hơn, nhưng không che chữ.
- Thêm emoji: thêm dòng vào `danh-sach.json` (tên thư mục gốc trong kho Microsoft), chạy `scripts/tai_sticker.py --xem` rồi `scripts/tai_sticker.py`. Script ghim commit, kiểm PNG đúng định dạng, SVG không có mã chạy hay liên kết ngoài, mỗi file tối đa 600 KB.

## Kiểm

Test `tests/test_sticker.py`: đủ file và giấy phép, chặn SVG độc, tham số sai, render thật từng kiểu: chưa tới giờ thì không có sticker, đúng giờ thì có, và nằm đúng chỗ. Đã thử phá vị trí và giờ: test báo lỗi.

**Chưa kiểm:** chưa dùng trên video thật của kênh. Chưa có sticker động dạng Lottie: bộ Noto động của Google giấy phép CC BY 4.0, phải ghi nguồn và cần trình duyệt để dựng, nên để sau.
