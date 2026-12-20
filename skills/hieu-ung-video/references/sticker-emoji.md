# Sticker emoji động (`scripts/sticker.py`)

Hai bộ: 64 emoji 3D Fluent (MIT, có sẵn trong repo) và 44 emoji tự chuyển động Google Noto (CC BY 4.0, phải ghi nguồn, tải bằng lệnh; xem mục cuối).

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

## Emoji tự chuyển động (Google Noto, 44 cái)

Emoji tự động sẵn: pháo giấy bung, biểu đồ vẽ dần, cây non mọc, tim đập, tay vỗ… Bảng 3 khung mỗi emoji: [assets/sticker/bang-dong.jpg](../assets/sticker/bang-dong.jpg). Danh sách: `assets/sticker/noto-dong.json`.

**Giấy phép CC BY 4.0: dùng được cho video, phát sóng, thương mại, nhưng BẮT BUỘC ghi nguồn**, ví dụ dòng cuối video hoặc phần mô tả: `Emoji động: Google Noto Emoji Animation, giấy phép CC BY 4.0`. Lệnh tự nhắc câu này mỗi lần dùng.

```powershell
python scripts/tai_sticker.py --noto --xem      # xem sẽ tải gì
python scripts/tai_sticker.py --noto            # tải 44 file WebP (~13 MB) vào assets/sticker/noto/, không lên git
python scripts/sticker.py vao.mp4 ra.mp4 --dan dong-phao-giay,0.7,0.4,220,1,4,bat --dan dong-tang,0.3,0.4,220,1,4,tinh
python scripts/sticker.py --bang-dong bang-dong.jpg
```

- Gọi bằng `dong-<tên>` trong `--dan`; mọi kiểu chuyển động ở trên vẫn dùng chung (emoji vừa tự động, vừa bật/nảy/lắc).
- Emoji **bắt đầu từ khung đầu đúng lúc hiện lên** rồi lặp vòng, không chạy dở từ giây 0 của video.
- Lần đầu dùng một emoji, script tách WebP thành khung PNG 25 hình/giây (cạnh 320 px) và lưu tạm trong `noto/.khung/` (cả 44 cái khoảng 80 MB, không lên git). ffmpeg trên máy không đọc được WebP động nên phải tách bằng Pillow.
- `dong-phao-hoa` có **nền xanh đậm** theo thiết kế gốc, không trong suốt: chỉ hợp đặt trên nền tối.
- Nhóm: cảm xúc (12), bàn tay (7), lễ hội (7), tin tức (9), địa phương (3), số liệu (5), mục tiêu (1).

## Kiểm

Test `tests/test_sticker.py` (10 bài): đủ file và giấy phép, chặn SVG/WebP độc, tham số sai, render thật từng kiểu (chưa tới giờ không có, đúng giờ có, đúng chỗ); emoji động: đọc đúng thời lượng từng khung, tách đúng nhịp 25 hình/giây, render thật bắt đầu từ khung đầu đúng lúc hiện và lặp vòng. Đã thử phá vị trí, giờ, bỏ đoạn "bắt đầu đúng lúc", sai nhịp khung: test đều báo lỗi.

**Chưa kiểm:** chưa dùng trên video thật của kênh.
