# Quy trình phóng sự trao quà / tri ân (giọng đọc + tiếng thật + đồ họa CapCut)

Rút từ video "Tri ân thương binh – trao sổ tiết kiệm 1,4 tỷ đồng" (xã An Thạnh Thủy, 23/12/2026, 3:24).
Dự án mẫu: `kenh/du-an/tri-an-thuong-binh-vingroup/` (`lich.py`, `dung.py`, `tron.py`, `ghep.py`, `soi_mat.py`).

## Chốt ngay đầu, trước khi dựng

**Bắt buộc có phiếu chốt** `chot.json` trong thư mục dự án (bài học 23/12: các mục dưới chỉ ghi chữ nên vẫn bị làm sai, người dùng phải bắt sửa nhiều vòng):

```bash
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py nhan kenh/du-an/<ten> "<lời anh>" --kich-ban <file>   # điền sẵn phiếu + bảng duyệt-lần-đầu (thay cho tao)
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py tao  kenh/du-an/<ten>   # phiếu mẫu, mặc định đúng luật đã chốt
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py kiem kenh/du-an/<ten>   # đủ mục + người dùng đã duyệt?
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py nhap kenh/du-an/<ten> ra/BAN.mp4 [--xem]   # bản nháp 540p + bảng khung, gửi anh xem cả phim
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py do   kenh/du-an/<ten> ra/BAN.mp4   # đo máy, ghi vào phiếu
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phieu_chot.py giao kenh/du-an/<ten>   # mọi mục chấm PASS có số đo, điểm ≥ mức
```

Phiếu ghi: giọng (mặc định Bình Phan, file mẫu phải có thật; giọng khác chỉ khi người dùng chọn), kiểu chữ, banner, có tiếng thật không, tiếng đồ họa (`chi-laser`/`tat`), bộ lọc tạp âm (đúng bộ đã chốt, khác thì phải cho nghe so sánh), file gốc của từng thành phần dùng lại, mức điểm (≥ 9), lời duyệt nguyên văn của người dùng. Đưa người dùng duyệt phiếu **một lần trước khi dựng**.
Thêm 25/12 (hai vòng sửa video 23/12 chưa có gì chặn, và để gom góp ý vào một vòng):

| Mục phiếu | Hỏi anh lúc nhận lệnh | Máy chặn khi giao |
|---|---|---|
| `canh_sach` | Khoảnh khắc chính nào không đặt chữ (trao sổ, trao bảng), giây trên bản cuối; không có thì `[]` | Chữ/banner/thẻ nào trùng khoảng đó |
| `chu_toi_da_moi_phut` | Mặc định 3 chữ CapCut trong 60 s bất kỳ | Đặt dày hơn |
| `ten_chuc_danh` | Nguyên văn mọi tên, chức danh, địa danh trên banner; không có banner tên thì `[]` | Banner lệch một chữ so với bản đã duyệt |
| `ban_nhap` | — | Chưa có bản nháp, hoặc anh chưa xem và góp ý |

Người dựng ghi mọi lớp chữ đã đặt vào `lop_chu.json` trong thư mục dự án: `[{"loai": "capcut|banner|the|chu", "t0": giây, "t1": giây, "chu": "..."}]`. Thứ tự: dựng → `nhap` → anh xem bản nháp, góp ý một lần → sửa → bản đẹp → `do` → `giao`.

`khuon.py` tự chặn dựng khi phiếu chưa duyệt; giao bằng `phieu_chot.py xuat`. Hook `kenh/hooks/chan_phieu_chot.py` (chỉ att-news) chặn thêm `dung.py`/`tron.py`/`ghep.py` của dự án khi phiếu chưa đạt, và chặn lệnh xuất/chép `.mp4` ra Desktop khi cổng giao chưa đạt (còn mục FAIL, PASS không có số đo, điểm dưới mức). Chưa đạt thì sửa tiếp, không giao kèm lời xin lỗi.

| Hỏi | Lần này chốt |
|---|---|
| Đoạn nào giữ **tiếng thật**, của ai, chức danh viết đúng thế nào | Bà Thảo (C0504), trao sổ (C0510), ông Tú (C0502), ông Lợi (C0511); chức danh người dùng sửa 2 lần ("ấp Bình Thọ", không phải "xã") |
| Phỏng vấn có phụ đề không | **Chỉ banner tên**, không phụ đề |
| Banner tên | Banner tin tức mới: `banner_dai.py thuc-hien --mau do --chu "NHÃN|Tên – Chức danh"` (không dùng lower-third trơn) |
| Thẻ mở đầu / kết | Mở đầu sau hook (6 s) = KetLaser Remotion nền navy (`nen:"navy"`, `tieuDe:" "`, `donVi:""`, `loiMoi:""`) 0–3 s: tia laser vẽ logo **giống thẻ kết**; 3–3,5 s logo thu nhỏ bay lên; từ 3,5 s chữ vàng phát sáng (`bo_chu.py que-huong --dat giua --rong 0.86`, dòng dưới ghi rõ số lượng: "trao 2 sổ tiết kiệm 1,4 tỷ đồng"). Không tự vẽ laser giả. Thẻ xanh lá KetLaser **chỉ ở cuối** |
| Logo góc | **Logo màu ATT NEWS** (A đỏ, T xanh lá, T xanh dương + ô NEWS), rộng 230 px, cách mép 5% (x = W−230−96, y = 54). Cắt từ khung KetLaser cuối theo **khung chữ nhật bo góc**, không tách nền bằng so màu (mất chữ T xanh lá, ô NEWS trùng màu nền). Soi phóng to đủ 3 màu trước khi dựng. Bản `att-news-trang-bong.png` chỉ để đóng dấu ảnh |
| Clip thô bị xoá | Hỏi lại danh sách clip trước khi dựng; không dùng clip người dùng đã xoá |
| Giọng đọc | **Giọng máy "Bình Phan"** (người dùng chốt 23/12, mẫu nghe: file "Tiểu sử tóm tắt" của video tiểu sử ứng cử): VietVoice-TTS nhân giọng từ `~/.codex/skills/giong-doc-binh-phan/assets/mau-giong.wav` + `loi-mau.txt`, tốc độ 0,96, đọc từng đoạn 2–10 s bằng `doc_giong_nhe.py` (chạy nhẹ). **Không** dùng VieNeu "Hùng Tân chân thật" / "- script" cho thuyết minh nếu người dùng không nói. Video tri ân 23/12 đọc nhầm bằng VieNeu, đã đăng nên không đọc lại |
| Thành phần dùng lại | Thẻ mở/kết KetLaser, logo màu, banner, tiếng đồ họa: **lấy đúng file/composition của video trước**, không tự làm bản thay thế. Liệt kê ra trước khi dựng, soi phóng to từng thứ |
| Mức chất lượng | Người dùng đòi ≥ 9/10: tự chấm theo bảng điểm trước khi giao, chưa đạt thì sửa tiếp. Lần này giao bản tự chấm 8,5 (lặp clip C0510, cảnh trao sổ cuối hai người cúi mặt) |

## Chữ CapCut: ít mà đúng chỗ

- Chỉ đặt chữ ở hook, câu mở, câu có ngày/địa điểm, câu chốt ý. Bỏ ở cảnh chỉ minh hoạ (lần này bỏ 5/12 chỗ).
- **Không chữ trên cảnh có tấm bảng/biểu trưng đang trao** (bảng đỏ "Tri ân… 700.000.000 VND"): để bảng hiện rõ.
- Không che mặt: chạy `soi_mat.py` (YuNet trên khung gốc, so với khung đã đặt chữ, mỗi 0,4 s). Bỏ qua khung chớp sáng/mờ đen (chữ chiếm > 60% khung).
- Phụ đề karaoke tự ngắt dòng không tách tên riêng: nối tên bằng dấu cách không ngắt (U+00A0) rồi `split(' ')`.

## Hình

- Đo rung trước khi chọn đoạn: `scripts/do_rung.py CLIP vao ra` (ngưỡng 1,5 px ở 320 rộng). Khúc rung không có lời → cắt; khúc rung đang có người nói → `deshake=rx=32:ry=32` (rx, ry phải là bội của 16) + cắt viền 6%.
- Xem trước: `dung.py --khung id:t,...` → ghép bảng 4 cột gửi người dùng **trước** khi render cả video.

## Tiếng (đã duyệt)

| Lớp | Mức |
|---|---|
| Giọng đọc | −16 LUFS từng câu |
| Tiếng thật | −18 LUFS, highpass 80 Hz |
| Nhạc dưới giọng / thẻ | −17 dB so với nhạc chuẩn −16 (người dùng bảo "to hơn xíu", trước là −21) |
| Nhạc dưới tiếng thật | −27 dB |
| Nhạc hook / mở / kết | −7 / −6 / −6 dB |
| Tiếng đồ họa | **Chỉ giữ tiếng tia laser** ở thẻ mở/kết KetLaser (người dùng chốt 23/12). Bỏ hết whoosh, pop, chime, riser, impact và tiếng của chữ CapCut, banner (người dùng nghe thành "u u"). KetLaser render PNG không kèm tiếng: phải tự đặt tiếng laser đúng lúc tia vẽ logo |
| Tạp âm | Tiếng thật (người nói qua loa hội trường): `highpass=f=120,lowpass=f=7500,afftdn=nr=24:nf=-40:tn=1,anlmdn=s=6:p=0.002:r=0.006,agate=threshold=0.015:ratio=3:attack=5:release=300` rồi loudnorm −18. Người dùng nghe so sánh và chốt 23/12: nền ồn −37 → −42 dB, lời giữ nguyên. Lọc mạnh hơn nữa dễ méo tiếng như nói trong ống. Thay cho `afftdn=nf=-28` (lọc quá nhẹ, người dùng chê) |
| Tổng | −14,5 LUFS, đỉnh −1,4 dB (loudnorm TP=−2,0 vì AAC đẩy đỉnh lên ~0,6 dB) |

## Thời gian đo được (máy này, ưu tiên thấp, từng việc một)

Dựng 25 đoạn 1080p (204–206 s): 11–16 phút. Trộn tiếng + ghép: 2–8 phút. Đổi logo = dựng lại toàn bộ hình; đổi nhạc chỉ cần trộn + ghép.

## Lỗi quy trình cần tránh

- Vòng chờ nền kiểu `until grep …; do sleep` dễ kẹt mãi (điều kiện không bao giờ đúng). Chờ bằng thông báo xong việc, rồi mới chạy bước sau.
- Hook `guard_video` chặn chạy ffmpeg khi đang có ffmpeg khác: xếp việc nối tiếp, không song song.
- Lệnh `--khung` dừng giữa chừng thì các ảnh sau là **ảnh cũ**: đếm số ảnh in ra trước khi ghép bảng.
