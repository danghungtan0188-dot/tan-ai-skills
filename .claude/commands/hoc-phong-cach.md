---
description: Học phong cách dựng từ 1–5 video mẫu — đo nhịp cắt/độ to, ảnh ghép, nghe lời bằng whisper, điền 6 yếu tố, dựng thử, ghi góp ý V1→Vn, chốt thành thẻ phong cách và luật
argument-hint: <video mẫu hoặc thư mục> ["muốn học gì: intro, nhịp, chữ…"]
---

Đầu vào: **$ARGUMENTS**

Quy trình đầy đủ: [docs/hoc-phong-cach.md](docs/hoc-phong-cach.md). Video mẫu chỉ để học, không dùng lại hình, tiếng hay nhạc.

1. Video là link mạng và người dùng muốn học → tải vào `Desktop\video\hoc-<ten>.mp4` (`python -m yt_dlp`), không commit.
2. Mỗi video mẫu:
   ```bash
   python scripts/soi_video_mau.py <video> --ra <thu-muc>/<ten> --loi
   ```
   Mỗi lúc chỉ chạy một video (whisper nặng).
   Số cảnh trong `so-do.json` ít hơn hẳn những gì ảnh ghép cho thấy (video đăng lại có khung đứng yên) → chạy lại không `--loi`, thêm `--vung x,y,rộng,cao` bao ô hình thay đổi.
3. Mở **mọi** tờ `anh-ghep-*.jpg`, đọc `loi.txt`, điền 6 yếu tố và **bảng loại cảnh** vào `phong-cach.md`, mỗi ô có mốc giây. Đoạn chuyển động cần soi kỹ → skill `reanimate`.
4. Trình bày bảng 6 yếu tố + đề xuất giữ/đổi/bỏ cho kênh. **Dừng lượt**, hỏi người dùng chọn gì và có dựng thử không.
5. Trước khi dựng: **kế hoạch theo từng câu** (Câu thoại | Cảnh | Dặn dựng | Tiếng động, xem docs) cho người dùng duyệt. Dựng thử 15–30 s. Mỗi góp ý → một dòng "Nhật ký góp ý" → sửa → bản kế. Lặp tới khi người dùng chốt.
6. Chốt: thẻ phong cách lưu cạnh dự án; góp ý lặp lại → test/luật theo `/rut-kinh-nghiem`.

Không báo "đã học xong" khi chưa mở hết ảnh ghép và chưa đọc lời.
