# Hệ thống dựng video: quy trình, tiêu chuẩn, luật, đầu ra

Tài liệu gốc cho mọi video từ 28/12/2026. Một video đi đúng một đường: **6 bước, 4 lần người duyệt, 1 biên bản giao**.
Số trong bảng lấy từ các bộ kiểm đang chạy; đổi ngưỡng thì đổi ở script trước rồi mới sửa ở đây.
Chi tiết từng khâu: [quy-trinh-ky-tung-khau.md](../skills/bien-tap-video-thong-minh-song-ngu-tan/references/quy-trinh-ky-tung-khau.md).
Luật chung: [rules/video.md](../rules/video.md).

## 1. Quy trình

```text
1. ĐẦU VÀO      Lời giao việc · clip · kịch bản · điều cấm · quyền cắt, quyền dùng
2. TIÊU CHUẨN   Phiếu chốt điền sẵn, chỗ thiếu gom thành MỘT bảng hỏi
3. KẾ HOẠCH     Lời đọc đã chuẩn hóa · bảng câu ↔ cảnh · 3 khung mẫu · giờ dự kiến
   ◆ DUYỆT 1: kế hoạch            chưa duyệt → máy không cho dựng
   ◆ DUYỆT 1b: gói mẫu            giọng, tiêu đề, thẻ, banner, bảng cảnh; chưa duyệt → máy không cho dựng
4. THỰC HIỆN    Giọng đạt → soi cảnh đạt → bản nháp từ clip thô (`khuon.py nhap`)
   ◆ DUYỆT 2: bản nháp            người duyệt xem cả phim, góp ý một lượt
   Đổi cảnh được góp → dựng một lần → ghép → bản cuối
5. ĐẦU RA       Đo trên file cuối · chấm từng cảnh · ghi chỗ chưa kiểm được
   ◆ DUYỆT 3: thẩm định           Đạt → dùng · Chưa đạt → về đúng khâu gây lỗi · Loại bỏ → xem lại đề bài
6. RÚT KINH NGHIỆM (cả ba trường hợp) → test, luật, phiếu mẫu cho lần sau
```

| Bước | Lệnh | Được qua bước sau khi |
|---|---|---|
| 1–2 | `phieu_chot.py nhan <dự án> "<lời giao>" --kich-ban <file>` | Đã xem hết clip; mọi mục phiếu có giá trị và nguồn |
| 3 | `khuon.py kiem`, `lich`, `soi`, `khung` | Mỗi câu có cảnh đúng ý; `SOI: ĐẠT`; đã mở bảng ảnh xem mắt |
| 3 | `phieu_chot.py bai-hoc <dự án> <số> "<cách tránh>"` | Mỗi lỗi cũ liên quan đều có cách tránh cho video này |
| ◆ 1 | ghi `duyet` bằng nguyên văn lời người duyệt | `phieu_chot.py kiem` báo ĐƯỢC DỰNG |
| ◆ 1b | `phieu_chot.py mau` (giọng, tiêu đề, thẻ, banner, hiệu ứng 2–4 kiểu, bảng cảnh), gửi, rồi `duyet-mau "<nguyên văn>"` | Người duyệt đã nghe và xem mẫu; đổi giọng hay mẫu thì duyệt lại |
| 4 | `khuon.py giong`, nghe chép lại, rồi `tat-ca` | Mọi câu khớp lời; dựng một lần, ghép một lần |
| ◆ 2 | `khuon.py nhap <dự án>` **trước khi dựng** (clip thô + giọng); dự án không dùng khuôn: `phieu_chot.py nhap <dự án> <video>` | Người duyệt đã xem, góp ý ghi vào `ban_nhap` |
| ◆ 2 | `phieu_chot.py duyet-nhap <dự án> "<nguyên văn>"` | Khóa bảng cảnh; đổi cảnh nào cần `doi-canh <dự án> <cảnh> "<nguyên văn>"` |
| 5 | `phieu_chot.py do <dự án> <video>`, chấm tay, `giao` | Báo ĐƯỢC GIAO |
| 5 | `phieu_chot.py tham-dinh <dự án> <báo cáo.json>` do `video-reviewer` làm | Người kiểm riêng cho đạt, điểm ≥ 9, đúng file đó |
| Giao | `phieu_chot.py xuat <dự án>` | File ra khớp bản đã chấm, có biên bản; tự ghi `so-theo-doi.csv` |
| Sau giao | `phieu_chot.py loi-lot <dự án> "<lỗi>"` | Lỗi vào sổ, sửa chốt để lọt |
| 6 | `/rut-kinh-nghiem` | Mỗi bài học có số đo và chỗ neo |

**Chốt nào máy chặn, chốt nào còn dựa vào người**

| Chốt | Máy chặn được | Còn dựa vào người |
|---|---|---|
| Đề bài | Phiếu còn ô trống thì không cho dựng | Đề bài có đúng ý không |
| Kế hoạch, gói mẫu | Thiếu mẫu, thiếu lời duyệt, đổi giọng hay mẫu sau khi duyệt | Lời duyệt có thật không; mẫu có hay không |
| Từng khâu | Cảnh lặp, rung, clip hết sớm, thẻ ngắn, thiếu banner | Giọng có cảm xúc không; cảnh có đúng ý câu không |
| Lỗi cũ | Chưa ghi cách tránh từng lỗi liên quan | Cách tránh có làm thật không |
| Thẩm định | Thiếu số đo, điểm dưới 9, file đổi sau khi chấm, chưa có báo cáo của người kiểm riêng | Báo cáo có trung thực không; máy không biết ai thật sự viết |

## 2. Tiêu chuẩn

**Chặn** = máy không cho đi tiếp. **Đo** = máy báo đạt hay không, phải đạt mới giao. **Mắt / tai** = người dựng phải xem,
nghe thật rồi ghi mốc giây; chưa xem thì ghi `NOT RUN`, không được ghi đạt.

| Nhóm | Tiêu chuẩn | Kiểm bằng | Mức |
|---|---|---|---|
| Nội dung | Tên, chức danh, số, ngày đúng nguyên văn tư liệu; sai một chỗ = cảnh đó 0 điểm | đối chiếu kịch bản | Mắt |
| Nội dung | Banner đúng từng chữ đã duyệt | `phieu_chot.py` (`lop_chu.json`) | Chặn |
| Lời đọc | Không còn chữ số, viết tắt, ký hiệu; mỗi vế ≤ 100 ký tự | `chuan_loi.py` | Chặn |
| Giọng | Nghe chép lại khớp kịch bản, nghe trên bản đã trộn nhạc | whisper, `kiem_ten_tts.py` | Đo + tai |
| Cảnh | Mỗi khúc dùng một lần: cùng clip cách ≥ 1 s, hình giống < 0,80 | `khuon.py soi` | Chặn |
| Cảnh | Rung < 1,5 px ở khung rộng 320; clip đủ dài | `khuon.py soi` | Chặn |
| Cảnh | Đúng ý câu, sáng rõ, không cắt mặt, nền không có việc lạ | bảng ảnh `thu/soi-canh.jpg` | Mắt |
| Hình cuối | Không cảnh nào khác bản đã duyệt, trừ cảnh người duyệt cho đổi (giống ≥ 0,75, khác ≥ 1,5 s là báo) | `so_ban_duyet.py` | Chặn |
| Hình cuối | Không lặp: giống ≥ 0,95 liên tục ≥ 1,5 s, cách ≥ 8 s là lặp | `kiem_lap_canh.py` | Đo |
| Hình cuối | Không giật, không khung lặp hay rớt đều nhịp | `kiem_giat_hinh.py` | Đo |
| Nhãn giọng AI | Giọng đọc AI thì mô tả bài đăng có dòng “Giọng đọc trong video được tạo bằng AI.”; thẻ kết tự có nhãn | `kiem_caption.py --giong-ai`, biên bản giao nhắc | Đo |
| Chữ | Không che mặt; đủ dấu; cách mép ≥ 5%; phụ đề cách đáy ≥ 8%, ≤ 2 dòng, ≤ 42 ký tự mỗi dòng | xem khung, `check_subtitles.py` | Mắt + đo |
| Chữ | Đọc kịp: ≥ 1 s cho 3 chữ; chữ CapCut ≤ 3 chỗ trong 60 s | mắt; `phieu_chot.py` | Mắt + chặn |
| Tiếng | Độ to −18..−12 LUFS (bản tin −16, mạng xã hội −14); đỉnh ≤ −1 dBTP | `video_qa.py --strict --audio` | Đo |
| Tiếng | Không đoạn 5 s nào dưới −45 dB; không rè, không bụp ở mối nối | `kiem_tieng_cam.py`; tai | Đo + tai |
| File | MP4, H.264, yuv420p, AAC, faststart; hình lệch tiếng ≤ 0,5 s | `video_qa.py --strict --audio` | Đo |
| Độ dài | Lệch video tham khảo ≤ 10%; không tự cắt khi chưa được phép (lệch gốc ≤ 0,1 s) | `phieu_chot.py do`, `video_qa.py --source` | Đo |
| Điểm | ≥ 9,0, tính theo cảnh thấp nhất, không lấy trung bình | `cham.diem` trong phiếu | Chặn |

Bản phát sóng truyền hình dùng chuẩn riêng của đài (độ to −23 LUFS, 25 hình/giây), làm thành file khác, không dùng chung với bản mạng xã hội.

## 3. Luật nghiêm

1. **Chưa duyệt thì không dựng. Chưa đạt thì không giao.** Không giao kèm lời xin lỗi.
2. **Phần rẻ làm trước, phần tốn làm sau.** Lời, cảnh, giọng đạt hết mới dựng hình.
3. **Không lặp cảnh.** Thiếu cảnh thì làm đồ họa hoặc hỏi, không lấp bằng cảnh không liên quan.
4. **Tôn trọng tư liệu gốc:** phim để động, tốc độ thường; flycam giữ như gốc; clip có phụ đề cũ thì xóa phụ đề, giữ khung.
5. **Không bịa** tên, chức danh, số liệu. Không dùng nhạc, hình không rõ giấy phép.
6. **Góp ý chỗ nào sửa chỗ đó.** Cảnh đã duyệt là khóa: muốn đổi thì gửi ảnh cũ/mới và chờ gật. Thay cảnh thì không đọc lại giọng.
7. **Sửa một chỗ 2 lần vẫn lỗi thì dừng:** nêu nguyên nhân, đưa lựa chọn, người duyệt quyết. Máy đếm bằng `phieu_chot.py sua`.
8. **Dừng hỏi ngay** khi thiếu dữ liệu, vượt quyền được giao, hoặc kế hoạch đã duyệt không còn đúng.
9. **Người dựng không tự chấm bản cuối.** Báo cáo kiểm riêng là bắt buộc. **Render lại là chấm lại.** Kết quả chấm gắn với đúng một file.
10. **Mỗi lúc một việc nặng.** Hỏi người dùng trước khi chạy việc nặng khi máy có dấu hiệu tắt ngang.
11. **Không ghi đè** file gốc và file đã giao.

## 4. Đầu ra bắt buộc

| Thứ | Ở đâu |
|---|---|
| Video cuối | Desktop, do `phieu_chot.py xuat` chép; trùng tên thì thêm `-2`, `-3` |
| **Biên bản giao** | `ra/bien-ban-giao.md` trong dự án: dấu vân tay file, từng mục chấm kèm số đo, điểm, chỗ sửa nhiều lần, **chỗ chưa kiểm được** |
| Phiếu chốt | `chot.json`: lời duyệt nguyên văn của từng cổng |
| Nguồn nhạc, tiếng | `nguon-am-thanh.md`, khi có dùng nhạc hoặc tiếng không tự làm |
| Sổ theo dõi | `kenh/du-an/so-theo-doi.csv`: mỗi video một dòng, số lần làm lại, hai điểm, lỗi lọt |
| Bài học | một dòng trong nhật ký bản tin |

Biên bản ghi rõ mục nào là **máy đo**, mục nào là **người dựng xem hoặc nghe**. `chua_kiem` trong phiếu phải điền:
không có gì sót thì ghi `[]`, bỏ trống thì máy không cho giao.

## 5. Giới hạn đang biết

- Bản nháp ghép thẳng từ clip thô (`khuon.py nhap`) không có màu, chữ chạy, thẻ, nhạc: chỉ duyệt được cảnh và nhịp. Dự án không dùng khuôn Excel vẫn phải dựng rồi mới có nháp.
- Máy không biết cảnh đẹp hay đúng ý; các mục **Mắt / tai** phụ thuộc người dựng làm thật.
- Dò rung có thể báo nhầm trên flycam: xem khúc đó rồi hỏi người duyệt.
- Người dùng tự bấm nút trong cửa sổ thì máy chỉ nhắc, không chặn.
- Hook đọc được lệnh trong `.sh/.ps1/.bat`, chưa đọc bên trong `.py`.
- Cổng nằm trong `khuon.py` và `phieu_chot.py`. Tự chép file bằng lệnh khác thì chỉ hook của att-news bắt được, khi phiên mở tại thư mục att-news.
