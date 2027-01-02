---
description: Một cửa vào bán tự động — đưa tư liệu + vài gợi ý bằng lời, repo tự hiểu, lập kế hoạch, dừng ở 2 cổng duyệt, tự dựng, tự kiểm, tự sửa, rồi rút kinh nghiệm
argument-hint: <thư mục/file tư liệu> "<gợi ý: loại video, độ dài, phong cách, phải có, không được làm>"
---

Đầu vào: **$ARGUMENTS**

Tiêu chuẩn, luật, đầu ra: [docs/he-thong-dung-video.md](docs/he-thong-dung-video.md).
Vòng khép kín ở [docs/harness-video.md](docs/harness-video.md) mục 1. Đọc [rules/video.md](rules/video.md) trước.
Lệnh này **không tự dựng**: nó hiểu yêu cầu, chọn cửa vào đang có, giữ hai cổng duyệt, rồi giao việc dựng
cho cửa vào đó. Thư mục làm việc: `<thư mục tư liệu>/edit/` (cạnh tư liệu, không để trong repo).

## 0. Đọc bài học cũ trước khi làm

Người dùng đặt (21/12/2026): mỗi video phải **học cái hay, tránh cái sai** của các video trước. Trước bước 1, đọc
**20 dòng cuối** của [nhat-ky-ban-tin.md](skills/bien-tap-video-thong-minh-song-ngu-tan/references/nhat-ky-ban-tin.md)
và [docs/bai-hoc-va-chot-chan.md](docs/bai-hoc-va-chot-chan.md). Chọn các bài học hợp với video này, ghi vào
`must_have` (cái hay nên giữ) / `must_avoid` (lỗi đã mắc) của `brief.json`, và nêu chúng ở Thẻ cài đặt (mục 🧠).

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
- 🧠 **Bài học áp dụng:** cái hay giữ lại / lỗi cũ phải tránh, lấy từ nhật ký _(…)_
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
**Lỗi cũ phải tránh (dự án trong `kenh/du-an/`):** `nhan` in sẵn các lỗi của video trước. Ghi cách tránh **cụ thể cho video này** từng lỗi bằng
`phieu_chot.py bai-hoc kenh/du-an/<ten> <số> "<cách tránh>"` và đưa vào kế hoạch cho người dùng xem. Thiếu một lỗi là máy không cho dựng.
**Dự án trong `kenh/du-an/`:** gửi gói mẫu (`phieu_chot.py mau`: giọng 10–30 s, tiêu đề, thẻ, banner, hiệu ứng 2–4 kiểu, bảng cảnh), chờ người dùng
nghe và xem, rồi `phieu_chot.py duyet-mau` bằng nguyên văn lời họ. Chưa có thì máy không cho dựng, kể cả khi bỏ qua bước này.
Họ xem xong bản nháp: `phieu_chot.py duyet-nhap` bằng nguyên văn lời họ. Từ đó chỉ đổi cảnh họ gật (`doi-canh`).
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

Làm tiếp các bước còn lại của cửa vào (ghép → màu → đồ hoạ → âm thanh → phụ đề) nhưng **render bản nháp nhẹ**
trước (540p, preset nhanh, `-threads 2`), chưa render bản cuối. Dự án dùng khuôn Excel: chạy `khuon.py nhap <dự án>` **trước khi dựng**,
gửi người dùng xem và đổi cảnh ở bước này, rồi mới dựng.

### ■ Chấm như người xem khó tính — đạt ≥ 9/10 mới render bản cuối

Người dùng đặt (21/12/2026): QA như một người xem khó tính, **video đạt 9–9,9/10 mới render**. Gộp luật chấm từng cảnh
ở [rules/video.md](rules/video.md) mục 2b với góc nhìn người xem lướt.

Soát trên **bản nháp**: ảnh nhiều khung từng cảnh, khung 1080p cắt sát chỗ có chữ, nghe từng câu, chạy
`python skills/motion-graphics-tan/scripts/look.py <bản nháp>`. Ghi `edit/cham-diem.md`, **mỗi ý một mốc giây**:

1. **Chấm từng cảnh** theo 5 nhóm của rules/video.md mục 2b (Nội dung, Hình, Giọng, Âm thanh, Nhịp và phong cách).
   Sai tên, chức danh, con số, ngày = cảnh đó 0 điểm.
2. **Đóng vai người xem lướt khó tính**, trừ điểm khi:
   - Có giây dễ bị lướt đi: đứng hình lâu, lời chưa vào việc, cảnh lặp. Ghi vì sao.
   - Chữ khó đọc trên điện thoại: nhỏ, mảnh, nền rối, hiện quá nhanh (mỗi dòng cần ≥ 1 giây cho 3–4 chữ).
   - Âm thanh lệch: lời lệch hình, nhạc át giọng, hụt tiếng, tiếng bụp ở cú cắt.
   - Thông điệp chính chưa rõ **trước giây thứ 5**.
   - Kết thiếu lời kêu gọi rõ. Chỉ xét với video bán hàng / mạng xã hội; bản tin, phim tài liệu bỏ dòng này.
3. **Điểm cả video** = điểm cảnh thấp nhất, trừ thêm cho lỗi người xem ở mục 2. Không lấy trung bình để che cảnh yếu.

**Chống tự cho điểm cao:** mỗi điểm trừ và mỗi chỗ "đạt" phải có mốc giây và điều nhìn/nghe thấy. Chưa xem/nghe đoạn
nào thì đoạn đó chưa được chấm, không được tính là đạt. Không bao giờ cho 10/10. Không nâng điểm để qua cổng.

**Dưới 9,0** → sửa đúng cảnh trượt → render nháp lại **chỉ đoạn đó** → chấm lại. Tối đa **2 lần sửa** mỗi chỗ (`phieu_chot.py sua` đếm). Sau 2 lần vẫn
dưới 9,0 thì **không render bản cuối**: dừng, đưa bảng điểm và lỗi còn lại để người dùng chọn hướng.

**Đạt ≥ 9,0** → render bản cuối, rồi kiểm kỹ thuật:

```bash
python scripts/video_qa.py <output> --strict --audio
python "C:/Users/DANG HUNG TAN/Documents/GitHub/tan-ai-skills/scripts/kiem_phu_de_ocr.py" <output> <phụ đề.srt>
```

Script OCR thoát mã 3 = `NOT RUN` (máy thiếu Tesseract tiếng Việt), không phải PASS; khi đó soát chữ bằng mắt.

**Xem khung hình bản cuối** ở các mốc có chữ / đồ hoạ (chữ che mặt, phụ đề ngoài vùng an toàn, hình vỡ): gộp thành
một ảnh nhiều khung, chỉ mở khung to khi nghi có lỗi hoặc script báo FAIL.
FAIL → sửa → render lại → kiểm lại, **tối đa 2 lần**; vẫn FAIL thì dừng và báo người dùng lỗi gì.

Kèm **3 phương án caption** và **3 tiêu đề ảnh bìa**: chỉ dùng sự thật có trong tư liệu/kịch bản, không câu giật tít,
không hứa điều video không có.

**Người khác kiểm (dự án trong `kenh/du-an/`):** gọi agent `video-reviewer` trên bản cuối, **không đưa điểm tự chấm**.
Agent ghi báo cáo bằng `phieu_chot.py tham-dinh`; dưới 9 hoặc có mục FAIL thì sửa rồi kiểm lại, chưa đưa người dùng xem.

## ■ CỔNG DUYỆT 2

Đưa đường dẫn video + kết quả QA + [phiếu thẩm mỹ](evaluations/phieu-tham-my.md) (AI tự xem, không có điểm tổng,
chỉ để người dùng duyệt nhanh hơn) + **bảng điểm từng cảnh** (`edit/cham-diem.md`) + 3 caption / 3 tiêu đề ảnh bìa. Hỏi: chấp nhận hay góp ý.

**Góp ý theo mốc giây.** Mời người dùng góp ý dạng `giây 0–3: hook chưa mạnh`, `giây 12: chữ hiện nhanh quá`.
Ghi từng ý vào `edit/gop-y.json` (`[{"giay": "0-3", "gop_y": "...", "sua": "..."}]`). Góp ý không có mốc → tự xác định
mốc từ video rồi hỏi lại cho chắc. **Chỉ sửa đúng các đoạn được góp ý, giữ nguyên mọi phần khác** (không tiện tay đổi
màu, nhạc, chữ chỗ khác). Sửa xong render lại, kiểm lại, rồi đưa **danh sách thay đổi theo từng mốc giây**
(mốc · trước · sau) cùng video mới.

Góp ý chung (không gắn mốc, đổi cả video) → thêm vào `must_have` / `must_avoid`, `gate_final: "gop_y"`, quay lại
bước 3 (kế hoạch mới lại qua cổng 1 nếu đổi độ dài, cắt bỏ đoạn dài hoặc đổi cửa vào). Chấp nhận → `gate_final: "chap_nhan"`.

Dự án trong `kenh/du-an/` giao bằng `phieu_chot.py xuat kenh/du-an/<ten>` (kèm biên bản giao), không tự chép ra Desktop.
Sau khi giao, người dùng thấy lỗi nào thì ghi ngay `phieu_chot.py loi-lot kenh/du-an/<ten> "<lỗi>"` rồi sửa **chốt** đáng lẽ bắt được nó.

## 5. Rút kinh nghiệm

**Mỗi video đều phải làm**, ngay khi giao xong (chấp nhận, hoặc dừng giữa chừng vì lỗi): chạy `/rut-kinh-nghiem`.
Người dùng đã đồng ý (21/12/2026) cho **tự ghi thẳng** vào nhật ký, không chờ duyệt từng dòng:

- **Cái hay** (giữ làm mặc định): thông số chốt được, cách làm người dùng khen, cảnh qua chấm ≥ 9 ngay vòng đầu.
- **Cái sai** (phải tránh): mọi chỗ phải làm lại, mọi góp ý ở cổng 2 (lấy từ `edit/gop-y.json`), mọi điểm trừ khi tự chấm,
  lỗi người dùng tự phát hiện mà máy không bắt.

Mỗi bài học phải có số đo thật và chỗ neo (test / script / doc) như `/rut-kinh-nghiem` hướng dẫn. Lỗi máy đáng lẽ bắt
được → ưu tiên thêm test. Báo người dùng các dòng đã ghi. Riêng file bài học chung `~/.claude/lessons.md` vẫn hỏi
trước khi ghi.

## Không được

- Không tự dùng dịch vụ trả phí (HeyGen…) khi gợi ý không nói rõ.
- Không ghi đè tư liệu gốc; không cắt thời lượng khi `cut_authorized` là `false`.
- Không báo xong khi QA chưa PASS hoặc người dùng chưa qua cổng 2.
- Không render bản cuối khi tự chấm dưới 9,0/10.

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
TỰ CHẤM:      <x,x>/10 trước render cuối (cảnh thấp nhất <y,y>, vòng <n>/3) | dưới 9 → chưa render
SOÁT NGƯỜI XEM: <n> chỗ dễ lướt, đã sửa <m> | thông điệp rõ trước giây 5: có | chưa
CỔNG 2:       chấp nhận | góp ý <n> mốc giây
OUTPUT:       <đường dẫn>
BÀI HỌC CŨ:   đã áp dụng <n> dòng nhật ký
RÚT KN:       đã ghi <n> cái hay + <m> cái sai vào nhật ký
```
