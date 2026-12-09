# Chữ động vào / ra / lặp (24 kiểu)

Một dòng chữ bất kỳ, chọn **kiểu vào + kiểu lặp + kiểu ra** giống mục Animation của chữ trong app dựng video.
Thiết kế riêng, học theo nhóm hiệu ứng thông dụng, không chép hiệu ứng của app nào.
Thư viện chuyển động: `assets/chu-dong/chu-dong.js` (một nguồn cho mẫu HyperFrames và trang xem trước).

## Lệnh

| Việc | Lệnh |
|---|---|
| Liệt kê kiểu | `python scripts/render_chu_dong.py --ds` |
| Trang xem trước 24 kiểu chạy lặp (mở bằng trình duyệt, cần mạng để tải GSAP) | `python scripts/render_chu_dong.py --trang <thư mục>` |
| Chạy khô (in mốc tiếng, không render) | `python scripts/render_chu_dong.py --chu "AN THẠNH THỦY" --vao nay --lap song --ra tan-chu --xem` |
| Xuất `.mov` nền trong suốt có tiếng (ProRes 4444, −20 LUFS) | bỏ `--xem`, thêm `--ra-thu <thư mục>` |

Tùy chọn: `--font` (Anton VN, Oswald VN, Paytone One VN, Bungee VN, Lobster VN, Pacifico VN, Dancing Script VN, Great Vibes VN), `--mau`, `--vien` (`none` = không viền), `--co`, `--giay` (mặc định 3), `--doc` (9:16), `--khong-tieng`.
Chữ tự thu nhỏ cho vừa 86% khung ngang.

## Vào (10)

| Kiểu | Chuyển động | Tiếng | Hợp khi |
|---|---|---|---|
| `mo-dan` | hiện dần | im | trang trọng, tin buồn |
| `truot-len` | từng chữ trượt lên | whoosh | tiêu đề thường dùng |
| `truot-ngang` | cả dòng trượt từ trái | whoosh | lower-third, địa điểm |
| `phong-to` | phóng to, nảy nhẹ | pop | nhãn, từ khóa |
| `dap` | đập từ to xuống, rung | whoosh + impact | con số, tin nóng |
| `nay` | từng chữ rơi nảy | bong bóng | vui, thiếu nhi |
| `go-chu` | gõ từng chữ | tiếng phím | mẹo, cảnh báo, trích dẫn |
| `lat-chu` | từng chữ lật 3D | lật trang | chuyển mục |
| `gian-chu` | chữ giãn rộng rồi khép | whoosh nhẹ | sang trọng, lễ |
| `lo-dien` | từng từ lộ từ dưới lên | whoosh | tít báo, câu nói |

## Ra (8)

`mo-dan-ra` (mờ dần), `truot-xuong` (từng chữ tụt xuống), `bay-len` (từng chữ bay lên), `thu-nho` (thu nhỏ), `xoay-ra` (xoay và thu nhỏ),
`lat-ra` (lật 3D), `tan-chu` (chữ văng tứ phía), `xoa-chu` (xóa ngược như gõ).

## Lặp (6, chạy suốt lúc giữ chữ)

`nhip` (đập nhịp), `lac` (lắc ngang từng đợt), `song` (sóng chạy qua các chữ), `nhap-nhay` (nhấp nháy từng đợt), `dung-dua` (đung đưa), `nay-lap` (nảy tại chỗ). `khong` = đứng yên.
Bản tin: dùng `khong` hoặc `nhip`. `lac`, `nhap-nhay` chỉ dùng cho cảnh báo, không đặt cả video.

## Luật đã kiểm

- **Dấu tiếng Việt:** vùng cắt (`clip-path`) phải chừa chỗ cho dấu nhô trên/dưới dòng. Lỗi đã gặp ngày 09/12: `lo-dien` cắt móc dấu hỏi, "THỦY" thành "THÚY". `tests/test_chu_dong.py` chặn.
- Tách theo ký tự nhưng không ngắt giữa một từ; chữ ngẫu nhiên (`tan-chu`) tất định, render lần nào cũng giống.
- Không tween `filter` (render chậm, nhòe).
