# Làm một lần cho đúng: khóa cảnh, chọn kiểu trước, chép phim bằng một đường

Rút từ phóng sự tổng kết 2026 của Công an xã An Thạnh Thủy (01–02/01/2027, 9:04, chiếu hội nghị). Người dùng:
*"kêu có nhiu đó thay ảnh tùm lum luôn"*, *"làm là phải hỏi tôi"*, *"tránh sửa đi sửa lại nhiều lần"*.
Bổ sung cho [quy-trinh-ky-tung-khau.md](quy-trinh-ky-tung-khau.md), không thay.

## Vì sao phải sửa đi sửa lại

| Làm lại | Nguyên nhân | Từ nay |
|---|---|---|
| Cảnh đã duyệt bị thay | Sửa vài cảnh lặp, tiện tay đổi cả cảnh khác; không có gì so với bản đã duyệt. Đo lại hai bản tối 01/01: bản sửa 19:53 khác bản được duyệt 20:14 ở 18 khúc | `duyet-nhap` khóa từng cảnh; đổi cảnh nào phải có lời người dùng cho cảnh đó (`doi-canh`); máy so trước khi giao |
| Dải vàng làm 3 vòng | Dựng theo ý mình rồi mới nhận ảnh mẫu; sau đó mới biết cần chuyển động, mỗi cảnh một kiểu | Hỏi ảnh mẫu, gửi bảng 4 kiểu trên khung hình thật, chọn xong mới làm cả phim |
| Chữ ký cuối phim làm 3 lần | Sửa từng lần theo lời chê | Gửi 4 kiểu cùng lúc trên nền thật: chốt ngay lần đó |
| Các cổng kiểm đều không chạy | Chốt chặn chỉ bật khi mở phiên trong thư mục att-news; dự án không có `chot.json`; lệnh chép phim nằm trong file `.sh` | Chốt đọc cả file `.sh/.ps1/.bat`; việc đầu tiên của mọi video là `phieu_chot.py nhan` |

## Thứ tự bắt buộc

1. **Nhận việc:** `phieu_chot.py nhan <dự án> "<lời giao>"`. Chưa có phiếu thì không dựng, kể cả khi người dùng giục nhanh.
2. **Gói mẫu, một lần:** giọng, tiêu đề, thẻ, banner, **hiệu ứng** (`--hieu-ung`), bảng cảnh. Người dùng xem và chọn hết trong một lượt.
   Mỗi thứ còn phân vân thì gửi **2–4 kiểu cạnh nhau trên khung hình thật của chính video này**, đánh số để chọn.
   Hỏi luôn trong lượt này: có ảnh hay video mẫu không, áp dụng cho cảnh nào, mấy bản (có/không logo), nhạc to cỡ nào.
3. **Bản nháp cả phim** → người dùng xem → `phieu_chot.py duyet-nhap <dự án> "<nguyên văn>"`. **Từ đây bảng cảnh bị khóa.**
4. **Góp ý chỗ nào sửa đúng chỗ đó.** Muốn đổi thêm cảnh khác: gửi ảnh cũ và mới cạnh nhau, chờ gật, rồi
   `phieu_chot.py doi-canh <dự án> v12 "<nguyên văn>"` (dự án không dùng khuôn: ghi khúc giây, vd `312:318`).
5. **Dựng một lần.** Hiệu ứng gắn vào từng cảnh riêng, không gom vào một lệnh ffmpeg dài (lệnh gom 23 dải lụa và 53 chỗ chuyển cảnh bị treo).
6. **Kiểm** `phieu_chot.py do`: có thêm mục `khop_ban_duyet` (`so_ban_duyet.py`). Người khác kiểm riêng như cũ.
7. **Giao** chỉ bằng `phieu_chot.py xuat`. Hai bản có/không logo thì kiểm từng bản.

Người dùng mệt hoặc giục thì càng phải giữ thứ tự này: gửi ít thứ hơn mỗi lượt, không bỏ bước.

## Máy so bản đã duyệt đo thế nào

- Dự án dùng khuôn Excel: so lịch (mỗi cảnh lấy clip nào, từ giây nào). Đổi độ dài vì đổi giọng thì không tính là đổi cảnh.
- Dự án khác: so phim, 2 khung mỗi giây, trên đường nét. Ngưỡng 0,75 đo trên 57 cảnh thật: cảnh giữ nguyên (cả khi thêm lụa vàng) thấp nhất 0,87,
  hai cảnh khác nhau cao nhất 0,62. Khác liên tục 1,5 giây mới báo, vì chuyển cảnh chỉ chạm 2 khung.
- **Không thấy được:** đổi chữ nhỏ, sai lời đọc, đổi màu. Vẫn phải xem và nghe.
- Phim chèn thêm đoạn ở giữa thì mọi cảnh sau bị lệch giờ và bị báo: gửi lại bản nháp để duyệt.

## Dải lụa vàng, chuyển cảnh, thẻ kết

| Việc | Lệnh | Đã chốt |
|---|---|---|
| Dải lụa vàng | `motion-graphics-tan/scripts/lua_vang.py --bang khung.jpg`, rồi `--gan canh.mp4 --goc tren --hat 3` | Mỗi cảnh một `--hat`; chỉ cảnh ngoài trời đẹp, không đặt ở cảnh phỏng vấn; góc không có mặt người, cờ, bảng hiệu; nên có ngay đầu phim |
| Chuyển cảnh giữ nguyên độ dài | `hieu-ung-video/scripts/chuyen_canh_giu_dai.py` | 16 khung (0,64 giây); 22/53 chỗ là `mo`, còn lại xen `zoom`, `vut`, `sang`, `khoi`; không quá 2 chỗ liền nhau cùng kiểu |
| Thẻ kết laser có chữ ký | Remotion `KetLaser`, `caoLogo: 0.1` để chừa chỗ phía dưới; chữ bằng `bo_chu.py` kiểu `ky` | Render 30 hình/giây 150 khung rồi chạy 25 hình/giây = đúng 6 giây |
| Mức nhạc | trộn tiếng | dưới lời đọc −6,5 dB, dưới phỏng vấn −14 dB, đoạn không lời −1 dB; cả phim −14,1 LUFS, đỉnh ≤ −0,9 dBFS |

**Không áp dụng** lụa vàng và chuyển cảnh `khoi`, `vut` cho tin buồn. Mức nhạc trên đo với một bản nhạc; nhạc khác phải nghe lại.

## Máy yếu: chạy nhẹ

Mỗi lúc **một** việc, kể cả bài kiểm và máy so phim. Sáng 02/01/2027 máy tắt ngang khi chạy bài kiểm cùng lúc với so phim;
hai file vừa ghi thành toàn số 0. Sau mỗi lần tắt ngang: dò file mới ghi có toàn byte 0 không rồi mới làm tiếp.
