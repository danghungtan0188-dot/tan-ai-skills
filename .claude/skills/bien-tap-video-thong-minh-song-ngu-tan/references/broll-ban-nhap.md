# B-roll theo từ khóa và bản nháp B-roll

**B-roll** là cảnh minh họa chiếu lên trong lúc giọng đọc chạy, để người xem *thấy* điều đang nói. Ví dụ: lời đọc nói về kênh rạch nhiễm mặn thì hình là dòng kênh, cống ngăn mặn.

Lệnh `scripts/broll_nhap.py` đọc kịch bản. Mỗi đoạn (cách nhau bằng dòng trống) là một cảnh. Với từng cảnh, lệnh tìm từ khóa trong lời rồi lấy cảnh có nhãn hợp trong kho clip. Kết quả là một **video nháp** và hai file kèm theo:

| File ra | Nội dung |
|---|---|
| `<ra>.mp4` (1280×720) | Cảnh có clip: phát clip toàn khung, góc trên ghi `CẢNH n · nguồn · từ Xs`. Cảnh thiếu: thẻ đỏ **THIẾU B-ROLL** ghi lý do, nhãn cần quay và lời của cảnh. Có giọng thì ghép giọng đúng chỗ. |
| `<ra>.ke-hoach.json` | Mỗi cảnh một dòng: `loai` = `clip` (kèm `nguon`, `tu`, `file`) hoặc `thieu` (kèm `ly_do`, `nhan`). |
| `<ra>.thieu.md` | Bảng các cảnh cần quay thêm, dùng làm danh sách đi quay. |
| `<ra>.storyboard.png` | **Một ảnh lưới để duyệt nhanh:** mỗi ô một cảnh, gồm ảnh giữa clip (hoặc ô THIẾU vạch đỏ ghi nhãn cần quay), số cảnh, số giây, nguồn và 2 dòng lời. Nhìn một lần là duyệt xong, gửi người khác duyệt qua Zalo cũng tiện. `--chi-storyboard` chỉ vẽ ảnh này (dưới 1 giây), không dựng video. |

```bash
S=skills/bien-tap-video-thong-minh-song-ngu-tan/scripts
python $S/broll_nhap.py --kich-ban kich-ban.txt --clip D:/kho --so-nhan nhan.json --ra nhap.mp4 --xem      # chạy khô
python $S/broll_nhap.py --kich-ban kich-ban.txt --clip D:/kho --so-nhan nhan.json --ra nhap.mp4 --chi-storyboard   # chỉ ảnh duyệt
python $S/broll_nhap.py --kich-ban kich-ban.txt --clip D:/kho --so-nhan nhan.json --giong giong/ --ra nhap.mp4
```

## Chuẩn bị

1. **Sổ nhãn kho** `nhan.json`: `{"canh": [{"nguon": "C0387", "tu": 0, "den": 19.2, "co": "toan", "nhan": ["song-nuoc"], "ghi_chu": "..."}]}`.
   - `nguon` là tên file, không ghi đuôi (lệnh tự thử `.mp4`, `.MP4`, `.mov`, `.mkv`).
   - Ghi nhãn **sau khi xem ảnh** contact sheet từ `survey_rushes.py`. Không đoán nhãn từ tên file.
   - Không ghi tên hay mô tả mặt người cụ thể vào `ghi_chu`.
2. **Từ điển từ khóa**: mặc định là `references/broll-tu-khoa.json` (21 nhãn bản tin). Thêm nhãn mới vào đây trước, rồi mới dùng trong sổ nhãn.
3. **Giọng đọc** (nếu có): `giong/doan-01.wav`, `doan-02.wav`… Độ dài cảnh = 0,35 s + giọng + 0,55 s. Chưa có giọng thì lệnh ước tính 0,3 s mỗi từ, và video nháp không có tiếng.
4. **Cảnh chọn tay** (nếu có): `--tu-chon tu-chon.json` dạng `{"3": {"nguon": "C0390", "tu": 5, "den": 14}}`. Lệnh giữ nguyên các cảnh này và không dùng lại chúng cho cảnh khác.

## Luật chọn (tất định)

- **Cách khớp từ khóa:**
  - Từ khóa có dấu khớp đúng dấu: "họp" không khớp "hợp".
  - Từ khóa viết không dấu khớp cả bản bỏ dấu của lời.
  - Chỉ khớp nguyên từ: "kênh" không khớp "kênhh".
- **Thứ tự ưu tiên khi chọn cảnh trong kho:**
  1. Cảnh trùng nhiều nhãn hơn.
  2. Nhãn xuất hiện sớm hơn trong lời.
  3. Tên nguồn, rồi giây bắt đầu.
- **Ràng buộc:**
  - Mỗi cảnh trong kho chỉ dùng một lần.
  - Hai cảnh liền nhau không lấy cùng một file nguồn.
  - Cảnh trong kho phải dài hơn hoặc bằng cảnh cần cộng 0,3 s.

| Lý do thiếu | Làm gì |
|---|---|
| `khong-tu-khoa` | Lời không chứa từ khóa nào. Thêm từ khóa vào từ điển, hoặc chọn tay bằng `--tu-chon`. |
| `khong-co-canh` | Kho chưa có cảnh mang nhãn đó. Cần quay thêm, nhãn cần quay ghi trên thẻ. |
| `ngan` | Cảnh hợp đều ngắn hơn cảnh cần. Quay dài hơn, hoặc tách lời thành 2 cảnh. |
| `het-canh` | Cảnh hợp đã dùng hết, hoặc trùng nguồn với cảnh kề bên. Quay thêm góc khác. |
| `khong-co-file` | Sổ nhãn có cảnh nhưng thư mục clip không có file đó. Chép file vào, hoặc sửa `nguon`. |

## Sau bản nháp

- Xem video nháp cùng người dùng. Mỗi thẻ đỏ là một việc: quay thêm, thêm từ khóa, hoặc chọn tay.
- Khi đủ cảnh, đưa `ke-hoach.json` sang bước ghép thật (`build_edit_plan.py` → `assemble.py`, hoặc máy dựng của kênh). Video nháp chỉ để duyệt, không phát sóng.
- att-news: lệnh `python kenh/may_dung/dung.py <dự án> broll --nhap` dùng lịch cảnh và giọng của dự án kênh.
