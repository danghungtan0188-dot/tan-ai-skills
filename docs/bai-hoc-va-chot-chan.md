# Bài học và chốt chặn

Mỗi bài học rút ra khi làm việc (ghi trong memory của Claude) được xếp vào một trong hai loại:

- **máy**: máy kiểm được, nên phải có chốt chặn thật (hook, test hoặc code). Cột "Chỗ neo" trỏ tới
  nó theo dạng `test:TenClass`, `hook:ten.py`, `code:duong/dan`. `tests/test_bai_hoc_chot_chan.py`
  bắt buộc mọi chỗ neo phải có thật.
- **người**: cần phán đoán theo ngữ cảnh, ép bằng máy sẽ chặn nhầm. Giữ ở memory và skill.

Có bài học mới: thêm một dòng vào đây. Nếu là loại "máy" thì viết chốt chặn trước, rồi mới ghi dòng.

| Bài học | Loại | Chốt chặn | Chỗ neo |
|---|---|---|---|
| Không ghi đè video gốc; nén bản Zalo ra file mới | máy | `guard_bash` chặn ffmpeg xuất ra chính file đầu vào | `hook:guard_bash.py` `test:TestGuardBash` |
| Commit chỉ file mình sửa | máy | `guard_bash` hỏi trước `git add -A`, `git add .`, `git commit -a` | `hook:guard_bash.py` `test:TestGuardBash` |
| Không báo đã xong khi chưa kiểm đúng | máy | `nhac_test` (cổng "xong") chặn khi sửa code mà chưa chạy thành công đủ lệnh `## Lệnh kiểm tra` của dự án (hoặc script trong `package.json`) sau lần sửa cuối | `hook:nhac_test.py` `test:TestNhacTest` |
| Biết chốt chặn / skill nào thật sự có tác dụng (không đoán) | máy | Mọi hook ghi nhật ký khi chặn/hỏi/nhắc; `ghi_su_dung` ghi skill/agent/lệnh; `observability/xem.py` tóm tắt | `hook:ghi_su_dung.py` `test:TestNhatKy` |
| HyperFrames: tên font gốc bị thay bằng bộ chỉ có chữ Latin, ư ơ ự hiện sai font | máy | Font riêng có bộ chữ Việt trong skill; test ép chỉ dùng font đó và kiểm file font đủ chữ cái | `code:skills/motion-graphics-tan/assets/fonts/font-face.json` `test:TestFontDuTiengViet` |
| Remotion: chữ Arial đậm 800/900 → Chrome lấy Arial Black, thiếu 92 chữ có dấu ("THẠNH THỦY": Ạ, Ủ lệch font) | máy | `kiem_font_viet.py` mở đúng file font theo luật chọn độ đậm CSS, kiểm đủ chữ Việt cho mọi `fontWeight` trong mẫu `.tsx`; test đỏ nếu có chỗ thiếu | `code:scripts/kiem_font_viet.py` `test:TestKiemFont` |
| Mẫu đồ họa có file nhưng quên đăng ký / quên ghi "dùng khi nào" → không ai biết mà dùng (`MoDauBanTin`) | máy | `do-hoa/danh-muc.json` (nhóm + dùng khi) bắt buộc khớp `Root.tsx` và `src/mau/*.tsx`; trang xem trước `lam_gallery.mjs` đọc từ đó | `code:do-hoa/danh-muc.json` `test:TestDanhMucDoHoa` |
| Đồ họa dựng 30 hình/giây rồi đổi sang 25 cho bản phát sóng → bỏ 1/6 số hình, chữ chạy/lia bản đồ giật | máy | `FPS` trong `do-hoa/src/chung.tsx` đọc `REMOTION_FPS` (mặc định 30); bản phát sóng render với `REMOTION_FPS=25`; test cấm ghi cứng fps | `code:do-hoa/src/chung.tsx` `test:TestFpsDoHoa` |
| HyperFrames: tên biến nội dung trùng biến CSS làm mất màu mà render vẫn chạy | máy | Test ép biến không trùng CSS; `render_mau.py` đọc mọi mục của `check` | `code:skills/motion-graphics-tan/scripts/render_mau.py` `test:TestTheMau` |
| Skill chỉ một nguồn, không chép tay ra `~/.claude/skills` | máy | `sync_skills.py --check` báo bản chép riêng đã lệch repo; 15 skill dùng junction về `.claude/skills/` | `code:scripts/sync_skills.py` `test:TestBanChepRieng` |
| Đầu phiên phải đọc tiến độ | máy | `session_start` nạp `PROGRESS.md` vào ngữ cảnh | `hook:session_start.py` `test:TestSessionStart` |
| Xử lý âm thanh không bóp dải động | máy | `guard_video` chặn `loudnorm` một lượt thiếu `linear=true` | `hook:guard_video.py` `test:TestGuardVideo` |
| Chạy nhẹ, đừng làm nóng máy | máy | `guard_video` chặn x264/x265 thiếu `-preset faster` hoặc nhanh hơn; `tan_studio` mặc định `faster` | `hook:guard_video.py` `test:TestGuardVideo` `code:tan_studio/video.py` |
| Máy hay sập khi chạy nặng: một việc nặng một lúc | máy | `guard_video` chặn ffmpeg mới khi đang có `ffmpeg.exe` chạy | `hook:guard_video.py` `test:TestGuardVideo` |
| Không tự ý dùng dịch vụ trả phí (HeyGen) | máy | `guard_tra_phi` hỏi người dùng mỗi lần gọi HeyGen | `hook:guard_tra_phi.py` `test:TestGuardTraPhi` |
| App: thư viện mới và migration phải hỏi; không đưa secret ra code client | máy | `guard_app` hỏi trước `npm i <gói>`/`pip install <gói>`/migration/`DROP TABLE`; chặn secret mang tiền tố công khai và Stripe `sk_live_` | `hook:guard_app.py` `test:TestGuardApp` |
| remotion.exe bị Windows chặn | máy | Mẫu Remotion mới không dùng `OffthreadVideo` (trừ `NguoiNoiPip`, `PhuNu96`) | `test:TestRemotionKhongDungOffthreadVideo` |
| VieNeu-TTS: số phải viết thành chữ | máy | Chuẩn hóa số trước khi đọc | `code:tan_studio/normalize.py` `test:TestSoThanhChu` `test:TestNormalizeNumbers` |
| Đo bằng ASR phải nghe nhiều lần | máy | Chấm TTS nghe ở nhiều temperature | `code:tan_studio/evaluation.py` `test:TestDanhGiaTTS` |
| Rút kinh nghiệm sau mỗi video | máy | Mỗi dòng nhật ký bản tin phải trỏ tới test/script/tài liệu có thật | `test:TestNhatKyBanTin` |
| Cảnh người dùng đã duyệt là khóa: đổi cảnh nào phải có lời họ cho cảnh đó | máy | `duyet-nhap` khóa cảnh, `doi-canh` ghi lời cho phép, `so_ban_duyet.py` so phim trước khi giao | `code:skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/so_ban_duyet.py` `test:TestKhoaCanhDaDuyet` `test:TestSoBanDuyet` |
| Chốt đầu mỗi video (giọng, chữ, banner, tiếng thật, chỉ tiếng laser, lọc tạp âm, file gốc dùng lại) và tự chấm ≥ 9 có số đo trước khi giao | máy | Phiếu `chot.json` phải đủ mục, người dùng duyệt; `khuon.py` tự chặn dựng, `phieu_chot.py xuat` chặn giao (hook chặn thêm chỉ có ở att-news) | `code:skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py` `test:TestPhieuChotDau` `test:TestCongGiao` |
| Đọc giọng AI làm máy sập: ép nhân tiết kiệm điện, đoạn ngắn, dùng lại câu đã đọc | máy | `doc_giong_nhe.py` mặc định ép nhân E, 2 luồng, lưu từng đoạn; `ghep_giong.py` ghép câu cũ với câu mới | `code:scripts/doc_giong_nhe.py` `test:TestGhepGiong` |
| Video tiểu sử ứng cử: không đọc phần gia đình; thông tin thiếu thì hỏi | người | Quy trình ở `docs/video-tieu-su-ung-cu.md` | memory |
| Script chạy nền phải lưu từng bước | người | Cách viết script, không dò được bằng lệnh | memory |
| Chọn bản TTS bằng điểm số | người | Quy trình chấm, đã có ở `tan_studio/evaluation.py` nhưng chọn công thức là phán đoán | memory |
| Chấm TTS bằng whisper small trên máy này | người | Cấu hình theo máy | memory |
| Bản tin ATT NEWS không dùng nhạc nền | người | Tùy thể loại; video quảng bá vẫn cần nhạc | memory, skill song ngữ |
| Phong cách phim tài liệu | người | Thẩm mỹ | memory |
| Phong cách edit ATT NEWS | người | Đã chốt trong `references/phong-cach-att-news.md` | skill song ngữ |
| Video quảng bá dịch vụ | người | Câu chữ trên thẻ | memory |
| Không tự ý cắt lời người nói | người | Phải nghe nội dung mới biết chỗ nào hỏng | memory |
| Người dùng chỉ file nào thì dùng file đó | người | Cách giao tiếp | memory |
| Xuất file vào thư mục người dùng mở (Desktop) | người | Đích xuất tùy việc; `outputs/` vẫn dùng cho nghiệm thu | memory |
| Tải video đúng thư mục | người | Câu dặn áp cho cả lô link | memory |
| Tự động định tuyến pipeline video | người | Cách làm việc | memory |
