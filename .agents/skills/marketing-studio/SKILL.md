---
name: marketing-studio
description: Bộ dựng video marketing trọn gói cho hộ kinh doanh, HTX, nông sản, app, dịch vụ — chuỗi 8 bước brief → hồ sơ thương hiệu → kịch bản hỏi–đáp → storyboard → dựng (cắt footage hoặc motion graphics HyperFrames) → giọng, nhạc trúng nhịp → xuất 9:16 / 1:1 / 16:9 ở −14 LUFS → kiểm ĐẠT/SỬA/CHẶN → bài đăng. Dùng khi người dùng muốn làm video quảng cáo, video bán hàng, Reels/TikTok/Shorts cho sản phẩm, video giới thiệu app hay dịch vụ, "làm video như mẫu này", hoặc dựng lại một quảng cáo theo video mẫu. Không dùng cho bản tin ATT NEWS (tro-ly-video-ban-tin-tan, bien-tap-video-thong-minh-song-ngu-tan), video tuyên truyền hay phim tài liệu, video người nói cần cắt theo lời (video-use), chỉ viết kịch bản (kich-ban-video-marketing), hay chiến lược marketing không có video (marketing).
---

# Marketing Studio — dựng video marketing

Trọng tâm là **dựng và edit video**. Phần chữ (nghiên cứu, chiến dịch, bài đăng) chỉ làm vừa đủ để phục vụ video, phần sâu hơn chuyển cho skill khác.
Học cách tổ chức từ bộ Marketing của AgentKit (tài liệu công khai docs.agentkit.best: mỗi bước một quy trình có đầu vào/đầu ra,
hồ sơ thương hiệu dùng chung, thư mục kết quả cố định, chuỗi nối bước, cổng duyệt) và từ video mẫu quảng cáo app Mibi —
xem [references/hoc-tu-mau.md](references/hoc-tu-mau.md). Không chép nội dung trả phí.

## Chuỗi 8 bước

| # | Bước | Đầu ra (trong `mk/<ngày>-<tên>/`) | Đọc |
|---|---|---|---|
| 1 | Brief: sản phẩm, khách, kênh, lời kêu gọi, tư liệu, hạn | `brief.md` | [quy-trinh.md](references/quy-trinh.md) |
| 2 | Hồ sơ thương hiệu (một lần, mọi bước sau đọc lại) | `thuong-hieu.md` | [thuong-hieu-mau.md](references/thuong-hieu-mau.md) |
| 3 | Kịch bản hỏi nỗi đau → đáp bằng sản phẩm, lời hứa trong 3 s | `kich-ban.md` | [kich-ban-hoi-dap.md](references/kich-ban-hoi-dap.md) |
| 4 | Storyboard: cảnh, giây, hình, chữ, âm thanh, nguồn | `storyboard.md` + `storyboard.json` | [nhip-dung.md](references/nhip-dung.md) |
| 5 | **Dựng**: footage → bảng quyết định dựng; không footage → HyperFrames | `edl.md`, `xem-thu.mp4` | [dung-footage.md](references/dung-footage.md), [nhip-dung.md](references/nhip-dung.md) |
| 6 | **Giọng, nhạc, tiếng động** trúng nhịp | `giong/`, `nhac.txt` | [nhip-dung.md](references/nhip-dung.md) |
| 7 | **Xuất đa nền tảng + kiểm** | `xuat/`, `qc.md` | [xuat-va-kiem.md](references/xuat-va-kiem.md) |
| 8 | Bài đăng (không tự đăng) | `dang-bai.md` | [quy-trinh.md](references/quy-trinh.md) |

Tạo khung dự án: `python skills/marketing-studio/scripts/mk_du_an.py "<tên>" --xem` (chạy thử) rồi bỏ `--xem`.

## Luật cứng

- **Không bịa**: giá, số liệu, lời khen, cam kết sức khỏe/tài chính phải có nguồn hoặc người dùng xác nhận; chưa có thì ghi "CẦN XÁC NHẬN".
- **Cổng duyệt** trước khi: render dài, dùng dịch vụ trả phí (Veo/Gemini, HeyGen, ElevenLabs), nhân bản giọng, tạo khuôn mặt, dùng nhạc chưa rõ giấy phép, đăng bài.
  Có bản nháp động (animatic/xem thử) được duyệt mới render bản thật.
- **Không tải media Facebook/TikTok/YouTube để dùng trong video**; video mẫu chỉ để học cách làm.
- Nhạc CC BY (Incompetech `D:\NhacNen`) phải có dòng ghi công trong `nhac.txt` và mô tả bài đăng.
- Máy hay sập: **một việc nặng một lúc**, FFmpeg `-threads 2`, HyperFrames `--workers 1` (2 khi người dùng chấp nhận nóng máy).
- Giữ file gốc; mọi thứ xuất ra nằm trong `mk/<dự án>/`.

## Gọi skill khác (không làm lại)

| Cần | Skill |
|---|---|
| Kịch bản sâu theo khung bán hàng, tự chấm | `kich-ban-video-marketing` |
| Chữ quảng cáo, chiến dịch, email, SEO | `marketing:*`, `marketing` |
| Cắt video người nói theo lời, phụ đề | `video-use` |
| Motion graphics, thẻ, chữ động | `hyperframes`, `motion-graphics-tan` (thẻ `mk-*` ở mục "Video marketing" trong `references/ky-thuat.md`) |
| Cảnh điện ảnh liền mạch (máy quay đi tới chủ thể, một thế giới xuyên suốt, chống "kiểu PPT") ở bước 5 | `bang-motion` (skill ngoài, MIT; font VN của repo thay Google Fonts) — `marketing-studio` vẫn điều phối 8 bước |
| Làm lại đúng một chuyển động trong video/web mẫu và **đo lệch tới khi khớp** | `reanimate` (skill ngoài, MIT; cần Bun + tải ~250 MB lần đầu — hỏi trước) |
| Bản đồ, vị trí nhà đất | `ban-do-video` (thẻ `bds-*`) |
| Giọng đọc tiếng Việt | `tan-giong-doc-ban-tin` (Docker khi Smart App Control chặn) |
| Video sản phẩm quay thật | `video-san-pham` |

## Script

| Script | Việc |
|---|---|
| `mk_du_an.py <tên> [--xem]` | Tạo `mk/<ngày>-<tên>/` với đủ file mẫu của 8 bước |
| `mk_nhip.py <nhac.mp3> [--bpm N]` | Dò nhịp nhạc (BPM, mốc phách), gợi ý mốc cắt cảnh trúng phách |
| `mk_xuat.py <master.mp4> [--xem]` | Xuất 9:16 / 1:1 / 16:9 (nền mờ, không méo), −14 LUFS 2 lượt, chép SRT |
| `mk_kiem.py <video.mp4> [--khung 9:16]` | Kiểm thật bằng ffprobe/ebur128/blackdetect + bảng khung → `qc.md` ĐẠT/SỬA/CHẶN |

## Bàn giao

Trả: mục tiêu, khán giả, giả định, danh sách file xuất (đường dẫn đầy đủ), điều cần xác nhận, kết quả `qc.md`, cổng duyệt còn lại, bước tiếp theo.
Không đánh dấu xong — người dùng xem và duyệt.
