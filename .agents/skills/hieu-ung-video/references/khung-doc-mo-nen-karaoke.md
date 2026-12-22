# Khung dọc bám mặt, mờ nền sau người nói, phụ đề karaoke một lệnh

Ba chức năng CapCut làm bằng công cụ trên máy (YuNet, ffmpeg, faster-whisper). Không gửi gì lên mạng, không trả phí.
Đã chạy thật ngày 22/12/2026 trên 8 giây clip MC (1920x1080, MC đứng lệch trái).

| CapCut | Lệnh | Nặng? |
|---|---|---|
| Auto reframe (16:9 → 9:16) | `scripts/khung_doc.py` | nhẹ: dò mặt 5 lần/giây + 1 lần render |
| Background blur sau người | `scripts/mo_nen.py --kieu elip` (mặc định) | nhẹ |
| Background blur, tách người sát mép | `scripts/mo_nen.py --kieu tach` | **nặng**, tối đa 30 giây |
| Auto captions kiểu karaoke | `bien-tap-video-thong-minh-song-ngu-tan/scripts/phu_de_kieu.py video.mp4 …` | vừa: 24 s nghe cho 8 s clip |

## 1. Khung dọc bám mặt

```powershell
python skills/hieu-ung-video/scripts/khung_doc.py vao.mp4 -o doc.mp4 --khung 9:16 --anh-kiem doc.jpg
python skills/hieu-ung-video/scripts/khung_doc.py vao.mp4 -o doc.mp4 --tu 10 --den 40 --xem   # in kế hoạch, không render
```

- Khung: `9:16` (mặc định), `4:5`, `1:1`. Chiều ngang ra `--rong 1080`.
- Dò mặt YuNet mỗi 0,2 giây. Khung **đứng yên** khi mặt chỉ xê dịch nhỏ (vùng chết 10% bề ngang khung), đi theo khi người
  bước xa, làm mượt 1 giây, không bao giờ vượt mép hình.
- Hai người gần nhau: lấy giữa hai người. Xa nhau: theo mặt to nhất.
- **Đổi cảnh** (đo bằng biểu đồ màu): khung nhảy ngay sang người mới, không trượt ngang qua cú cắt.
- Cảnh **không đủ mặt** (dưới nửa số mẫu có mặt: cảnh toàn, đồ họa, B-roll): không cắt bừa mà để **nền mờ**: hình gốc nằm
  ngang giữa, trên nền chính nó phóng to làm mờ.
- In kế hoạch từng cảnh (`bám mặt` / `nền mờ`) trước khi render. Xem `--anh-kiem` (8 khung) trước khi dùng.

## 2. Mờ nền sau người nói

```powershell
python skills/hieu-ung-video/scripts/mo_nen.py vao.mp4 -o mo.mp4 --anh-kiem mo.jpg           # elip, mờ 18
python skills/hieu-ung-video/scripts/mo_nen.py vao.mp4 -o mo.mp4 --muc 10                     # mờ nhẹ hơn
python skills/hieu-ung-video/scripts/mo_nen.py vao.mp4 -o mo.mp4 --kieu tach --tu 5 --den 13  # tách người thật
```

- **elip**: mặt nạ đầu + thân hình elip quanh từng người (tối đa 3 người), mép mềm, trượt theo người. Ngoài mặt nạ làm mờ.
  Mẫu không có người: giữ nguyên hình, không mờ. Giới hạn: mép người không sát (tay giơ rộng có thể bị mờ một phần, nền sát
  vai còn nét một chút).
- **tach**: `npx hyperframes remove-background` (u2net_human_seg, Apache-2.0) tách người, đặt lên nền mờ. Mép sát.
  Chia khúc 8 giây, nghỉ 15 giây giữa khúc. Lần đầu tải mô hình: hỏi người dùng trước.
- Không dùng cho tư liệu bản tin khi chưa được yêu cầu (làm thay đổi hình gốc).

## 3. Phụ đề karaoke một lệnh

```powershell
$s = "skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phu_de_kieu.py"
python $s video.mp4 ra.ass --kieu karaoke-vang --khung 9:16 --ra-video ra.mp4
python $s video.mp4 ra.ass --kieu karaoke-vang --ra-video ra.mp4 --kich-ban loi-dung.txt   # sửa chữ theo kịch bản
```

- Vào là video/âm thanh → faster-whisper (`small`, CPU 2 luồng, mốc từng chữ) → ghi `ra.loi.json` (dùng lại được, không
  phải nghe lại) → phụ đề kiểu đã chọn → đốt vào chính video đó.
- `--kich-ban`: giữ **mốc** của whisper, thay **chữ** bằng kịch bản đúng (tên riêng, số, dấu); in tỉ lệ khớp. Dưới 60% là
  kịch bản không khớp video: kiểm lại trước khi dùng.
- Thử thật: `base` nghe sai 4 chỗ ("khán chiến", "quay hơn ăn thành thủy", "hào hôm"); `small` chỉ sai "Thanh" thay
  "Thạnh"; thêm `--kich-ban` thì đúng hết (khớp 96%). Vì vậy mặc định là `small`.
- Dùng được với cả 20 kiểu, không chỉ karaoke (`--ds` để xem tên kiểu).

## Nối ba bước cho một clip ngang thành short dọc

```powershell
python skills/hieu-ung-video/scripts/khung_doc.py goc.mp4 -o b1.mp4 --tu 12 --den 42
python skills/hieu-ung-video/scripts/mo_nen.py b1.mp4 -o b2.mp4 --muc 12          # tùy chọn
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phu_de_kieu.py b2.mp4 b3.ass --kieu karaoke-vang --khung 9:16 --ra-video short.mp4
```

Mỗi lần chạy **một** lệnh (máy hay nóng). Soát ảnh kiểm sau từng bước: chữ không che mặt, khung không cắt mất người.
