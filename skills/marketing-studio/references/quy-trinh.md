# Quy trình 8 bước — đầu vào, đầu ra, cổng duyệt

Mỗi bước là một việc riêng, xem lại được. Bước sau đọc kết quả **đã duyệt** của bước trước; chuỗi chỉ là gợi ý,
không tự cho phép đăng bài, tiêu tiền hay dùng tài khoản. Mọi file nằm trong `mk/<YYYY-MM-DD>-<ten>/` (tạo bằng `mk_du_an.py`).

| # | Bước | Cần hỏi (chỉ hỏi cái thiếu, tối đa 3 câu) | Đầu ra | Cổng duyệt |
|---|---|---|---|---|
| 1 | Brief | sản phẩm/dịch vụ, khách hàng, kênh (Facebook, Zalo, TikTok, YouTube), một lời kêu gọi, độ dài, tư liệu có sẵn, hạn, ai duyệt | `brief.md` | người dùng xác nhận brief |
| 2 | Thương hiệu | màu, logo, font, giọng văn, câu cấm, linh vật | `thuong-hieu.md` | làm một lần, sửa khi đổi |
| 3 | Kịch bản | điều gì phải giữ nguyên chữ; số liệu nào đã có nguồn | `kich-ban.md` | duyệt chữ trước khi đọc giọng |
| 4 | Storyboard | — | `storyboard.md`, `storyboard.json` | duyệt bảng cảnh |
| 5 | Dựng | — | `edl.md` (có footage), `phim/` (HyperFrames), `xem-thu.mp4` | **duyệt bản xem thử trước khi render thật** |
| 6 | Giọng, nhạc | giọng nào, nhạc nào (giấy phép) | `giong/`, `nhac.txt` | gửi 10–20 s giọng nghe thử trước khi đọc cả bài |
| 7 | Xuất + kiểm | nền tảng nào | `xuat/*.mp4`, `*.srt`, `qc.md` | `qc.md` phải ĐẠT |
| 8 | Bài đăng | giờ đăng, hashtag | `dang-bai.md` | **không tự đăng** |

## Bước 1 — brief.md (mẫu do `mk_du_an.py` tạo)

Mục tiêu kinh doanh · một chỉ số chính (lượt nhắn tin, đơn, lượt gọi) · khách hàng (bối cảnh, nỗi đau, điều mong muốn,
lý do còn ngại) · lời hứa một câu · bằng chứng đã có · lời kêu gọi · kênh + khổ · độ dài · tư liệu (đường dẫn) · hạn · người duyệt.

## Bước 8 — dang-bai.md

Mỗi kênh: câu mở (≤ 125 ký tự trước "Xem thêm"), thân 2–4 dòng, lời kêu gọi, hashtag chỉ khi có ích, dòng ghi công nhạc,
alt text. Facebook/Zalo: kèm số điện thoại/địa chỉ do người dùng đưa. TikTok: câu mở nằm trong 3 s đầu video, không chỉ trong caption.
Đo: một sự kiện cho mỗi bài (nhắn tin, gọi, bấm link) và ngày xem lại kết quả.

## Chất lượng chung (trước khi bàn giao)

1. Mọi con số có nguồn hoặc ghi "CẦN XÁC NHẬN".
2. Lời kêu gọi, khán giả, ngôn ngữ, khổ hình khớp mục tiêu.
3. Không có hành động bên ngoài chưa được duyệt (đăng, chi tiền, gửi tin).
4. Video: phụ đề đọc được, trong vùng an toàn, âm thanh cân, không khung đen, đúng khổ (`mk_kiem.py`).
5. Tên file, đường dẫn rõ; tư liệu gốc tách khỏi file xuất.
