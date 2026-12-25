# Khuôn dựng từ Excel: dựng video không cần AI

Dùng khi không có AI, hoặc khi muốn tự dựng một phóng sự kiểu "Tri ân thương binh" (23/12/2026). Anh điền **một file
`du-an.xlsx`**, rồi chạy lệnh `scripts/khuon.py`. Máy dựng là code đã dựng video tri ân, đọc mọi lựa chọn từ Excel.

## Các bước

```powershell
cd skills\bien-tap-video-thong-minh-song-ngu-tan\scripts
python khuon.py tao     ..\..\..\kenh\du-an\<ten>      # tạo thư mục + du-an.xlsx mẫu
python khuon.py kiem    ..\..\..\kenh\du-an\<ten>      # báo lỗi Excel theo cảnh, theo dòng
python khuon.py giong   ..\..\..\kenh\du-an\<ten>      # đọc giọng câu chưa có
python khuon.py lich    ..\..\..\kenh\du-an\<ten>      # tính giây từng cảnh
python khuon.py do-hoa  ..\..\..\kenh\du-an\<ten>      # chữ khóa, banner tên, bộ chữ CapCut
python khuon.py khung   ..\..\..\kenh\du-an\<ten> v1:2.5   # xem trước 1 khung, chưa render
python khuon.py dung    ..\..\..\kenh\du-an\<ten>      # dựng cảnh chưa có (thêm --lai để dựng lại hết)
python khuon.py tron    ..\..\..\kenh\du-an\<ten>      # trộn tiếng -14 LUFS
python khuon.py ghep    ..\..\..\kenh\du-an\<ten>      # ra/<File ra>.mp4
python khuon.py tat-ca  ..\..\..\kenh\du-an\<ten>      # chạy hết các bước trên
```

Thêm `--xem` vào lệnh nào cũng được: in ra sẽ làm gì mà không ghi, không render. Sửa một cảnh thì chạy
`dung <du_an> v3 --lai`, rồi `tron` (nếu đổi lời hoặc giây) và `ghep`.

## Trang Chung

| Mục | Ý nghĩa |
|---|---|
| Thư mục clip | nơi để clip thô (C0505.MP4...) |
| Logo, Thẻ mở, Chữ thẻ mở, Thẻ kết | file thật của kênh (thẻ KetLaser, logo màu), lấy từ dự án trước |
| Nhạc nền | mp3 có giấy phép |
| Giọng đọc, Giọng thêm | `hung-tan-chan-that`, `mc-an-thanh-thuy`...; `--sua-tr` khi "tr" bị đọc thành "ch" |
| Clip sáng thêm | clip quay trong nhà, cần sáng thêm |
| Tên giữ liền | tên riêng không bị xuống dòng giữa chừng trong phụ đề |
| Số âm | số đọc dài hơn chữ viết (`400=2; 23/12=6`), để phụ đề chạy khớp giọng |
| Thư mục giọng, Thư mục đồ họa | mặc định `media/giong`, `dh` |

## Trang Lời đọc

Mỗi câu một dòng. Phụ đề hiện **đúng chữ này**; giọng đọc nằm ở `doan-XX.wav` (lệnh `giong` tự tạo).

## Trang Cảnh

| Loại | Dùng cho | Cột cần điền |
|---|---|---|
| `mo-nhanh` | mấy cảnh mở đầu nhanh có chớp | Clip, Vào, Tốc độ, Zoom, Dài; Chữ tay / Chữ lớn / Chữ viền nếu muốn |
| `the-mo` | thẻ KetLaser + logo + chữ vàng | Dài |
| `loi-binh` | cảnh có giọng đọc | Câu, Clip, Vào, Tốc độ, Zoom đầu/cuối, Tâm |
| `the` | thẻ thông tin trên nền mờ | Câu, Clip (làm nền), Thẻ (file .mov từ `render_mau.py` / `render_tieu_de.py`) |
| `tieng-that` | phỏng vấn, tiếng hiện trường | Clip, Vào, Ra; Banner kiểu + Banner chữ |
| `ket` | thẻ kết | Dài; Thẻ (nếu khác thẻ kết ở trang Chung) |

- **Nhiều cảnh trong một lời bình:** để trống cột Mã ở dòng dưới và điền Clip. Thời lượng chia đều cho các cảnh.
- **Ảnh tĩnh:** điền "có" thì máy lấy 1 khung ở giây Vào rồi zoom chậm.
- **Banner tên:** Banner kiểu `thuc-hien --mau do`, Banner chữ `Ông Võ Văn Lợi|Thương binh, ấp Bình Thọ`. Lệnh
  `do-hoa` gọi `banner_dai.py`. Đã có file `.mov` thì điền Banner tệp.
- **Bộ chữ CapCut:** `que-huong` hoặc `que-huong|Đậm chất|MIỀN TÂY` (gọi `bo_chu.py`).
- **Tiếng động thêm:** `chime 1.9; pop 2.2; chime-thap 2.2; whoosh 0` (giây tính từ đầu cảnh).
- **Che mặt:** chữ khóa nằm mép dưới, banner theo `banner_dai.py`; xem khung (`khung`) trước khi dựng.

## Thẻ viết riêng (khi có AI hoặc người biết code)

Thẻ chuyển động đặc biệt (như 5 thẻ của video tri ân) để trong `<du_an>/the_rieng.py`:
`ve_the(f, m, t, D, H)` vẽ lên khung `f` (dùng `H.dat`, `H.ra_`, `H.doan`...), và `lop()` trả `{tên lớp: html}`
để `do-hoa` chụp thành PNG. Cột Thẻ ghi tên thẻ (`tien`). Không có AI thì dùng thẻ `.mov` từ thư viện.

## Đã kiểm (25/12/2026, diễn tập trên video tri ân)

- Chuyển 25 cảnh và 17 câu của video tri ân sang Excel, tính lại lịch: **khớp tuyệt đối** với bản đã giao, 25/25 cảnh,
  tổng 206,24 s.
- Dựng lại từ Excel rồi so với bản đã giao:
  - thẻ kết: giống hệt từng điểm ảnh;
  - thẻ mở: PSNR 54 dB;
  - cảnh phỏng vấn s3: PSNR 44 dB, banner, logo và bố cục trùng khớp.
- s3 hơi tối hơn. Lý do: clip thô C0511 không còn trên máy, phải dùng bản xuất lại `pv-ong-loi.mp4` thay vào.
- Chưa dựng lại được các cảnh lời bình và thẻ: clip thô (`Desktop\video1`) đã không còn trên máy.
