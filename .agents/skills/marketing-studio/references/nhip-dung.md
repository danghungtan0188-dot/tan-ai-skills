# Nhịp dựng, chuyển động, âm thanh

Gộp luật từ tài liệu công khai AgentKit (ak-motion-video, ak-filmmaking, ak-motion-design — phần sau phỏng theo
LottieFiles/motion-design-skill, MIT), đo đạc 86 video marketing của repo (`motion-graphics-tan/references/ky-thuat.md`)
và video mẫu Mibi. Khi các nguồn khác nhau, theo dòng "Áp dụng".

## Nhịp

| Luật | Áp dụng |
|---|---|
| Lời hứa / câu hỏi chính | trong **3 s đầu**, có ngay khung 0 (khung 0 là ảnh thu nhỏ trên mạng xã hội) |
| Số cảnh theo độ dài | 15 s: 4–5 · 30 s: 6–8 · 60 s: 10–12 · 2,5 phút: 14–16 |
| Thay đổi nhìn thấy | mỗi **3–5 s** có gì đó đổi (chữ mới, vật mới, máy trượt); không giữ một khung quá **8 s** |
| Kiểu máy quay | hai cảnh liền nhau **không lặp** cùng một kiểu (đẩy vào, trượt ngang, xoay, cắt thẳng) |
| Cắt | cắt cảnh **trúng phách nhạc**; chữ/vật hiện **trúng từ** trong lời đọc. Dò phách: `mk_nhip.py` |
| Chuyển cảnh | ~2/3 cắt thẳng; chuyển mềm < 0,4 s; video kiểu Mibi gần như **liền một mạch** (vật thể biến hình sang cảnh sau) |
| Giữ chữ | ≥ 0,5 s + 0,3 s mỗi từ; chữ cuối ≥ 2 s (HyperFrames `check` báo `line_unread`) |
| Nhanh hơn ≠ nhiều xem hơn | nội dung quyết định (10 video nhiều xem nhất: 1,8 s/cảnh, bằng nhóm còn lại) |

## Tính cách chuyển động (chọn 1, ghi vào thuong-hieu.md)

| Tính cách | Thời lượng | Đường cong | Vượt đà | Hợp |
|---|---|---|---|---|
| Vui tươi | 150–300 ms | ease-out-back (`back.out(1.7)`) | 10–20% | đồ ăn, trẻ em, app tiêu dùng |
| Sang trọng | 350–600 ms | cubic-bezier(0.4,0,0.2,1) (`power2.inOut`) | 0 | mỹ phẩm, bất động sản, quà |
| Doanh nghiệp | 200–400 ms | cubic-bezier(0.2,0,0,1) (`expo.out`) | 0–3% | dịch vụ, ngân hàng, công |
| Sôi động | 100–250 ms | ease-out-expo | 15–30% | khuyến mãi, thể thao |

Một đường cong chữ ký cho ~80% chuyển động, 3 mức thời lượng, một kiểu vào cảnh — giữ nguyên mọi video của thương hiệu.

## Âm thanh

- Nhạc dưới giọng **4–6 dB** lúc nghỉ, hạ thêm ~7 dB dưới lời (bài học ATT: −10 dB là "nhạc nền đâu"); hạ thành một khối, không phập phồng.
- Mạng xã hội **−14 LUFS**, đỉnh ≤ −1 dBTP; đài truyền hình −23 LUFS. Loudnorm **2 lượt linear** (hook `guard_video` chặn 1 lượt).
- Tiếng động: "vút" chỉ ở chỗ đổi phần hoặc khi hiện số; một "bùm" cho khoảnh khắc chính.
- Giọng VieNeu: viết số thành chữ trong file đọc; phụ đề giữ số. Gửi 10–20 s nghe thử trước khi đọc cả bài.
- Nhạc: chỉ dùng bài có giấy phép (Incompetech CC BY trong `D:\NhacNen`, tự soạn bằng `att-news-graphics/tools/sfx`); ghi công.

## Dựng bằng HyperFrames (không có footage)

Theo skill `hyperframes`: `check` trước `render`, `snapshot` soi khung, render `--workers 1`.
Clip video đặt ngoài `section` có mốc thời gian (lỗi `video_nested_in_timed_element`); clip AI có logo/watermark thì phóng/cắt khung cho ra ngoài.
Thẻ dựng sẵn: `mk-hoi-dap`, `mk-vat-the-gia`, `mk-ong-han-muc`, `mk-dien-thoai-ui`, `mk-ket-vong` (+ `so-dem-chay`, `bds-*`).
Cảnh cần liền mạch kiểu Mibi (không cắt, vật thể biến hình sang cảnh sau): đọc luật của skill `bang-motion` — "video chứ không phải slide",
mỗi cảnh một câu ngắn + một vật chính, thông tin mới = phản hồi hình ảnh mới trong cùng thế giới, "zoom" là cỡ cảnh (máy tiến tới chủ thể) chứ không phải thở nhẹ.
