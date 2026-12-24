# Học hiệu ứng từ 2 video mẫu trên Facebook

Học ngày 24/12/2026. File học nằm ở `Desktop\video\` (`hoc-luong-hoa-xay-dung-dang.mp4`, `hoc-intro-reel-1212014091402085.mp4`),
**chỉ để học**: không đưa khung, tiếng, nhạc, logo của họ vào sản phẩm, không commit file video.
Thời điểm đếm từ tờ ảnh (2 khung/giây ở video 1, 4 khung/giây ở video 2), sai số ±0,25–0,5 s; chưa đo bằng phần mềm.

## 1. Ruy băng vàng kim (phóng sự "Lương Hòa xây dựng Đảng vững mạnh")

Video 1920x1080, 29,97 fps, dài 905 s. Hiệu ứng chạy suốt các cảnh flycam đầu video.

**Thấy gì trên khung**
- Mở đầu: hình mở ra từ **một vạch ngang mỏng ở giữa**, cao dần tới đầy khung trong khoảng 3,5 s, chậm dần về cuối.
- Lớp ruy băng vàng: dải lụa vàng bóng uốn lượn **chéo khoảng 40–45°**, nằm ở **góc dưới phải và góc trên trái**, phần giữa khung để trống.
- Đi kèm ruy băng: **lưới chấm (halftone) vàng** ở góc, vài **sợi sáng mảnh song song** chạy chéo, **đốm sáng nhỏ** trôi lơ lửng.
- Ruy băng trôi chậm, liên tục qua các điểm cắt, giống một lớp phủ nằm trên mọi cảnh.
- Chuyển cảnh: **lóa trắng** khoảng 0,5–1 s (cảnh cũ cháy sáng gần trắng rồi cảnh mới hiện ra), quanh giây 10 và giây 30.
- Màu: ấm, sáng, hơi mờ sương; hợp cảnh trụ sở, đường sá quay từ trên cao.

**Cách làm lại bằng công cụ của mình (HyperFrames, nền trong suốt rồi ghép bằng ffmpeg)**
- Ruy băng: 2–3 đường SVG cong, tô dải màu vàng (`#7a5a12 → #f5d37a → #fff6d8 → #b8892a`), thêm lớp mờ phát sáng; ghép lên hình bằng chế độ hòa trộn **screen**, không phủ đè.
- Lưới chấm: mặt nạ `radial-gradient` chấm tròn, chỉ hiện ở góc, mờ dần vào giữa.
- Sợi sáng: 3–5 đường mảnh 1–2 px song song, cùng góc với ruy băng.
- Chuyển động: trôi chậm theo đường chéo, một vòng 6–10 s, lặp liền; chỉ phụ thuộc thời gian, không random.
- Mở vạch ngang: `clip-path: inset()` từ 50% trên/dưới về 0 trong khoảng 3,5 s, kiểu chậm dần (ease-out).
- Lóa trắng: lớp trắng ấm mờ dần, đỉnh khoảng 0,3 s, chồng đúng điểm cắt.

**Luật kênh khi dùng**
- Ruy băng chỉ ở góc, chiếm tối đa khoảng 1/4 bề ngang mỗi bên; không đè mặt người, không đè banner và phụ đề.
- Đây là lớp sáng, không phải mảng tối, nên không trái luật "không phủ mảng tối lên hình". Cảnh có người nói thì tắt hoặc thu nhỏ ruy băng.
- Hợp tin trang trọng: chính trị, kỷ niệm, thành tựu địa phương. Không dùng cho tin buồn, tai nạn.
- Tiếng đồ họa: theo phiếu chốt (mặc định chỉ laser); ruy băng không có tiếng riêng.

## 2. Intro logo sân khấu (reel "An toàn PCCC mùa Giáng sinh")

Video 1280x720, 30 fps, dài 129 s. Intro khoảng 10 s, rồi tiêu đề và cảnh thật.

**Trình tự (mốc gần đúng)**

| Thời điểm | Trên màn hình |
|---|---|
| 0–1,25 s | Nền sân khấu xanh dương: tia sáng tỏa từ giữa trên, đường nét thành phố mảnh, hai **dải phim cong** chở ảnh hoạt động trôi ngang, vòng sáng sân khấu ở đáy |
| 1,25–2,25 s | Hai **vệt sáng vàng** từ hai góc dưới bay lên, gặp nhau ở giữa thành chữ X lấp lánh, rồi nổ thành **quả cầu sáng** |
| 2,25–3,5 s | Logo hình khiên hiện ra từ quả cầu, phóng to kèm hạt lấp lánh, đáp ổn định |
| 3,5–8,5 s | Logo đứng yên, dải phim phía sau vẫn trôi |
| 8,5–10 s | Một **vệt sao chổi vàng** vòng quanh logo, cả khung mờ về đen |
| 10,3–12,2 s | Trên nền đen, **chùm tia lửa vàng (kiểu que pháo bông) chạy từ trái sang phải dọc dòng chữ, đi tới đâu chữ hiện tới đó**; dòng 2 bắt đầu khi dòng 1 đi được khoảng nửa đường. Tuyết rơi, đốm sáng; cảnh thật hiện dần phía dưới trong lúc chữ hiện |
| 12,2–13 s | Quầng sáng quanh chữ dịu dần, chữ còn lại màu vàng kim loại có viền tối, nét sắc |
| khoảng 13 s | Một **vệt sáng quét ngang** qua chữ tiêu đề; logo nhỏ ở góc dưới phải suốt video |

**Cách làm lại**
- Nền sân khấu: tia sáng bằng `conic-gradient` xoay chậm, vòng sáng đáy bằng ellipse mờ; dải phim là đường cong SVG có các ô ảnh **của kênh mình**.
- Vệt sáng bay lên: đường SVG có `stroke-dashoffset` chạy, đầu vệt có chấm sáng; hai vệt gặp nhau đúng một khung thì bật quả cầu (scale 0 → 1,2 → 1).
- Logo hiện ra: scale từ 0,6 lên 1 kèm độ nảy, đáp trong 0,3–0,45 s; hạt lấp lánh tỏa ra rồi tắt.
- Que pháo bông viết chữ: chữ nằm sẵn dưới mặt nạ `clip-path: inset(0 X% 0 0)`, X chạy từ 100% về 0 trong khoảng 1,5–2 s; một chùm hạt vàng (20–40 chấm nhỏ, phát sáng, văng ngẫu nhiên theo hạt giống cố định) bám đúng mép đang lộ. Dòng 2 trễ khoảng nửa thời gian dòng 1. Lúc chữ vừa lộ thì quầng sáng mạnh, sau khoảng 0,8 s dịu về chữ vàng kim loại có viền tối.
- Vệt quét ngang qua chữ: dải sáng nghiêng chạy qua chữ trong khoảng 0,5 s (giống vệt sáng quét của bộ chữ và banner đài, xem `bo-chu-va-banner-dai.md`).

**Luật kênh khi dùng**
- Logo, ảnh, tên đơn vị phải là **của ATT NEWS**; không chép logo, ảnh hay nhạc của họ.
- Intro dài 10 s là dài cho bản tin. Bản tin ngắn nên rút còn 4–5 s: bỏ đoạn logo đứng yên 3,5–8,5 s.
- Chữ tiêu đề phải đủ dấu tiếng Việt: dùng font có đuôi ` VN` như luật chung của skill.
