# Chuyển động clip vào / ra / combo (12 kiểu)

Giống mục Animation của clip trong app dựng video: clip **vào** có chuyển động, **ra** có chuyển động, hoặc **combo** chạy suốt clip.
Lệnh: `scripts/chuyen_dong_clip.py` (ffmpeg, `-threads 2`, x264 `faster`, giữ nguyên tiếng, không ghi đè file gốc). Vào, ra, combo dùng chung được trong một lệnh.

```bash
python skills/hieu-ung-video/scripts/chuyen_dong_clip.py --ds                                         # liệt kê
python skills/hieu-ung-video/scripts/chuyen_dong_clip.py goc.mp4 ra.mp4 --vao zoom-vao --combo ken-burns --xem   # chạy khô
python skills/hieu-ung-video/scripts/chuyen_dong_clip.py goc.mp4 ra.mp4 --vao xoay-vao --ra-kieu mo-den-ra --dai 0.5
python skills/hieu-ung-video/scripts/chuyen_dong_clip.py --bang bang.jpg --nguon clip.mp4             # ảnh xem trước 12 kiểu
```

| Nhóm | Kiểu | Chuyển động | Hợp khi |
|---|---|---|---|
| Vào | `mo-den` | hiện dần từ đen | mở đầu, tin buồn |
| Vào | `zoom-vao` | phóng 1,25 lùi về 1 (đập vào) | cảnh nhấn, đầu đoạn mới |
| Vào | `truot-trai` | trượt vào từ phải | chuỗi cảnh liệt kê |
| Vào | `truot-len` | trượt lên từ dưới | mạng xã hội, nhịp nhanh |
| Vào | `xoay-vao` | xoay −8° về 0 kèm phóng | quảng cáo, giải trí |
| Vào | `nay-vao` | phóng 1,18 rồi nảy về 1 | tin vui, thiếu nhi |
| Ra | `mo-den-ra` | tối dần về đen | kết đoạn |
| Ra | `zoom-ra` | phóng to 1 → 1,3 | trước cú cắt mạnh |
| Ra | `truot-ra-trai` | trượt ra bên trái | chuỗi cảnh liệt kê |
| Ra | `xoay-ra` | xoay 0 → 8° kèm phóng | quảng cáo, giải trí |
| Combo | `ken-burns` | phóng rất chậm 1 → 1,12 suốt clip | cảnh tĩnh, flycam, ảnh |
| Combo | `rung-tay` | rung nhẹ như cầm tay | không khí hiện trường |

**Luật:** bản tin, phóng sự chỉ dùng `mo-den`, `mo-den-ra`, `zoom-vao`, `ken-burns`. Kiểu xoay, nảy, trượt để cho video mạng xã hội.
`--dai` (mặc định 0,6 s) là độ dài đoạn vào/ra; clip phải dài hơn tổng đoạn vào + ra.
Xoay: xoay khung **đã phóng** rồi mới cắt giữa, nếu không sẽ lộ góc đen (lỗi đã gặp 09/12, test `test_xoay_khong_lo_goc_den` chặn).
