# Học từ đâu

Học **cách tổ chức và cách dựng**, không chép nội dung trả phí, hình, nhạc hay thiết kế của ai.

## 1. Bộ Marketing của AgentKit (tài liệu công khai, đọc 02/12/2026)

Nguồn: agentkit.best/marketing, docs.agentkit.best/en/stable/kits/marketing (+ skills/, agents/, workflows/marketing-growth),
các trang skill video: motion-graphics, motion-video, hyperframes, remotion, filmmaking, video, youtube, elevenlabs, motion-design.
Bộ của họ trả phí ($99), cài bằng `curl | sh` / `irm | iex` — **không cài** (luật bảo mật: không chạy script tải từ internet).

| Họ làm | Mình áp |
|---|---|
| Mỗi skill một quy trình riêng có đầu vào/đầu ra, nối thành chuỗi; chuỗi chỉ gợi ý | 8 bước, mỗi bước một file |
| Hồ sơ thương hiệu dùng chung `docs/brand-guidelines.md` | `thuong-hieu.md` |
| Thư mục kết quả theo ngày-tên (`assets/videos/{date}-{slug}/`) | `mk/<ngày>-<tên>/` |
| ak-video: kịch bản → storyboard (.md + .json) → dựng → `master.mp4` + `captions.srt` | bước 3–7 |
| Bước duyệt chấm PASS / REVISE / BLOCK bằng agent mới | `qc.md` ĐẠT / SỬA / CHẶN |
| ak-motion-video: lời hứa 3 s, số cảnh theo độ dài, đổi mỗi 3–5 s, cắt trúng phách, nhạc dưới giọng 4–6 dB, −14 LUFS, kiểm blackdetect + vùng an toàn | `nhip-dung.md`, `mk_nhip.py`, `mk_kiem.py` |
| ak-motion-graphics: mọi bản render qua vòng kiểm ffprobe + bảng khung, "báo lỗi to" | `mk_kiem.py` |
| ak-motion-design (LottieFiles, MIT): bảng tính cách chuyển động | `nhip-dung.md` |
| ak-filmmaking: duyệt animatic trước khi render/chi tiền | cổng duyệt bước 5 |
| ak-video tạo cảnh bằng Veo/Gemini trả phí | chỉ khi người dùng duyệt chi phí, quyền |

## 2. Video mẫu: quảng cáo app Mibi (Trần Văn Bảo Thắng, 100 s, 34 nghìn lượt xem)

Tư liệu học: `D:\hoc-marketing\reel-mau\r8\` (không dùng trong video). Đo: 1 lần cắt / 100 s, −14,1 LUFS, **không lời đọc**.

| Kỹ thuật | Thẻ dựng sẵn |
|---|---|
| Chữ hai tầng: hỏi (đen) → đáp (màu thương hiệu), gõ dần, góc trên trái | `mk-hoi-dap` |
| Vật thật tách nền bay quanh, kèm giá tiền; số trên app cộng dồn (38k → 83k → 153k) | `mk-vat-the-gia` |
| Ống thủy tinh đầy dần tới vạch hạn mức, báo vượt | `mk-ong-han-muc` |
| Điện thoại hiện giao diện, phóng vào đúng con số | `mk-dien-thoai-ui` |
| Kết vòng: lặp cảnh mở + logo + lời hứa + nơi tải | `mk-ket-vong` |
| Linh vật nhỏ (ngôi sao xanh) lặp mọi cảnh dẫn mắt | ghi trong `thuong-hieu.md` |
| Biểu đồ bằng vật thể chồng, bản đồ thành phố giấy isometric | chưa có thẻ — làm khi cần |

## 3. Kinh nghiệm của repo

`motion-graphics-tan/references/ky-thuat.md` (nhịp 86 video), `hieu-ung-video/references/intro-truyen-hinh.md`,
`bien-tap-video-thong-minh-song-ngu-tan/references/phong-cach-att-news.md` (âm thanh, nhạc, sửa một chỗ).
