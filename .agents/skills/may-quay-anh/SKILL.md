---
name: may-quay-anh
description: Máy quay 2.5D cho ảnh tĩnh kiểu Higgsfield, miễn phí, chạy trên máy — tách ảnh thành 3 lớp theo độ sâu (Depth Anything V2 Small trong Docker) rồi dựng chuyển động máy quay điện ảnh, lớp gần trượt nhiều hơn lớp xa nên có chiều sâu như quay thật. 8 kiểu - dolly vào (day-vao), kéo lùi (keo-lui), crash zoom, trượt ngang, bay vòng (orbit), nâng hạ (crane), flycam, rung tay (handheld) - kèm hiệu ứng bụi, tia nắng, sương, hạt sáng; ra mp4 16:9 / 9:16 / 1:1. Dùng khi người dùng muốn "ảnh chuyển động như quay phim", "làm ảnh có chiều sâu", "dolly/crash zoom/bay vòng cho ảnh", "giống Higgsfield", "parallax 2.5D", hoặc biến ảnh tư liệu thành cảnh động cho bản tin, tuyên truyền, quảng cáo. Không dùng để tạo video AI mới có người cử động (cần dịch vụ trả phí — viet-prompt-video-ai), cắt ghép footage (video-use), hay Ken Burns phẳng đơn giản trong HyperFrames.
---

# Máy quay ảnh 2.5D

Một ảnh thật → mô hình đoán **độ sâu** → 3 lớp **nền / giữa / trước** (vá chỗ trống sau lớp trước) → HyperFrames dựng
chuyển động máy quay, mỗi lớp một hệ số (nền 0,25 · giữa 0,6 · trước 1,0; bay vòng thì nền đi ngược chiều).
Không phải AI tạo video: người, cây trong ảnh không cử động — chỉ máy quay di chuyển. Máy yếu (card tích hợp) vẫn chạy.

## Lệnh

| Việc | Lệnh |
|---|---|
| Xem thử cả 8 kiểu trên một ảnh (chụp khung, không render) | `python skills/may-quay-anh/scripts/mq_bang.py anh.jpg` → `anh-bang-may-quay.jpg` |
| Render một kiểu | `python skills/may-quay-anh/scripts/mq_dung.py anh.jpg --kieu crash-zoom --giay 4 [--fx bui,nang] [--khung 9:16]` |
| Chạy thử, không ghi gì | thêm `--xem` |

Kết quả tách lớp giữ ở `<ảnh>.mq/lop/` — đổi kiểu máy quay không phải tách lại. Lần đầu: build Docker `att-depth:1`
(~720 MB) và tải mô hình ~100 MB vào cache HuggingFace (đã được người dùng duyệt 02/12/2026).

## 8 kiểu máy quay

| Kiểu | Như | Hợp khi |
|---|---|---|
| `day-vao` | Dolly in | Mở cảnh, dẫn mắt vào chủ thể |
| `keo-lui` | Pull out | Kết đoạn, lộ toàn cảnh |
| `crash-zoom` | Crash zoom + mờ chuyển động + chớp | Nhấn mạnh, chuyển phần, tin nóng — **1–2 lần mỗi video** |
| `truot-ngang` | Truck | Giới thiệu địa điểm, dãy nhà, cánh đồng |
| `bay-vong` | Orbit | Chủ thể nổi bật ở giữa (công trình, tượng, bảng) |
| `nang-ha` | Crane | Lộ không gian từ dưới lên |
| `flycam` | Tiến + nâng | Cảnh rộng ngoài trời thay flycam thật |
| `rung-tay` | Handheld | Không khí hiện trường, phóng sự |

Hiệu ứng `--fx`: `bui` (bụi bay), `nang` (tia nắng xoay chậm), `suong` (sương trôi), `hat-sang` (bokeh). Mọi chuyển động tất định.

## Luật

- Chạy nặng: tách lớp trong Docker `--cpus 2`; HyperFrames `--workers 1 --no-browser-gpu`; một việc nặng một lúc.
- **Giới hạn đã biết**: mép vật gần (bảng, cột) có thể lộ vệt vá nhòe khi trượt mạnh — giữ cảnh ≤ 6 s, chọn kiểu ít trượt ngang
  (`day-vao`, `keo-lui`, `nang-ha`) cho ảnh có vật gần to; soi bảng xem thử trước khi render.
- Ảnh người thật cận mặt: tách lớp có thể cắt sát tóc — kiểm khung trước khi dùng.
- Ảnh tư liệu của người khác: vẫn cần quyền dùng ảnh và nhãn nguồn như video thường.
- Ghép vào phim: mp4 ra là clip thường — đưa vào HyperFrames/ffmpeg như footage; cảnh chuyển phần dùng luật `bang-motion`.
