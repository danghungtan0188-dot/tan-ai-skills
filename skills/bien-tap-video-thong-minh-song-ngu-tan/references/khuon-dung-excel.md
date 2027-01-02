# Khuôn dựng từ Excel: dựng video không cần AI

Dùng khi không có AI, hoặc khi muốn tự dựng một phóng sự kiểu "Tri ân thương binh" (23/12/2026). Anh điền **một file
`du-an.xlsx`**, rồi chạy lệnh `scripts/khuon.py`. Máy dựng là code đã dựng video tri ân, đọc mọi lựa chọn từ Excel.

## Cách dễ nhất: bấm đúp `ATT-NEWS.bat`

File `ATT-NEWS.bat` nằm ở thư mục gốc repo. Bấm đúp vào nó, cửa sổ có nút bấm mở ra, không cần gõ lệnh.
**Sổ tay có ảnh** cho người không biết code: [docs/so-tay/index.html](../../../docs/so-tay/index.html) (nút **📖 Sổ tay** trong cửa sổ).

1. **Chọn thư mục…** (hoặc bấm **1. Tạo dự án mới**). Cửa sổ nhớ dự án cho lần sau. Bấm 1 trên dự án đã có thì giữ nguyên file.
2. Cạnh mỗi nút có dấu trạng thái: **✓ xanh** xong, **● cam** còn việc (kèm lý do, ví dụ "2 câu cần đọc"). Nút **tô vàng**
   là bước nên bấm tiếp; dòng dưới nút **▶ LÀM HẾT** tóm tắt "Còn việc: …" hoặc "Video đã xuất bản mới nhất".
3. Video mới: **2. Mở Excel** → điền → **3. Kiểm Excel** (đến khi ĐẠT) → **▶ LÀM HẾT**.
4. **Sửa video: sửa Excel → lưu → ▶ LÀM HẾT.** Máy tự nhận phần đã sửa (`khuon_dung/doi.py`): câu lời đọc đổi chữ/giọng
   → đọc lại đúng câu đó; dòng cảnh đổi → dựng lại đúng cảnh đó; chữ khóa/banner/bộ chữ đổi → vẽ lại đúng hình đó.
   Thay file clip mà **giữ nguyên tên** thì máy không nhận ra: gõ mã cảnh vào ô cạnh **11. Dựng cảnh** rồi bấm.
   **Không muốn mở Excel:** bấm **✎ CHỈNH SỬA** (`menu_sua.py` + `khuon_dung/sua.py`). Chọn cảnh, sửa ô ở 4 thẻ
   Hình/Chữ/Banner tên/Hiệu ứng hoặc bấm nút sửa nhanh (zoom, tốc độ, mờ vào ra, ảnh tĩnh, chống rung, tắt phụ đề);
   thêm/nhân đôi/xóa/đưa lên xuống cảnh, thêm clip nối; thẻ Lời đọc sửa từng câu. **💾 Lưu** chỉ ghi giá trị ô (giữ màu,
   ô chọn, công thức), báo lỗi Kiểm của cảnh đó; mỗi lần lưu chép bản cũ vào `ra/sao-luu/` (giữ 30), **↶ Hoàn tác** lấy
   lại. **👁 Xem trước cảnh** = `khuon.py xem <mã>` (đọc giọng câu mới, tính giây, vẽ đồ họa, chụp khung giữa cảnh, không
   dựng). **▶ Lưu và làm video** = Lưu + LÀM HẾT. File đang mở trong Excel/WPS thì không lưu được (máy báo).
   Thẻ **⚙ Chung** sửa trang Chung, nút **📂 Chọn** mở hộp chọn thư mục/file (thư mục clip, logo, thẻ mở/kết, nhạc).
   **1. Tạo dự án mới** tự điền đường dẫn đầy đủ tới logo, thẻ mở/kết, chữ thẻ mở của dự án gần nhất cùng thư mục cha
   có `dh/lop/logo-mau.png`, và nhạc mới nhất trong `media/nhac` của các dự án đó (không chép, ~630 MB). **Kiểm Excel**
   báo `Chung: không thấy …` nếu logo / thẻ mở (khi có cảnh the-mo) / thẻ kết (khi có cảnh ket) / nhạc không có.
5. Chữ chạy ở khung phải; dòng `LỖI` tô đỏ, ghi rõ cảnh, dòng Excel và nút cần bấm. **■ Dừng** tắt cả ffmpeg/giọng đọc
   bên trong; cảnh đang dựng dở bị bỏ (dựng vào file tạm, xong mới đổi tên), cảnh cũ giữ nguyên. Tích **Chạy thử** để chỉ
   xem sẽ làm gì.

Excel mẫu có ô chọn (Loại, Bộ chữ, Banner kiểu, "có", Giọng đọc), kiểm số (Tốc độ 0.2–4, Zoom 1–3, Tâm 0–1, Mờ 0–75 khung…),
màu cột theo nhóm, màu dòng theo loại cảnh, trang **Hướng dẫn**; trang Lời đọc tự tính số chữ và giây ước tính
(3,7 chữ/giây, đo trên 17 câu giọng Hùng Tân). Thứ tự cột, tên trang và 2 dòng đầu trang Cảnh không đổi: file cũ vẫn đọc được.

Video cuối lưu ra Desktop với tên `<tên thư mục dự án>.mp4`. Máy chỉ chạy một việc một lúc, ưu tiên thấp, để máy không nóng.
Máy cần có Python 3; `ATT-NEWS.bat` báo nếu chưa có.

## Các bước bằng lệnh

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
python khuon.py nhap    ..\..\..\kenh\du-an\<ten>      # bản nháp từ clip thô: xem và đổi cảnh TRƯỚC khi dựng
python khuon.py tat-ca  ..\..\..\kenh\du-an\<ten>      # chạy hết các bước trên
```

Thêm `--xem` vào lệnh nào cũng được: in ra sẽ làm gì mà không ghi, không render. Sửa một cảnh thì chạy
`dung <du_an> v3 --lai`, rồi `tron` (nếu đổi lời hoặc giây) và `ghep`.

Bước `dung` (và nút 11. Dựng cảnh) tự soi cảnh trước (`khuon.py soi <dự án>`): còn cảnh lặp, rung hoặc hết clip thì
**không dựng**. Cách làm kỹ từng khâu: [quy-trinh-ky-tung-khau.md](quy-trinh-ky-tung-khau.md).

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
| `the` | thẻ thông tin | Câu, Thẻ: `kiểu\|chữ tay\|CHỮ LỚN\|nhãn 1\|…` = thẻ 3D máy tự vẽ (`the_3d.py --ds`), không cần Clip; hoặc file .mov (`render_mau.py` / `render_tieu_de.py`) + Clip làm nền mờ |
| `tieng-that` | phỏng vấn, tiếng hiện trường | Clip, Vào, Ra; Banner kiểu + Banner chữ |
| `ket` | thẻ kết | Dài; Thẻ (nếu khác thẻ kết ở trang Chung) |

- **Nhiều cảnh trong một lời bình:** để trống cột Mã ở dòng dưới và điền Clip. Thời lượng chia đều cho các cảnh.
- **Ảnh tĩnh:** điền "có" thì máy lấy 1 khung ở giây Vào rồi zoom chậm.
- **Banner tên:** Banner kiểu `thuc-hien --mau do`, Banner chữ `Ông Võ Văn Lợi|Thương binh, ấp Bình Thọ`. Lệnh
  `do-hoa` gọi `banner_dai.py`. Đã có file `.mov` thì điền Banner tệp.
- **Bộ chữ CapCut:** `que-huong` hoặc `que-huong|Đậm chất|MIỀN TÂY` (gọi `bo_chu.py`).
- **Tiếng động thêm:** `chime 1.9; pop 2.2; chime-thap 2.2; whoosh 0` (giây tính từ đầu cảnh).
- **Một cảnh chỉ một chữ ở mép dưới:** Chữ khóa, Bộ chữ và Banner tên đều nằm mép dưới. Cảnh có Chữ khóa thì
  không điền Bộ chữ hoặc Banner (Kiểm Excel sẽ báo lỗi). Muốn cả hai thì tách thành 2 cảnh.
- **Che mặt:** chữ khóa nằm mép dưới, banner theo `banner_dai.py`; xem khung (`khung`) trước khi dựng.

## Bảng nút 3 nhóm (29/12/2026)

① Chuẩn bị → ② Nghe và xem thử → ③ Dựng và xuất. Bài học từ hai video cuối tháng 12 đã thành nút:

| Nút | Lệnh | Ghi ra |
|---|---|---|
| 4. Nghe thử giọng | `khuon.py nghe-thu` | `thu/nghe-thu.wav` (câu đã đọc dùng luôn) |
| 5. Đọc hết lời (ô: đọc lại câu) | `khuon.py giong [3 5]` | `media/giong/` |
| 6. Nghe lại giọng | `khuon.py nghe-lai [3 5]` | `thu/nghe-lai.json` |
| 7. Soi cảnh (cửa sổ Sửa / Giữ cảnh này) | `khuon.py soi [--cho-qua MA:CLIP]` | `soi.json`, `thu/soi-canh.jpg` |
| 8. Bản nháp | `khuon.py nhap` | `ra/nhap.mp4` (640x360, clip thô + giọng, chưa cần phiếu duyệt) |
| 12. Xuất ra Desktop | `khuon.py xuat` (= tron + ghep) | mp4 |
| 13. Kiểm video | `khuon.py kiem-video [--ra file.mp4]` | `thu/bang-video.jpg`, `thu/kiem-video.json` |

**Làm chậm (Tốc độ < 1):** clip không đủ khung thì `khuon_dung/noi_khung.py` vẽ thêm khung ở giữa, không lặp khung cũ. Đo
30/12/2026 trên 5 giây clip 24 hình/giây ở tốc độ 0,7: cách cũ 39 khung lặp, cách mới 0; dựng lâu hơn (13 giây thay vì 2,4).

Không còn nút Tính giây: Excel hoặc giọng mới hơn `lich.json` thì các lệnh sau tự tính lại.
Đo trên dự án tập dượt (38 s): thẻ 3D 10,4 s vẽ 78 s, dựng 2 cảnh 51 s, xuất 13 s, kiểm video 10 s.

## Thẻ viết riêng (khi có AI hoặc người biết code)

Thẻ chuyển động đặc biệt (như 5 thẻ của video tri ân) để trong `<du_an>/the_rieng.py`:
`ve_the(f, m, t, D, H)` vẽ lên khung `f` (dùng `H.dat`, `H.ra_`, `H.doan`...), và `lop()` trả `{tên lớp: html}`
để `do-hoa` chụp thành PNG. Cột Thẻ ghi tên thẻ (`tien`). Không có AI thì dùng thẻ `.mov` từ thư viện.

## Đã kiểm cửa sổ bấm nút (25/12/2026)

- 9 test (`tests/test_menu_khuon.py`), trong đó có test mở cửa sổ thật rồi bấm "Tạo dự án" và "Kiểm Excel".
- Mở bằng `ATT-NEWS.bat`, cửa sổ nhớ dự án. Bấm "Tính giây" trên dự án diễn tập tri ân: báo đúng 21 lỗi thiếu clip
  (clip thô không còn trên máy).

## Đã chạy trọn một video thử bằng nút "Làm hết" (25/12/2026)

Dự án thử 6 cảnh, 29 giây, có đủ mở nhanh + chữ khóa, thẻ mở, lời bình + bộ chữ, tiếng thật + banner, lời bình nhiều
cảnh + ảnh tĩnh + tiếng chime + mờ ra, thẻ kết. Chạy trọn hết 4 phút 31 giây. Bản xuất 1920×1080, 25 khung/giây,
−14,5 LUFS, đỉnh −1,8 dB. Sửa 1 cảnh (Kiểm → Tính giây → Dựng lại v1 → Trộn → Xuất) mất 3 phút 29 giây.

Ba lỗi thật lộ ra khi chạy trọn, đã sửa và có test:

1. Dự án không có `font-face.css` riêng → bước Vẽ đồ họa hỏng ("NetworkError"), vì đường dẫn font sai. Bộ font chung
   còn thiếu Montserrat VN. Nay đường dẫn font được dò ra file thật, thiếu font thì báo lỗi rõ.
2. Bộ chữ và Chữ khóa cùng một cảnh đè lên nhau. Nay Kiểm Excel chặn (cả cặp Banner + Chữ khóa).
3. Ô chữ hiện dòng báo lỗi giả của ffmpeg (đóng nguồn sớm), làm người dùng tưởng hỏng. Đã tắt.

## Đã kiểm (25/12/2026, diễn tập trên video tri ân)

- Chuyển 25 cảnh và 17 câu của video tri ân sang Excel, tính lại lịch: **khớp tuyệt đối** với bản đã giao, 25/25 cảnh,
  tổng 206,24 s.
- Dựng lại từ Excel rồi so với bản đã giao:
  - thẻ kết: giống hệt từng điểm ảnh;
  - thẻ mở: PSNR 54 dB;
  - cảnh phỏng vấn s3: PSNR 44 dB, banner, logo và bố cục trùng khớp.
- s3 hơi tối hơn. Lý do: clip thô C0511 không còn trên máy, phải dùng bản xuất lại `pv-ong-loi.mp4` thay vào.
- Chưa dựng lại được các cảnh lời bình và thẻ: clip thô (`Desktop\video1`) đã không còn trên máy.
