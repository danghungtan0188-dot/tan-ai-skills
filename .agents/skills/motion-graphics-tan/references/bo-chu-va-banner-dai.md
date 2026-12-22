# Bộ chữ 63 kiểu và banner truyền hình 17 loại

Dùng hai bộ này **trước** khi tự vẽ thẻ chữ hay banner mới. Không giao banner đơn điệu: một màu phẳng, một dòng chữ, không lớp, không chuyển động.

## Bộ chữ 63 kiểu (`scripts/bo_chu.py`)

Chữ nhiều lớp kiểu gói chữ CapCut: nét bút ký chồng chữ in đậm, mặt chuyển màu kim loại, quang sáng, vệt sáng quét, băng nền vàng/xanh/đỏ/cam, biểu tượng nét, gạch bay, vòng khoanh. Xem cả bộ: `assets/bo-chu/bang-1.jpg` … `bang-5.jpg` (bảng 5: 13 kiểu kèm vật trang trí).

```bash
python bo_chu.py --ds                                                        # 63 kiểu, dùng khi nào, số mảnh chữ
python bo_chu.py que-huong --chu "Đậm chất|MIỀN TÂY|trong từng khung hình"    # .mov nền trong suốt + tiếng
python bo_chu.py dac-dia --png                                               # ảnh trong suốt làm thumbnail
python bo_chu.py 5-buoc --chu "3|việc/cần làm|trong hôm nay" --doc --xem      # khổ dọc, chạy khô
```

| Cần | Kiểu gợi ý |
|---|---|
| Mở phóng sự, quê hương | `que-huong`, `ben-dong-song`, `view-song`, `oc-dao` |
| Chuyên mục, bản tin | `tam-diem`, `tin-nong`, `dai-do-thi`, `thinh-vuong` |
| Văn hóa, lễ hội, nghệ thuật | `tinh-hoa`, `hoang-gia`, `ve-dep`, `thang-hoa` |
| Con số, tiền | `10-ty`, `gia-tien`, `tri-gia`, `can-2`, `5-buoc`, `1-can-ho` |
| Hướng dẫn, hỏi đáp | `de-dang`, `tai-sao`, `3-hieu-ung`, `edit-video`, `an-toan` |
| Khuyến mãi, sản phẩm | `uu-dai-vang`, `hang-c`, `am-thuc`, `danh-thuc`, `tang` |
| Chữ kèm vật trang trí (bảng `bang-5.jpg`) | `chia-khoa`, `tan-tam` (vương miện), `3-phut` (sao), `nang-tam` (bướm), `buoc-di` (cờ vua), `tam-nhin` (con mắt), `thanh-toan` (xấp tiền), `toi-uu` (đồng hồ), `3-buoc` (ô số), `vinh-danh` (cúp), `khoi-nghiep` (tên lửa), `lan-toa` (trái tim), `thong-bao` (loa) |

### Vật trang trí (13 kiểu cuối)

12 vật vẽ hoàn toàn bằng SVG trong `assets/bo-chu/vat.js`, không lấy hình của ai. Mỗi vật có cách vào riêng và chuyển động trong lúc giữ chữ: chìa khóa xoay rồi đung đưa, vương miện rơi nảy, bướm bay vào vỗ cánh, sao xoay, cờ vua trồi lên, mắt mở ra rồi chớp, tiền xòe quạt, kim đồng hồ chạy, cúp bật, tên lửa bay vào có lửa phụt, tim đập, loa phát sóng. Có lấp lánh nhỏ và tiếng "vút + pop" lúc vật vào.

- Gắn vật vào kiểu: thêm `"v": [["ten-vat", x, y, co, lop]]` trong `kieu.json`. `x`, `y` là tâm vật theo phần của khối chữ (0–1, ra ngoài được), `co` là cạnh vật theo phần chiều cao khối chữ, `lop` 0 = sau chữ, 1 = trước chữ. Khối tự nới để cả cụm vẫn nằm trọn trong khung.
- Vật không được đè lên nét chữ chính: soi `--bang` sau mỗi lần đổi vị trí.
- Vật mới: thêm một mục vào `vat.js` (`q` màu quang, `ve` khung 200×200, `dong` chuyển động). Lặp phải đếm hữu hạn (không `repeat: -1`).
- Tin buồn: không dùng vật trang trí.

- Khoảng cách dòng **tự tính theo mực thật** của từng chữ, nên thay chữ gì cũng không mất dấu tiếng Việt. Đừng chỉnh tay cho chữ đè lên nhau.
- **Cảnh có người: không để chữ giữa khung.** Dùng `--dat tren-trai` (hoặc `duoi`, `phai`…), `--rong 0.4`, rồi thử `--png --nen khung.jpg` trên khung hình thật. Mẫu thử đầu tiên để giữa khung đã che mặt người nói và tượng Bác.
- Chữ nằm trên cảnh sáng: kiểu có mặt màu đậm (`vang`, `xanh`, `cam`) hoặc có băng nền dễ đọc hơn chữ ký trắng.
- Thêm kiểu: một dòng trong `assets/bo-chu/kieu.json` (cách ghi ở `_ghi_chu`), rồi chạy `--bang` và **soi từng dấu**.
- Tin buồn: chỉ `tam-diem`, `ten-du-an` đổi lời; tránh quang màu và chữ ký bay.

## Banner truyền hình 17 loại (`scripts/banner_dai.py`)

Tấm kim loại vát, mép hắt sáng, vân chéo, đổ bóng; vào theo lớp, vệt sáng quét lặp mỗi 4 giây, ra gọn; có tiếng động. Xem cả bộ: `assets/banner-dai/bang.jpg`.

```bash
python banner_dai.py --ds
python banner_dai.py phong-su --chu "PHÓNG SỰ|Ông Nguyễn Văn Mẫu|Trưởng ấp Bình Thủy"
python banner_dai.py diem-tin --chu "ĐIỂM TIN TRONG TUẦN|Xã An Thạnh Thủy|sach@Tin một|bong@Tin hai" --giay 8
python banner_dai.py tin-xa --chu "TIN TỨC|TÊN TIN" --mau navy --anh-nhan canh1.jpg,canh2.jpg
python banner_dai.py thoi-su --png --nen khung.jpg        # đặt thử lên khung hình thật: soi che mặt trước khi dựng
```

| Loại | Dùng khi |
|---|---|
| `phong-su` | Tên người trong phóng sự, ký sự (tấm đồng) |
| `thoi-su`, `muc-tin` | Tên tin; `muc-tin` có số thứ tự |
| `phat-bieu`, `hai-khach` | Một hoặc hai người nói |
| `tin-nong` | Tin khẩn, có dòng chữ chạy; để 10 giây trở lên thì chữ chạy mới kịp đọc |
| `diem-tin`, `sap-toi` | Danh sách đầu bản tin (đầy khung), tin tiếp theo (cột phải) |
| `so-lieu`, `trich-dan` | Con số có nguồn, câu nói có tên người |
| `dia-diem`, `goc-man` | Góc trên: nơi chốn, nhãn kênh |
| `van-hoa`, `nong-thon` | Lễ hội (đỏ son viền vàng), nông nghiệp (xanh lá) |
| `tin-xa`, `thuc-hien` | Tên tin kiểu đài xã, người thực hiện cuối tin: thanh vát viền trắng dày, ô trái cao bằng thanh. Không có ảnh thì ô ghi nhãn (TIN TỨC) có vòng sáng chạy quanh; có `--anh-nhan` (1–6 ảnh) thì ô là ảnh trôi + phóng liên tục suốt banner, nhiều ảnh mờ chéo nhau. `--mau navy` (mặc định), `do`, `la` |
| `ket-thoi-su` | Kết bản tin đầy khung: địa cầu chấm xoay, vành quỹ đạo, sọc chéo |

- Banner nằm trong vùng an toàn 5%. Vẫn phải thử `--png --nen` trên khung hình thật: banner dưới che mất bụng thì được, **che mặt thì đổi loại hoặc đổi cảnh**.
- Cả bản tin chỉ dùng 2–3 loại cho thống nhất. Người nói cùng phóng sự thì cùng một loại.
- Chữ dài tự thu nhỏ cho vừa tấm; khổ dọc (`--doc`) tự xếp lại và phóng to, không thu nhỏ cả khung ngang; tên tin nên dưới 45 ký tự để còn đọc được trên điện thoại.
- `so-lieu`, `trich-dan` phải có nguồn thật; chữ mẫu trong `mau.json` là giả.

## Bài học lúc làm (22/12/2026: học 2 bản tin đài xã)

- Học **bố cục và chuyển động** của đài khác, đổi màu theo kênh mình (navy ATT NEWS), không giữ màu của họ.
- Ô ảnh trong banner: dùng cảnh của kênh mình, **không dùng ảnh MC**; ảnh phải chạy suốt lúc banner hiện, không đứng yên.
- Hai kiểu ô (nhãn chữ / ảnh) phải cùng cỡ để thanh tên tin thẳng hàng giữa các tin. Xem mẫu trên nền trơn trước, rồi mới đặt lên khung thật.
- Kênh có banner riêng (Remotion `do-hoa/src/mau/BannerPhongSu.tsx` trong att-news) thì sửa đúng cái đó, không làm bản sao.

## Bài học lúc làm (16/12/2026)

- Dấu chỗ chèn font nằm trong ghi chú đầu file: thay thế trúng ghi chú, **mọi kiểu ra cùng một font mặc định mà không báo lỗi**. Giờ có bài kiểm chặn.
- Cho chữ ký đè lên chữ in theo khoảng cách cố định thì mất mũ và dấu của chữ in hoa (QUÊ, CẦU, NĂM). Phải đo mực thật (`actualBoundingBoxAscent`) rồi mới xếp dòng.
- Chữ chuyển màu: bộ kiểm không đọc được màu chuyển nên đo ra chữ đen, báo lỗi hàng loạt. Khai `color` bằng màu giữa của dải thì phép đo đúng, và lòi ra 2 lỗi thật (chữ trắng trên băng cam, chữ vàng nhạt trên nền xanh ngọc). **Đừng tắt phép kiểm khi nó báo quá nhiều; sửa cho nó đo đúng.**

Học **thể loại** từ các gói chữ và đài truyền hình, không chép mẫu có phí; chữ mẫu là của mình. Font: `assets/bo-chu/fonts/NGUON.md`.
