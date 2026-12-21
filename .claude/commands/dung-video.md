---
description: Một cửa vào bán tự động — đưa tư liệu + vài gợi ý bằng lời, repo tự hiểu, lập kế hoạch, dừng ở 2 cổng duyệt, tự dựng, tự kiểm, tự sửa, rồi rút kinh nghiệm
argument-hint: <thư mục/file tư liệu> "<gợi ý: loại video, độ dài, phong cách, phải có, không được làm>"
---

Đầu vào: **$ARGUMENTS**

Vòng khép kín ở [docs/harness-video.md](docs/harness-video.md) mục 1. Đọc [rules/video.md](rules/video.md) trước.
Lệnh này **không tự dựng**: nó hiểu yêu cầu, chọn cửa vào đang có, giữ hai cổng duyệt, rồi giao việc dựng
cho cửa vào đó. Thư mục làm việc: `<thư mục tư liệu>/edit/` (cạnh tư liệu, không để trong repo).

## 1. Hiểu yêu cầu → `edit/brief.json`

Viết bản yêu cầu theo `VideoBrief` trong `data-contracts/video.schema.json`. Dùng **đúng khuôn này** —
đúng tên trường, không thêm trường khác (thông tin từng clip để dành cho bước phân tích):

```json
{
  "source": "<đường dẫn thư mục/file tư liệu, dạng chuỗi>",
  "request": "<nguyên văn gợi ý>",
  "video_type": "ban_tin | su_kien | tai_lieu | mang_xa_hoi | san_pham | thuyet_minh | tu_do",
  "route": "dung-tu-kho | video-news | edit-video | tan_studio",
  "target_duration": 60,
  "aspect_ratio": "16:9 | 9:16 | 1:1 | null",
  "platform": "facebook | tiktok | youtube | zalo | reels | shorts | khac | null",
  "style": "att-news | null",
  "must_have": [],
  "must_avoid": [],
  "unknowns": [],
  "cut_authorized": false,
  "gate_plan": "cho",
  "gate_final": "chua_toi"
}
```

- `request` = **nguyên văn** gợi ý, không tóm tắt.
- Chỉ điền thông số người dùng đã nói hoặc suy ra chắc chắn từ tư liệu. Không rõ → để `null` và ghi vào `unknowns`.
  **Độ dài** chưa có → luôn vào `unknowns`.
- `style`: loại `ban_tin` mà người dùng không nói khác → `att-news`
  ([phong-cach-att-news.md](skills/bien-tap-video-thong-minh-song-ngu-tan/references/phong-cach-att-news.md)).
- `cut_authorized` = `true` chỉ khi gợi ý nói rõ được cắt / rút ngắn.
- `gate_plan` = `"cho"`, `gate_final` = `"chua_toi"`.

**Bắt buộc** kiểm bản yêu cầu (script nằm trong repo `tan-ai-skills`). Chưa in `brief OK` thì sửa theo
thông báo rồi chạy lại — **không sang bước 2**:

```bash
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/kiem_brief.py" <thư mục tư liệu>/edit/brief.json
```

## 2. Chọn cửa vào (`route`) — tự chọn, nói đã chọn gì

| Tư liệu | `route` | Làm theo |
|---|---|---|
| Thư mục nhiều clip thô | `dung-tu-kho` | `.claude/commands/dung-tu-kho.md` |
| 1 video + bản tin / sự kiện / hội nghị | `video-news` | `.claude/commands/video-news.md` |
| Kịch bản `.txt` / `.docx` (có hoặc không kèm ảnh/clip) | `tan_studio` | `tan_studio/README.md` → `python -m tan_studio chay <du-an.json>` |
| 1 video, yêu cầu khác | `edit-video` | `.claude/commands/edit-video.md` |

## 3. Phân tích + kế hoạch

Chạy phần **phân tích và lập kế hoạch** của cửa vào đã chọn (tới trước bước ghép/render của nó).
Kế hoạch phải thoả `must_have` / `must_avoid` trong `brief.json`; mục nào không làm được thì nói rõ.

**Mặc định tắt**, chỉ bật khi gợi ý nói rõ hoặc nằm trong `must_have`: nhạc, tiếng động, lọc màu, chuyển cảnh,
chuyển động máy, đổi khung hình. Câu chung như "làm cho hay / sinh động" không tính là đã yêu cầu các thứ này.

Có thẻ đồ hoạ → chọn theo câu nói bằng
[canh-theo-muc-dich.md](skills/motion-graphics-tan/references/canh-theo-muc-dich.md), chỉ đọc đúng một file phong cách đã chọn.

Video người nói → lấy nhịp từ
[nhip-dung-nguoi-noi.md](skills/video-marketing/references/nhip-dung-nguoi-noi.md), các mục trong đó cũng mặc định tắt.
Video tạo bằng AI → viết prompt theo skill `viet-prompt-video-ai`; bước tạo video là dịch vụ trả phí, phải hỏi trước.

## ■ CỔNG DUYỆT 1 — dừng ở đây

Đưa người dùng **Thẻ cài đặt** đọc trong vài giây, không để trong khối code. Mỗi mục ghi nguồn:
_(yêu cầu)_ = người dùng đã nói, _(từ tư liệu)_ = đo được từ file, _(đề xuất)_ = AI chọn:

```markdown
### 🎬 <tên video> · cài đặt cần duyệt

<một câu nói sẽ làm gì>

**⚠️ Cần anh quyết** (bỏ mục này nếu `unknowns` rỗng)
- <mọi `unknowns`, gom vào một câu hỏi, có lựa chọn A / B>

- 🎯 **Mục tiêu:** loại video, cửa vào, độ dài _(…)_
- 🎞️ **Tư liệu:** file, thời lượng _(từ tư liệu)_
- ✂️ **Cắt:** giữ nguyên hoặc đoạn được cắt _(…)_
- 💬 **Phụ đề:** có/không, kiểu, vị trí không che mặt _(…)_
- 🔊 **Âm thanh:** chuẩn âm lượng; nhạc, tiếng động tắt _(…)_
- ✨ **Đồ hoạ:** từng thẻ kèm câu nói và giây xuất hiện _(…)_
- 🎨 **Hình:** giữ nguyên màu gốc _(…)_
- 📐 **Khung:** tỉ lệ, kích thước, FPS _(…)_
- 📁 **Giao:** đường dẫn file ra _(…)_
```

Rồi **dừng lượt**: chưa ghép, chưa render.

Chỉ đi thẳng qua cổng 1 khi gợi ý nói rõ "tự động luôn / không cần duyệt" **và** `unknowns` rỗng.
Người dùng đồng ý → `gate_plan: "dong_y"`. Sửa → cập nhật `brief.json`, quay lại bước 3.

## ■ KHUNG MẪU — duyệt phong cách bằng 3 ảnh trước khi dựng hết

Video có **đồ hoạ, chữ, banner, phụ đề kiểu, màu mới** → trước khi dựng, làm **3 ảnh tĩnh** ở đúng khung, đúng
tư liệu thật: **mở đầu**, **nội dung chính** (cảnh có nhiều chữ/đồ hoạ nhất), **kết**. Mỗi ảnh thể hiện đúng
màu, phông, bố cục chữ, vị trí logo/banner, vùng an toàn. Chỉ chụp **một khung** mỗi cảnh (không render video),
gộp thành một ảnh `edit/khung-mau.jpg` có nhãn dưới mỗi khung.

Kiểm trước khi đưa: chữ không che mặt, không nằm ở vùng nút bấm của ứng dụng (9:16: chừa mép dưới ~20%, mép phải ~12%),
đủ dấu tiếng Việt. Rồi **dừng lượt** để người dùng duyệt. Sửa → sửa đúng khung được góp ý, chụp lại.

Bỏ qua bước này khi: video chỉ cắt ghép giữ nguyên hình (không thêm chữ/đồ hoạ), hoặc gợi ý nói "không cần duyệt".
Gộp chung với cổng 1 trong **một lượt** được nếu chụp khung nhẹ (không render nặng) — đỡ phải dừng hai lần.

## 4. Dựng + kiểm tự động

**Mẫu trước:** render đoạn 8–15 giây khó nhất (có đồ hoạ và phụ đề), tự kiểm, sửa xong mới render cả video.
Chỉ dừng cho người dùng xem mẫu khi gợi ý yêu cầu duyệt mẫu. Video ngắn hơn 20 giây thì bỏ qua bước này.

Có cắt (`cut_authorized: true`) → kiểm điểm cắt trước khi ghép, ghép xong kiểm lại với `--ra`.
Chỉ dời điểm cắt theo gợi ý của script, không tự cắt thêm lời:

```bash
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/kiem_diem_cat.py" <nguồn> <kế hoạch.json> [--ra <video đã cắt>]
```

Có nhạc (người dùng yêu cầu) → tìm nhịp và dời chuyển cảnh, điểm vào của đồ hoạ vào nhịp gần nhất; điểm cắt lời nói
vẫn theo câu nói:

```bash
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/tim_nhip_nhac.py" <nhạc> --bat-dau <giây nhạc vào> --moc edit/moc_chuyen_canh.json
```

Cắt xong → nghe lại bản đã cắt và **đọc cả file lời** (script chỉ nêu cụm nghi lặp, cách nói lặp có chủ ý thì giữ).
Có đồ hoạ hoặc hình chèn → kiểm chỗ lộ chớp hình:

```bash
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/nghe_lai_sau_cat.py" <video đã cắt> --ra edit/nghe_lai.txt
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/kiem_chop_hinh.py" edit/moc.json
```

Làm tiếp các bước còn lại của cửa vào (ghép → màu → đồ hoạ → âm thanh → phụ đề → render) rồi:

```bash
python scripts/video_qa.py <output> --strict --audio
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/kiem_phu_de_ocr.py" <output> <phụ đề.srt>
```

Script OCR thoát mã 3 = `NOT RUN` (máy thiếu Tesseract tiếng Việt), không phải PASS; khi đó soát chữ bằng mắt.

**Xem khung hình** ở các mốc có chữ / đồ hoạ (chữ che mặt, phụ đề ngoài vùng an toàn, hình vỡ): gộp thành một ảnh
nhiều khung, chỉ mở khung to khi nghi có lỗi hoặc script báo FAIL.
FAIL → sửa → render lại → kiểm lại, **tối đa 3 vòng**; vẫn FAIL thì dừng và báo người dùng lỗi gì.

**Soát như người xem lướt khó tính** (sau khi QA PASS, trước cổng 2). Xem ảnh nhiều khung + chạy
`python skills/motion-graphics-tan/scripts/look.py <output>`, rồi ghi `edit/soat-nguoi-xem.md`, **mỗi ý một mốc giây**:

- Giây nào dễ bị lướt đi, vì sao (đứng hình lâu, lời chưa vào việc, cảnh lặp).
- Chữ nào khó đọc trên điện thoại (nhỏ, mảnh, nền rối, hiện quá nhanh — mỗi dòng cần ≥ 1 giây cho 3–4 chữ).
- Âm thanh lệch: lời lệch hình, nhạc át giọng, hụt tiếng.
- Thông điệp chính đã rõ **trước giây thứ 5** chưa.
- Kết có lời kêu gọi rõ chưa — chỉ với video bán hàng / mạng xã hội; bản tin, phim tài liệu thì bỏ dòng này.

Lỗi sửa được thì sửa luôn (tính vào 3 vòng ở trên). Kèm **3 phương án caption** và **3 tiêu đề ảnh bìa**:
chỉ dùng sự thật có trong tư liệu/kịch bản, không câu giật tít, không hứa điều video không có.

## ■ CỔNG DUYỆT 2

Đưa đường dẫn video + kết quả QA + [phiếu thẩm mỹ](evaluations/phieu-tham-my.md) (AI tự xem, không có điểm tổng,
chỉ để người dùng duyệt nhanh hơn) + bảng soát người xem + 3 caption / 3 tiêu đề ảnh bìa. Hỏi: chấp nhận hay góp ý.

**Góp ý theo mốc giây.** Mời người dùng góp ý dạng `giây 0–3: hook chưa mạnh`, `giây 12: chữ hiện nhanh quá`.
Ghi từng ý vào `edit/gop-y.json` (`[{"giay": "0-3", "gop_y": "...", "sua": "..."}]`). Góp ý không có mốc → tự xác định
mốc từ video rồi hỏi lại cho chắc. **Chỉ sửa đúng các đoạn được góp ý, giữ nguyên mọi phần khác** (không tiện tay đổi
màu, nhạc, chữ chỗ khác). Sửa xong render lại, kiểm lại, rồi đưa **danh sách thay đổi theo từng mốc giây**
(mốc · trước · sau) cùng video mới.

Góp ý chung (không gắn mốc, đổi cả video) → thêm vào `must_have` / `must_avoid`, `gate_final: "gop_y"`, quay lại
bước 3 (kế hoạch mới lại qua cổng 1 nếu đổi độ dài, cắt bỏ đoạn dài hoặc đổi cửa vào). Chấp nhận → `gate_final: "chap_nhan"`.

## 5. Rút kinh nghiệm

Ngay sau khi chấp nhận: chạy `/rut-kinh-nghiem` cho video này. Bài học chỉ là **đề xuất**;
thành luật / test khi người dùng duyệt.

## Không được

- Không tự dùng dịch vụ trả phí (HeyGen…) khi gợi ý không nói rõ.
- Không ghi đè tư liệu gốc; không cắt thời lượng khi `cut_authorized` là `false`.
- Không báo xong khi QA chưa PASS hoặc người dùng chưa qua cổng 2.

## Báo cáo cuối

```text
BẢN YÊU CẦU:  edit/brief.json — <loại>, <cửa vào>, <độ dài>s, <tỉ lệ>
CỔNG 1:       đồng ý <lúc> | sửa <n> lần
KHUNG MẪU:    duyệt | sửa <n> lần | bỏ qua (không có đồ hoạ)
MẪU:          PASS | FAIL | NOT RUN
ĐIỂM CẮT:     PASS | FAIL | NOT RUN
NGHE LẠI:     PASS | FAIL | NOT RUN
CHỚP HÌNH:    PASS | FAIL | NOT RUN
VIDEO QA:     PASS | FAIL (vòng <n>/3)
OCR PHỤ ĐỀ:   PASS | FAIL | NOT RUN
KIỂM HÌNH:    PASS | FAIL | NOT RUN
SOÁT NGƯỜI XEM: <n> chỗ dễ lướt, đã sửa <m> | thông điệp rõ trước giây 5: có | chưa
CỔNG 2:       chấp nhận | góp ý <n> mốc giây
OUTPUT:       <đường dẫn>
RÚT KN:       <số bài học đề xuất>
```
