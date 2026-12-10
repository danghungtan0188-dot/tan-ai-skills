# Vẽ tay từ ảnh (kiểu bảng trắng)

Một ảnh minh họa → video có cây bút vẽ nét mực trước, tô màu sau. Ảnh được vẽ theo từng vùng, mỗi vùng đúng lúc lời đọc nhắc tới. Vùng chưa tới lượt vẫn để trống.
Lệnh: `skills/hieu-ung-video/scripts/ve_tay.py` (numpy, OpenCV, ffmpeg; không cần trình duyệt, chạy nhẹ).

**Hợp với:** tranh vẽ nét rõ (minh họa phẳng, sơ đồ, ảnh AI kiểu vẽ tay, bảng chữ). **Không hợp với:** ảnh chụp thật. Ảnh chụp có rất nhiều "nét" nên ra rối; dùng `may-quay-anh` hoặc Ken Burns cho loại ảnh đó.

## Các bước

```powershell
python ve_tay.py tranh.png --so-do so-do.png                          # ảnh có lưới tọa độ để ghi vung.json
python ve_tay.py tranh.png --vung vung.json --ra ra.mp4 --xem         # in kế hoạch, không ghi gì
python ve_tay.py tranh.png --vung vung.json --ra ra.mp4 --chup 4.0    # chụp một khung để soi
python ve_tay.py tranh.png --vung vung.json --ra ra.mp4 --giong loi.wav --khung 9:16
python ve_tay.py tranh.png --ra ra.mp4 --giay 6                       # không có vung.json: vẽ cả ảnh trong 5 s
```

`vung.json`: tọa độ tính theo pixel của ảnh gốc; thời gian tính bằng giây từ đầu video. Lấy thời gian từ giọng đọc thật, tức lúc câu nhắc tới vật đó.

```json
{"vung": [
  {"ten": "ngôi nhà", "x": 140, "y": 240, "w": 520, "h": 560, "bat_dau": 0.3, "dai": 3.0},
  {"ten": "ruộng lúa", "x": 760, "y": 600, "w": 300, "h": 200, "bat_dau": 3.5, "dai": 2.0,
   "che": [[900, 600, 60, 60]]}]}
```

## Cách máy vẽ

| Bước | Làm gì |
|---|---|
| Đặt ảnh | Vừa khung 16:9, 9:16, 1:1 hoặc `RỘNGxCAO`, giữ tỉ lệ. Phần lề tô màu giấy, lấy theo màu bốn góc ảnh |
| Nét mực | Điểm tối cục bộ (adaptiveThreshold 15/10) là nét. Ô 10 px có mực được nối thành đường bút: nhóm lớn vẽ trước; trong nhóm, bút đi sang ô kề còn nhiều ô chưa vẽ nhất và ít đổi hướng nhất; hết ô kề thì nhấc bút sang ô gần nhất |
| Tô màu | Mép màu gợn sóng quét từ trên xuống, bút chạy qua lại theo mép |
| Chia thời gian | 2/3 vẽ nét, 1/3 tô màu. Vùng không có nét thì chỉ tô màu |
| Mặt nạ | Mỗi điểm ảnh thuộc vùng **đầu tiên** phủ nó. Một vùng trừ đi các vùng sau nó và các ô `che` của chính nó, nên vật chưa tới lượt không bị vẽ trước |
| Kết | Giữ ảnh đầy đủ ít nhất 0,8 s. Có `--giong` thì video dài ít nhất bằng giọng đọc |
| Bút | Cây bút dạ tự vẽ bằng hình khối, nghiêng 35°, dài 26 % chiều cao khung, có bóng. Không dùng ảnh bàn tay của người khác |

## Luật

- Mỗi vùng nên dài 1,5–4 s và khớp câu đọc. Các vùng không được chồng thời gian; lệnh sẽ báo vùng nào bắt đầu trước khi vùng trước vẽ xong.
- `--xem` cảnh báo khi có phần hình (không tính nền giấy) không thuộc vùng nào. Phần đó chỉ hiện đột ngột ở khung cuối, nên thêm vùng cho nó.
- Lỗi đầu vào (vùng ngoài ảnh, `dai` ≤ 0, thời gian chồng nhau, `--khung` sai) làm lệnh dừng với exit 2.
- Chữ đậm sẽ được vẽ viền trước rồi tô kín, trông như phác thảo rồi tô. Muốn nét liền thì dùng chữ nét mảnh trong tranh.
- Ảnh tạo bằng AI phải gắn nhãn "Hình ảnh minh họa bằng AI" (xem `kiem_caption.py --co-ai`).
- Đã đo trên máy này: ảnh 1600×900, khung 1920×1080, video 11,4 s, 30 khung/giây, dựng mất khoảng 14 s.

Nguồn ý tưởng: [Cuongyd196/whiteboard-video](https://github.com/Cuongyd196/whiteboard-video) (MIT), phát triển từ [geeklee/srt-whiteboard-animation](https://github.com/geeklee/srt-whiteboard-animation) (MIT). Mã ở đây viết lại, không chép mã gốc. Những chỗ làm khác bản gốc:
- giữ đúng tỉ lệ ảnh (bản gốc ép cạnh dài 1080 và làm méo nhẹ);
- bút tỉ lệ theo khung;
- chỉ mã hóa video một lần qua ống ffmpeg;
- mặt nạ trừ cả vùng trước.
