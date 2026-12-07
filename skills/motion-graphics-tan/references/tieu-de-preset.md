# Tiêu đề kiểu "title preset" (15 kiểu chữ nhiều lớp, tiếng động riêng từng kiểu)

Thẻ mẫu: `assets/tieu-de-preset/index.html`. Công cụ: `scripts/render_tieu_de.py`.
Học **thể loại** chữ tiêu đề nhiều lớp đang thịnh trên CapCut, Reels (chữ viết tay đè lên chữ in đậm, chuyển màu, viền dày, phát sáng, nổi khối), **không chép mẫu của gói preset bán có phí**. Màu, chữ, bố cục là của mình.

## Cấu trúc

| Lớp | Biến | Font |
|---|---|---|
| Chữ nhấn viết tay, nghiêng, đè góc trên trái | `nhan` | Dancing Script, Great Vibes, Pacifico, Lobster |
| Chữ chính in đậm, vẽ bằng SVG (chuyển màu, viền, sáng, nổi khối) | `chinh` | Anton, Bungee, Paytone One, Oswald |
| Dòng phụ nhỏ, lệch phải | `phu` | Oswald, Paytone One |
| Nhãn viên thuốc (ngày, nguồn, giá), bo tròn, dưới cùng; để trống thì không có | `vien` | Oswald |

Font trong `assets/tieu-de-preset/fonts/` (Google Fonts, OFL, đủ dấu tiếng Việt, đặt tên đuôi ` VN`). Chữ chính tự co cho vừa 84% chiều ngang khung.

## 15 kiểu

| Kiểu | Dùng khi | Vào |
|---|---|---|
| `vang-kim` | Tên chương trình, tiêu đề bản tin | Bật lên |
| `neon` | Sự kiện đêm, ca nhạc | Chớp neon |
| `bang-do` | Tin nóng, tin khẩn | Băng đỏ quét |
| `noi-khoi` | Mẹo, bí quyết, hướng dẫn | Đập xuống + rung |
| `vien-doi` | Kỹ năng, bài học | Vẽ viền rồi đổ màu |
| `sang-trong` | Lễ kỷ niệm, thư mời | Trôi lên chậm |
| `sale-nong` | Khuyến mãi, giảm giá | Đập + tia bung |
| `xanh-tuoi` | Nông sản, môi trường | Bật lên |
| `bang-mau` | Chuyên đề, chuyên mục | Băng xanh quét |
| `chu-rong` | Mở chương, hành trình | Vẽ viền rồi mực dâng |
| `go-chu` | Mẹo, cảnh báo, kiến thức | Gõ từng chữ |
| `toc-do` | Thể thao, tốc độ | Trượt nghiêng |
| `tit-tin` | **Tít bản tin ATT**: dòng trên là chuyên mục/địa điểm (ô vàng, chữ in, không nghiêng), tít trên băng navy, viên thuốc ghi ngày | Băng navy quét |
| `con-so` | **Số liệu trong tin**: số to đếm lên (giữ `%`, `tỷ`; dấu chấm ngăn hàng nghìn), đơn vị ở dòng phụ, nguồn ở viên thuốc | Đếm lên |
| `tin-vui` | Khen thưởng, kỷ niệm, thành tích: ánh kim + chữ viết tay + lấp lánh | Bật lên + chuông |

Không hợp tin buồn: `neon`, `sale-nong`, `toc-do`, `noi-khoi`, `tin-vui`. Tin buồn, tin trang trọng: `tit-tin` hoặc `sang-trong`.

## Tiếng động theo kiểu

Mỗi kiểu vào có tiếng riêng, đặt đúng lúc hình chạm (`ke_am()` trong `render_tieu_de.py`). Mốc lấy từ dòng `const NHIP` trong `index.html` — **một nguồn cho cả hình và tiếng**: đổi nhịp thì chỉ sửa dòng đó.

| Kiểu vào | Kiểu dùng | Tiếng |
|---|---|---|
| bật | vang-kim, xanh-tuoi, tin-vui | vút vào, pop lúc chữ chạm cỡ thật (~55% thời gian bật) |
| đập | noi-khoi, sale-nong | vút nhanh, tiếng đập trầm lúc chạm |
| băng quét | bang-do, bang-mau, tit-tin | vút dài theo băng, blip lúc chữ lộ hết |
| trôi | sang-trong | vút nhẹ, chuông lúc dừng |
| chớp neon | neon | tiếng tách theo từng lần chớp |
| vẽ viền | vien-doi, chu-rong | tiếng bút vẽ, pop lúc đổ màu |
| gõ chữ | go-chu | tiếng phím, đúng số ký tự |
| trượt | toc-do | vút nhanh, tách lúc dừng |
| đếm | con-so | tiếng tích dày dần theo số, pop lúc dừng |

Chung: blip khi chữ nhấn hiện, pop nhỏ khi viên thuốc hiện (chỉ khi có chữ), vút ra cuối thẻ. Cùng hợp âm Đô trưởng, chuẩn −20 LUFS.

## Lệnh

```powershell
cd skills\motion-graphics-tan\scripts
python render_tieu_de.py --ds
python render_tieu_de.py --bang
python render_tieu_de.py vang-kim --nhan "Bản tin" --chinh "AN THẠNH THỦY" --phu "Thứ Năm, 27/11/2026"
python render_tieu_de.py sale-nong --chinh "50%" --png
python render_tieu_de.py bang-do --doc --giay 5
python render_tieu_de.py tit-tin --nhan "Tin địa phương · An Thạnh Thủy" --chinh "HỌP DÂN BÀN ĐƯỜNG MỚI" --vien "08/12/2026" --xem
python render_tieu_de.py con-so --nhan "Vốn làm đường" --chinh "2.500" --phu "triệu đồng" --vien "Nguồn: UBND xã"
```

- `--xem`: chạy khô — in file sẽ ra, chữ, và kế hoạch tiếng (giây – tiếng), không render.
- `--bang`: ảnh tĩnh mọi kiểu ghép 4 cột trên nền xám để chọn kiểu. Dùng lệnh `snapshot` nên không render video.
- Mặc định: `.mov` ProRes nền trong suốt kèm tiếng động (`scripts/sfx`, −20 LUFS), kéo thẳng vào Premiere.
- `--png`: ảnh tĩnh trong suốt để làm thumbnail.

## Luật

- Không tween `filter` (hiệu ứng sáng, nổi khối là `filter` tĩnh trên SVG). Độ nghiêng đặt bằng `gsap.set`, không dùng CSS `transform` trên phần tử GSAP điều khiển.
- Không dùng `background-clip: text`. Chữ chuyển màu là SVG `<text>` với `linearGradient`.
- Dựng thẻ sau `document.fonts.ready`, đăng ký timeline ở cuối hàm async để đo chữ đúng font.
- Thêm kiểu mới: thêm 1 mục vào `KIEU` trong `index.html` (và tên vào nhãn biến `kieu`), tên vào `KIEU` + 1 dòng 4 chữ mẫu vào `MAU_CHU` trong `render_tieu_de.py`, 1 dòng vào bảng trên. `tests/test_tieu_de_preset.py` bắt thiếu.
