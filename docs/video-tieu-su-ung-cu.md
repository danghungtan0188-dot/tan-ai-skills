# Video tiểu sử người ứng cử: một ảnh tĩnh + giọng đọc

Quy trình rút ra từ loạt video tháng 12/2026. Repo công khai: **không** đưa tên, lý lịch, ảnh, file giọng của ai vào đây.

## Quy trình

1. **Nhận tư liệu.** Ảnh nền đỏ có sẵn thì dùng luôn. Chỉ có ảnh chân dung + văn bản thì dựng ảnh theo mẫu bài trước.
   Thông tin văn bản không có (giờ, nơi bầu cử) thì hỏi, không lấy theo bài khác rồi im lặng.
2. **Viết kịch bản.** Lấy đúng thông tin trên ảnh/văn bản. Số, ngày, chữ viết tắt viết thành chữ.
   Không đọc phần gia đình (vợ/chồng, con), dù văn bản gốc có.
3. **Liệt kê câu trùng bài trước** (nhiệm kỳ, dân tộc, tôn giáo, văn hóa, tiêu đề mục, địa chỉ xã). Câu trùng thì cắt lại từ bài cũ, chỉ đọc câu mới.
4. **Đọc câu mới**, mỗi đoạn 2–10 giây, kèm bộ canh:
   ```bash
   python scripts/doc_giong_nhe.py kich-ban.txt doan --mau mau-giong.wav --loi-mau loi-mau.txt
   pwsh -NoProfile -File scripts/canh_may.ps1     # cửa sổ khác, cùng thư mục
   ```
5. **Nghe lại từng đoạn** bằng whisper (medium, có mốc từng từ), so với kịch bản. Đoạn sai thì đọc lại với `--seed` khác hoặc thay bằng câu đã đọc đúng ở bài trước.
6. **Ghép** bằng `scripts/ghep_giong.py`: chỉ cắt ở chỗ lặng, rồi nghe lại toàn bài.
7. **Xuất** ra Desktop, tên file mới, không ghi đè:
   ```bash
   ffmpeg -n -loop 1 -framerate 30 -i anh.png -i bai.wav -t <giây> \
     -vf "scale=1086:1448:flags=lanczos,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
     -af "highpass=f=55,aresample=96000,alimiter=limit=0.84:level=false:latency=true,aresample=48000" \
     -c:v libx264 -preset faster -tune stillimage -crf 20 -threads 2 \
     -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
     -c:a aac -b:a 192k -movflags +faststart ra.mp4
   ```
8. **Kiểm file đã xuất:** chạy hết không lỗi, độ to khoảng -17 LUFS như các bài trước, xem một khung hình, nghe lại chỗ ghép. Nghe bằng tai là việc của người dùng, ghi NOT RUN.

## Bài học

| Chuyện đã xảy ra | Cách làm từ nay |
|---|---|
| Đọc giọng bằng nhân CPU mạnh, máy mất nguồn đột ngột 3 lần | Chỉ dùng nhân tiết kiệm điện, 2 luồng, có nhịp nghỉ. Một bài đọc gần 2 giờ theo cách này không sập |
| Gộp câu thành đoạn dài để tiết kiệm, máy sập mất 10 phút đang đọc | Đoạn ngắn, xong đoạn nào lưu đoạn đó |
| Đọc lại cả bài dù nhiều câu đã có | Dùng lại câu trùng, chỉ đọc câu mới |
| Hứa giờ xong trước khi đo | Đo một đoạn rồi mới báo giờ. Mốc đo: khoảng 10 phút mỗi đoạn 5 giây ở mức nhẹ |
| Mất sạc làm máy tự chạy chậm, tưởng sạc hỏng | Hỏi người dùng có tự rút sạc không trước khi kết luận |
| Máy còn chạy video của dự án khác | Chờ ffmpeg kia xong, không tắt việc của người khác |
| Whisper nghe sai tên riêng hiếm và từ đứng đầu đoạn | Nghe lại trong cả câu dài trước khi kết luận đọc sai |
| Xóa chữ cũ trên ảnh còn sót dấu (ớ, Ấ) | Phóng to từng vùng đã sửa trước khi ghép |
