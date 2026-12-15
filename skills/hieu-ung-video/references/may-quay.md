# Máy quay ảo và tua nhanh/chậm mượt (clip thật)

Lệnh `scripts/may_quay.py`: đưa máy tới một người, lia, nâng, đẩy, lùi và đổi tốc độ **ngay trong một cảnh**, bằng ffmpeg, không cài thêm gì.
Ảnh tĩnh cần chiều sâu thì dùng skill `may-quay-anh`; vào/ra cảnh dùng [chuyen-dong-clip.md](chuyen-dong-clip.md).

```bash
python skills/hieu-ung-video/scripts/may_quay.py --ds                                                  # liệt kê kiểu
python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 --soi soi.jpg                                 # LÀM TRƯỚC: đoạn mềm nét, chỗ hai cảnh chồng
python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 --luoi luoi.jpg --giay 3                      # khung có lưới % để chọn tâm
python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --kieu toi-dich --tam 50,40 --moc 3    # đưa máy tới người đó ở giây 3
python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --nhip nhanh-cham --moc 3 --muot mci   # nhanh, chậm lại ở giây 3
python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --toc "0:2.4 2.2:2.4 3.4:0.5 5:0.5 6:1.3" --quay "2.4:1@50,50 4.2:1.35@45,45" --xem
```

- **Soi trước, nhấn sau** (bài học 16/12): clip AI hay có đoạn tự mất nét và chỗ chuyển mờ giữa hai cảnh. Phóng hoặc quay chậm đúng chỗ đó thì lỗi lộ to. `--soi` báo đoạn mềm nét; bảng khung có ghi giây để nhìn chỗ chồng cảnh.
- Phóng quá nét gốc thì lệnh tự tăng nét nhẹ (`--net 0` để tắt).
- Mọi mốc là giây của **clip gốc**; tua xong máy quay tự dời theo. `--xem` chạy khô.
- Khung cắt tính lẻ pixel nên phóng chậm không giật (`zoompan` làm tròn pixel nên giật). Tâm sát mép thì máy tự lùi vào, không lộ ngoài hình.
- Phóng tối đa khoảng **1,5 lần** so với nét gốc. Clip 720p xuất 1080p thì chỉ nên 1,0–1,2 lần: lệnh có nhắc.
- Đổi tốc độ thì **bỏ tiếng gốc** (có lời đọc và nhạc thay); cần giữ thì `--giu-tieng`.
- Quay chậm dưới 0,6 lần: thêm `--muot mci` (nặng máy: clip 10 giây mất khoảng 80 giây với 2 luồng). Người đi qua nhau nhanh có thể nhòe viền, phải soi khung.

## Chọn máy quay theo mục đích

| Muốn người xem | Dùng | Thông số gợi ý |
|---|---|---|
| Tập trung vào người nói, câu quan trọng | `day-cham` | 1 → 1,12 suốt câu |
| Nhìn đúng một người giữa đám đông | `toi-dich` | `--tam` lấy từ `--luoi`, `--moc` đúng lúc nhắc tên |
| Thấy quy mô, toàn cảnh | `keo-lui` | cuối đoạn, giữ toàn cảnh 1 giây |
| Thấy dãy người, hàng ghế, cánh đồng | `lia-phai`, `lia-trai` | cùng hướng người đang đi |
| Thấy băng rôn, tòa nhà, cột cờ | `nang-len` | dừng ở chỗ có chữ để kịp đọc |
| Giật mình, cười | `dap` | chỉ mạng xã hội, 1–2 lần mỗi video |
| Giữ khoảnh khắc (giơ tay, trao quà, cắt băng) | `--nhip nhanh-cham` | `--moc` đúng khoảnh khắc |
| Lướt qua việc lặp lại, đường dài | `--nhip tua-giua` | nhanh 4 lần, hai đầu bình thường |
| Sang cảnh khác | `--nhip cham-nhanh` | rồi cắt sang cảnh cũng đang chuyển động |

## Chọn theo loại video

| Loại | Nên | Tránh |
|---|---|---|
| Bản tin, phóng sự | đứng yên, `day-cham`, `keo-lui`, lia nhẹ | `dap`, tua trên người đang phát biểu |
| Tuyên truyền, lễ trang trọng | `day-cham`, `nang-len`, `toi-dich`, quay chậm 1 khoảnh khắc | `dap`, tua nhanh lúc chào cờ, mặc niệm |
| Tin buồn | đứng yên, `keo-lui` rất chậm | mọi kiểu tua |
| Sự kiện, văn nghệ, thể thao | `nhanh-cham`, `tua-giua`, `toi-dich` | hơn 2 lần quay chậm mỗi phút |
| Mạng xã hội 9:16 | `dap` đúng chữ nhấn, `cham-nhanh` | phóng liên tục làm mệt mắt |

## Luật

1. Mỗi cảnh **một** chuyển động chính. Cảnh gốc đã có máy chạy thì không cộng thêm máy quay mạnh ngược hướng.
2. Chuyển động phải cho thấy thêm điều gì; nếu không thì để đứng yên.
3. Biết trước máy **dừng ở đâu**, và giữ chỗ dừng ít nhất 0,7 giây.
4. Hai cảnh liền nhau không dùng cùng một kiểu.
5. Tua nhanh, quay chậm không được làm sai lệch sự việc: không tua lời phát biểu, không làm chậm để người ta trông khác đi.

Kiểm: `tests/test_may_quay.py` đo tâm thật, độ đều khi phóng chậm, giây gốc sau khi tua, độ dài tiếng.
Bảng chọn viết lại theo ý của `cinematic-skills` (AustinZ21, MIT); ý phóng đúng chữ nhấn từ `add-zooms` (louisedesadeleer, MIT); ý cắt lẻ pixel từ `glide-ffmpeg` (Loomos-hub, MIT). Không chép mã.
