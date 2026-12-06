# Học phong cách dựng từ video mẫu

Học từ 1–5 video mẫu: đo, nhìn, nghe, viết thành **thẻ phong cách**, dựng thử, sửa theo góp ý V1 → Vn, rồi chốt góp ý thành luật hoặc test.
Học ý từ skill `train-video-edit-skill` (Antigravity), làm lại bằng công cụ và chuẩn của repo này.
Lệnh: [.claude/commands/hoc-phong-cach.md](.claude/commands/hoc-phong-cach.md).

## Luật

- Video mẫu **chỉ để học**: không đưa hình, tiếng, nhạc của nó vào sản phẩm. Người dùng nhờ tải video mạng để học thì tải vào `Desktop\video\hoc-<ten>.mp4`, không commit.
- Chuẩn của kênh thắng phong cách mẫu: font đủ dấu tiếng Việt, chữ không che mặt, −23 LUFS phát sóng / −14 LUFS mạng xã hội, 25 hình/giây cho bản phát sóng.
- Số liệu phải đo, không ước bằng mắt: nhịp cắt, độ to, khung hình lấy từ `scripts/soi_video_mau.py`.

## 1. Đo

```bash
python scripts/soi_video_mau.py <video> --ra <thu-muc> --xem   # chạy khô
python scripts/soi_video_mau.py <video> --ra <thu-muc> --loi   # đo + ảnh ghép + whisper lời + phong-cach.md nháp
python scripts/soi_video_mau.py <video> --ra <thu-muc> --vung 0.08,0.21,0.84,0.26   # chỉ đo cắt trong một vùng
```

Ra: `so-do.json` (khung, fps, độ dài từng cảnh, LUFS), `anh-ghep-XX.jpg` (2 giây/ô, `anh-ghep.txt` ghi ô nào là giây nào), `loi.txt`, `phong-cach.md`.
**Số cảnh đo được ít bất thường** so với ảnh ghép (thường gặp ở video đăng lại: khung tiêu đề đứng yên chiếm gần hết màn hình, chỉ ô hình nhỏ đổi) → đo lại với `--vung x,y,rộng,cao` (tỉ lệ khung 0..1, góc trên trái) bao đúng ô hình. Ví dụ reel đăng lại: cả khung đo ra 2 cảnh, theo vùng ra 45 cảnh.
Cần soi kỹ một đoạn chuyển động (intro, hiệu ứng) → skill `reanimate` (so từng khung).

## 2. Nhìn và nghe: điền 6 yếu tố vào `phong-cach.md`

| Yếu tố | Nhìn gì | Ghi gì |
|---|---|---|
| 1. Nhịp cắt | `so-do.json` > `nhip`; chỗ nào cảnh dài bất thường | giây/cảnh trung bình, nhịp đổi bố cục, đoạn chậm/nhanh |
| 2. Chữ & font | ảnh ghép: tiêu đề, phụ đề, nhãn | kiểu chữ (đậm, hẹp, viết hoa), cỡ so với khung, màu, viền/bóng, highlight từ khoá; font thay thế đủ dấu Việt |
| 3. Màu | ảnh ghép | mã hex nền, màu nhấn, màu chữ, màu thẻ |
| 4. Bố cục & hiệu ứng | ảnh ghép, `reanimate` | khung trong khung, thẻ, con trỏ, biểu đồ, nhân vật; vùng an toàn |
| 5. Chuyển cảnh | các ô cạnh mốc cắt | cắt cứng, zoom, trượt, whip-pan, mờ chuyển động |
| 6. Âm thanh | `loi.txt`, LUFS | tốc độ đọc (chữ/giây), cấu trúc lời (mở đầu, thân, kêu gọi), tiếng động, nhạc nền to/nhỏ |

Mỗi ô ghi **mốc giây** làm bằng chứng. Cột "Áp vào kênh thế nào" nói rõ giữ, đổi hay bỏ.

### Bảng loại cảnh

Phong cách hay thường chỉ là **một số ít kiểu cảnh lặp lại** (reel học ngày 06/12/2026: 17 kiểu cảnh, 72% đồ họa toàn khung).
Xem nhiều video mẫu (tốt nhất 5–20), mỗi kiểu cảnh gom **mọi lần** nó xuất hiện rồi ghi một dòng:

| Loại cảnh | Thiết kế | Chuyển động | Khi nào dùng |
|---|---|---|---|
| ví dụ: phễu 3 tầng | nền tối, nét mảnh, chữ tầng quan trọng gạch chân màu nhấn | tầng hiện lần lượt, tầng chọn sáng lên | lời nói chia nhóm/giai đoạn |

Cột "Khi nào dùng" là phần quan trọng nhất: nó cho máy chọn cảnh theo nội dung câu nói, thay vì chèn hiệu ứng ngẫu nhiên.
Bảng đã chốt của dự án lưu cạnh thẻ phong cách (att-news: `kenh/phong-cach/bang-loai-canh.md`).

## 3. Dựng thử và vòng góp ý V1 → Vn

**Kế hoạch theo từng câu** trước khi dựng: mỗi câu thoại một dòng, người dùng dặn thêm ở cột "Dặn dựng", duyệt xong mới dựng
(~15 phút, nhưng tránh dựng lại cả bản). Cảnh chọn từ bảng loại cảnh; tiếng động gắn theo **sự kiện hình** (cái gì hiện ra thì tiếng gì), không rải đều.

| Câu thoại | Cảnh | Dặn dựng | Tiếng động |
|---|---|---|---|
| "Kinh doanh chỉ có ba thứ…" | phễu 3 tầng | chữ tầng 3 gạch chân | whoosh khi phễu hiện, ting mỗi tầng |

- Dựng bản demo ngắn (15–30 s) theo thẻ phong cách bằng máy dựng sẵn có của dự án (HyperFrames; ở att-news là `kenh/may_dung`).
- Mỗi lần người dùng góp ý: thêm **một dòng** vào bảng "Nhật ký góp ý" (bản, góp ý nguyên văn, đã sửa gì), sửa, xuất bản kế.
- Lặp tới khi người dùng chốt.

## 4. Chốt

- Góp ý lặp từ 2 lần, hoặc máy đáng lẽ bắt được → thành test/luật như `/rut-kinh-nghiem`.
- Thẻ phong cách đã chốt lưu cạnh dự án (att-news: `kenh/phong-cach/<ten>.md`), video sau trỏ tới nó. Không tạo skill mới cho mỗi phong cách trừ khi người dùng yêu cầu.
