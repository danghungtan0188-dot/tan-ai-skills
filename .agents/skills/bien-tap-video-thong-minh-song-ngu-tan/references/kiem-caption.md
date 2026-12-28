# Kiểm caption trước khi đăng

Claude viết caption (`caption.txt`) theo luật đăng bài: một ý chính có thật, không giật tít, không bịa. Ở att-news luật này nằm trong skill `tin-da-nen-tang`. Sau đó **máy kiểm** bằng `scripts/kiem_caption.py` để chặn những lỗi dễ lọt nhất khi AI viết:

```bash
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/kiem_caption.py caption.txt --kich-ban kich-ban.txt [--them nguon.json] [--co-ai]
```

| Mức | Mã | Bắt lỗi gì |
|---|---|---|
| LỖI | `so-khong-co` | Con số trong caption không có trong kịch bản hay tư liệu `--them`. Kịch bản viết số bằng chữ cho giọng đọc vẫn khớp: lệnh đổi số sang chữ bằng **cùng bộ đổi của giọng đọc** (`tan-giong-doc-ban-tin/scripts/normalize_vi.py`), ví dụ 2026 = "hai nghìn không trăm hai mươi sáu", 15% = "mười lăm phần trăm". |
| LỖI | `giat-tit` | "SỐC", "bạn sẽ bất ngờ", "gây bão", "chấn động"… |
| LỖI | `qua-nhieu-hashtag` | Hơn 3 hashtag. |
| LỖI | `tieu-de-dai` / `tieu-de-viet-hoa` | Dòng `Tiêu đề:` dài hơn 70 ký tự, hoặc viết hoa toàn bộ. |
| LỖI | `thieu-nhan-ai` | Video có cảnh hay ảnh AI (`--co-ai`) mà caption không ghi "Hình ảnh minh họa bằng AI". |
| CẢNH BÁO | `ten-khong-co` | Cụm tên riêng (từ 2 chữ viết hoa liền nhau trở lên) không có trong kịch bản. Kiểm lại tên và chức danh, không đoán. |
| CẢNH BÁO | `hoi-cuoi-bai` | Bài kết bằng câu hỏi chỉ để kéo bình luận. |

Có LỖI thì lệnh thoát mã 1 (in `CHUA DAT`). Phải sửa caption rồi chạy lại cho đến khi in `DAT`.

Máy chỉ bắt được lỗi đo được. Sau khi máy báo đạt, người vẫn phải đọc lại ý chính, giọng đài, chức danh, rồi mới đăng. **Không tự đăng.**

Đã thử thật với video hạn mặn (10/12/2026):
- Caption đúng: máy báo `DAT`.
- Caption cài thêm "40% diện tích": máy báo LỖI `so-khong-co`.
- Caption thêm tên "Trần Văn Nam" không có trong kịch bản: máy báo CẢNH BÁO `ten-khong-co`.
- Số 2027 không bị báo, vì kịch bản thật có câu "mùa khô năm 2026 đến năm 2027".

## Nhãn giọng AI

Lời đọc bằng giọng AI (kể cả giọng nhân bản từ người thật) thì thêm `--giong-ai`; thiếu dòng nhãn là LỖI `thieu-nhan-giong`.
Câu chuẩn: **Giọng đọc trong video được tạo bằng AI.**

- **Mô tả bài đăng là chỗ chính.** Nghị định 142/2026, Điều 18 đòi nhãn có trước hoặc ngay lúc người xem tiếp cận; cho phép ghi ở phần mô tả.
- **Thẻ kết** của `khuon.py` tự có dòng này khi có lời đọc. Ô `Nhãn giọng AI` ở trang Chung: để trống = câu chuẩn, `không` = người đọc thật.
- Người đọc thật: ghi thêm `giong.nguoi_that: true` trong phiếu để biên bản giao không nhắc.
