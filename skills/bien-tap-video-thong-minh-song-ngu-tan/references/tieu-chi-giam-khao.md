# Tiêu chí giám khảo — tự chấm video trước khi giao

Chấm như một giám khảo khó tính, **trên bản đã render**, mỗi tiêu chí có số đo. Dưới 8/10 ở tiêu chí ⭐ thì chưa giao.
Rút ra từ video ra mắt CLB Văn nghệ Thanh niên xã An Thạnh Thủy (03/12/2026): tự chấm 9/10 nhưng chấm lại chỉ 7/10.

| # | Tiêu chí | Đo bằng gì | Đạt khi |
|---|---|---|---|
| 1 ⭐ | Giọng đọc đúng chữ | whisper medium `word_timestamps` từng câu, so kịch bản | Không chữ thừa, lặp, mất; sai do giọng Nam Bộ (khát→khắc, lạc→lật) bỏ qua |
| 2 ⭐ | Chữ không che mặt | Quét 1 khung/giây, xem từng tấm | 0 khung chữ/thẻ đè lên mặt |
| 3 ⭐ | Không lặp | Đếm file ảnh + liệt kê tiết mục/sân khấu từng cảnh | Mỗi ảnh 1 lần; không 2 cảnh cùng một tiết mục |
| 4 ⭐ | 3 giây đầu | Xem khung 0–3 s | Có người, chuyển động, câu/chữ mạnh — không màn trống, logo chay |
| 5 | Nhịp dựng | Số cảnh / thời lượng | Đoạn liệt kê 2–4 s/cảnh; trung bình không quá 6 s/cảnh (bản CLB: 9 s — chậm) |
| 6 | Cắt theo nhạc | Dò nhịp nhạc, đo lệch điểm chuyển cảnh | Lệch ≤ 0,2 s ở điểm chuyển chính |
| 7 | Tỉ lệ video thật | Giây có chuyển động thật / tổng | ≥ 30% (bản CLB: 11% — quá nhiều ảnh tĩnh) |
| 8 | Màu đồng bộ | Ảnh trước/sau đặt cạnh nhau | Cùng một tông, không ảnh nào lệch vàng/xanh rõ |
| 9 | Âm thanh có cao trào | ebur128 theo giây, LRA | Có ít nhất 1 điểm nhạc dâng; có 1–2 khoảng không lời nghe tiếng thật; LRA không quá phẳng (bản CLB: 3,1 LU) |
| 10 | Chuyển cảnh, hạt trang trí | Quét 1 khung/giây | Hiệu ứng chuyển chỉ ở điểm chuyển ý lớn; không khung gần trống; hạt (nốt nhạc, pháo giấy) chỉ ở intro, cao trào, outro |
| 11 | Đọc được trên điện thoại | Xem khung thu nhỏ 1/3 | Phụ đề, thẻ chữ ≥ 34 px ở 1080p |
| 12 | Kỹ thuật | ffprobe, ebur128, blackdetect | 1080p, −14 LUFS mạng xã hội / −23 phát sóng, 0 khung đen |

## Lỗi đã gặp — đừng lặp lại

- Bài kiểm "đuôi câu bị cắt" cho qua 48/48 nhưng không bắt tiếng thừa → bài kiểm cho qua hết là đáng nghi, phải thử chính bài kiểm.
- VieNeu tự thêm tiếng ("xin"), đọc lặp cụm cuối, đọc "hóa" thành "quả" ở câu 3–4 chữ → cắt thừa/lặp theo năng lượng; chữ sai thì ghép đúng chữ từ câu khác cùng giọng đã đọc chuẩn (không đọc lại cả bài).
- Tiêu đề đặt giữa ảnh nhóm người → đè mặt. Đặt mép trên/dưới.
- Máy quay 2.5D trên ảnh đông người làm nhòe mặt → dùng ảnh gốc + zoom nhẹ.
- Chạy whisper song song chụp khung/render → máy sập nguồn. Mỗi lúc 1 việc nặng, chạy tách nền ưu tiên thấp.
- Sửa hỏng 2 lần mà vẫn tự sửa tiếp → phải dừng, đưa lựa chọn cho người dùng.

## Nâng cấp nên làm ở video sau

Cắt theo nhịp nhạc · mở bằng cảnh đẹp nhất · chỉnh màu đồng bộ · nhạc có cao trào · tiếng thật vào trước hình (J-cut) · tên tiết mục/người biểu diễn ở góc dưới · bản dọc 9:16.
