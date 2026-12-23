# Quy trình phóng sự trao quà / tri ân (giọng đọc + tiếng thật + đồ họa CapCut)

Rút từ video "Tri ân thương binh – trao sổ tiết kiệm 1,4 tỷ đồng" (xã An Thạnh Thủy, 23/12/2026, 3:24).
Dự án mẫu: `kenh/du-an/tri-an-thuong-binh-vingroup/` (`lich.py`, `dung.py`, `tron.py`, `ghep.py`, `soi_mat.py`).

## Chốt ngay đầu, trước khi dựng

| Hỏi | Lần này chốt |
|---|---|
| Đoạn nào giữ **tiếng thật**, của ai, chức danh viết đúng thế nào | Bà Thảo (C0504), trao sổ (C0510), ông Tú (C0502), ông Lợi (C0511); chức danh người dùng sửa 2 lần ("ấp Bình Thọ", không phải "xã") |
| Phỏng vấn có phụ đề không | **Chỉ banner tên**, không phụ đề |
| Banner tên | Banner tin tức mới: `banner_dai.py thuc-hien --mau do --chu "NHÃN|Tên – Chức danh"` (không dùng lower-third trơn) |
| Thẻ mở đầu / kết | Mở đầu sau hook (6 s) = KetLaser Remotion nền navy (`nen:"navy"`, `tieuDe:" "`, `donVi:""`, `loiMoi:""`) 0–3 s: tia laser vẽ logo **giống thẻ kết**; 3–3,5 s logo thu nhỏ bay lên; từ 3,5 s chữ vàng phát sáng (`bo_chu.py que-huong --dat giua --rong 0.86`, dòng dưới ghi rõ số lượng: "trao 2 sổ tiết kiệm 1,4 tỷ đồng"). Không tự vẽ laser giả. Thẻ xanh lá KetLaser **chỉ ở cuối** |
| Logo góc | **Logo màu ATT NEWS** (A đỏ, T xanh lá, T xanh dương + ô NEWS), rộng 230 px, cách mép 5% (x = W−230−96, y = 54). Cắt từ khung KetLaser cuối theo **khung chữ nhật bo góc**, không tách nền bằng so màu (mất chữ T xanh lá, ô NEWS trùng màu nền). Soi phóng to đủ 3 màu trước khi dựng. Bản `att-news-trang-bong.png` chỉ để đóng dấu ảnh |
| Clip thô bị xoá | Hỏi lại danh sách clip trước khi dựng; không dùng clip người dùng đã xoá |

## Chữ CapCut: ít mà đúng chỗ

- Chỉ đặt chữ ở hook, câu mở, câu có ngày/địa điểm, câu chốt ý. Bỏ ở cảnh chỉ minh hoạ (lần này bỏ 5/12 chỗ).
- **Không chữ trên cảnh có tấm bảng/biểu trưng đang trao** (bảng đỏ "Tri ân… 700.000.000 VND"): để bảng hiện rõ.
- Không che mặt: chạy `soi_mat.py` (YuNet trên khung gốc, so với khung đã đặt chữ, mỗi 0,4 s). Bỏ qua khung chớp sáng/mờ đen (chữ chiếm > 60% khung).
- Phụ đề karaoke tự ngắt dòng không tách tên riêng: nối tên bằng dấu cách không ngắt (U+00A0) rồi `split(' ')`.

## Hình

- Đo rung trước khi chọn đoạn: `scripts/do_rung.py CLIP vao ra` (ngưỡng 1,5 px ở 320 rộng). Khúc rung không có lời → cắt; khúc rung đang có người nói → `deshake=rx=32:ry=32` (rx, ry phải là bội của 16) + cắt viền 6%.
- Xem trước: `dung.py --khung id:t,...` → ghép bảng 4 cột gửi người dùng **trước** khi render cả video.

## Tiếng (đã duyệt)

| Lớp | Mức |
|---|---|
| Giọng đọc | −16 LUFS từng câu |
| Tiếng thật | −18 LUFS, highpass 80 Hz |
| Nhạc dưới giọng / thẻ | −17 dB so với nhạc chuẩn −16 (người dùng bảo "to hơn xíu", trước là −21) |
| Nhạc dưới tiếng thật | −27 dB |
| Nhạc hook / mở / kết | −7 / −6 / −6 dB |
| Tiếng đồ họa | **Không dùng** tiếng của chữ CapCut, banner, riser, impact (người dùng nghe thành "u u"); whoosh/pop còn lại highpass 250 Hz |
| Tạp âm | Tiếng thật và tiếng nền clip: `afftdn=nf=-28:tn=1`, highpass 100–150 Hz |
| Tổng | −14,5 LUFS, đỉnh −1,4 dB (loudnorm TP=−2,0 vì AAC đẩy đỉnh lên ~0,6 dB) |

## Thời gian đo được (máy này, ưu tiên thấp, từng việc một)

Dựng 25 đoạn 1080p (204–206 s): 11–16 phút. Trộn tiếng + ghép: 2–8 phút. Đổi logo = dựng lại toàn bộ hình; đổi nhạc chỉ cần trộn + ghép.

## Lỗi quy trình cần tránh

- Vòng chờ nền kiểu `until grep …; do sleep` dễ kẹt mãi (điều kiện không bao giờ đúng). Chờ bằng thông báo xong việc, rồi mới chạy bước sau.
- Hook `guard_video` chặn chạy ffmpeg khi đang có ffmpeg khác: xếp việc nối tiếp, không song song.
- Lệnh `--khung` dừng giữa chừng thì các ảnh sau là **ảnh cũ**: đếm số ảnh in ra trước khi ghép bảng.
