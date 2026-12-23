# Quy trình làm theo video tham khảo

Dùng khi anh đưa một video mẫu và bảo "làm giống thế này". Mục tiêu: xem kỹ mẫu **một lần**, chốt phiếu **một lần**, dựng đúng ngay từ đầu, không sửa nhiều vòng.
Luật lấy từ bài học 23/12/2026 và bộ luật làm lại video của Popost (PopostAI/popost, qua kho zhenbai123/GPT-code-video-skills, tài liệu 14), chỉ giữ phần hợp với bản tin, phóng sự ATT NEWS.

## Công cụ đã cài sẵn (cả att-news và tan-ai-skills)

Hai skill này khai trong `scripts/skills-ngoai.json` (không chép vào `skills/` vì chúng chạy kèm chương trình riêng). Máy mới: `python scripts/cai_skill_ngoai.py --kiem`, thiếu thì `--cai`.

| Skill | Làm gì | Tốn tiền? |
|---|---|---|
| `rea-video` (JuneYaooo, Apache-2.0) | Mổ xẻ video mẫu từng cảnh: quay thật / AI / đồ họa code / quay màn hình, mốc cắt, màu, nhịp nhạc, tiếng; ra `VIDEO.md` + `report.html` | Chạy offline thì **miễn phí**. `--vlm` (Gemini/Doubao), `remake`, `capsule` gọi model trả phí → hỏi anh trước |
| `reverse-any-video` (HyperFrames) | Dựng lại cả video thành dự án HyperFrames, so từng khung | **Tính năng HyperFrames Pro**, render bằng `cloud render` và quay lại người bằng HeyGen đều **trả phí** → chỉ dùng khi anh đồng ý |
| `reanimate` (cài riêng) | Dựng lại một chuyển động (thẻ, chữ, logo) rồi so từng khung đến khi khớp | Miễn phí, chạy trên máy |

Mặc định: **rea-video offline để xem mẫu, rồi dựng bằng công cụ của mình** (compositor Python, HyperFrames render trên máy, `bo_chu.py`, `banner_dai.py`, KetLaser). Chỉ dùng phần trả phí khi anh nói rõ.

## Các bước

1. **Mổ mẫu (offline, một việc nặng một lúc):**
   ```bash
   rea-video survey mau.mp4 -o out/mau
   rea-video decompose mau.mp4 -o out/mau --lang en
   rea-video summary out/mau/breakdown.json
   ```
   Đọc `out/mau/VIDEO.md` trước (khoảng 2k token), chỉ mở thêm file trong `video/` khi cần. Chỗ nào số đo và hình nhìn thấy khác nhau thì **tin hình**: mở khung ra xem (`rea-video tiles mau.mp4 --start a --end b --every 0.1`).
2. **Ghi "hợp đồng mẫu"**, tức những gì mẫu có thật: thời lượng, số cảnh, nhịp cắt, kiểu chữ và chỗ đặt chữ, loại tiếng từng đoạn. Tiếng chia làm 4 loại: người nói trước máy, thuyết minh, tiếng có sẵn trong mẫu, nhạc có lời. Nhạc có lời **không phải** lời thuyết minh. Chỗ nào xem không rõ thì ghi vào mục "chưa xác định được" và báo anh, **không đoán**.
3. **Điền phiếu chốt** `phieu_chot.py tao kenh/du-an/<ten>`: ghi `tham_khao.video` và `tham_khao.thoi_luong` (giây) cùng các mục thường lệ (giọng, chữ, banner, tiếng thật, tiếng laser, lọc tạp âm, file gốc). Gửi anh **một tin nhắn duy nhất** gồm: phiếu, bảng cảnh mẫu → cảnh mình, những gì em suy ra mà anh chưa nói, và phần nào tốn tiền (nếu có). Anh duyệt xong mới dựng.
4. **Dựng theo 4 lằn ranh của Popost:**
   - Độ dài lời quyết định độ dài cảnh, không cắt ngang câu. Tổng thời lượng lệch mẫu tối đa **±10%**, mục tiêu ±3%. Phiếu có `tham_khao.thoi_luong` thì `phieu_chot.py do` tự đo.
   - Hình gốc (clip, ảnh AI) phải **sạch**, không có chữ, logo, khung in sẵn. Chữ và banner đặt bằng lớp riêng.
   - **Không giả tách người:** không có công cụ tách người theo từng khung thì đặt chữ ra chỗ không chạm người ở mọi khung, không khoét lỗ giả để chữ trông như nằm sau người.
   - Chuyển động kiểu phần mềm (kéo, phóng, trượt lớp) thì dựng bằng code theo đường chuyển động đo được, không nhờ model video vẽ.
5. **Chuyển động đồ họa:** tiêu đề vào vị trí là **đứng yên** (không thở, không lắc); sự sống để cho lớp nền chuyển động chậm. Vào cảnh dùng `expo.out`/`power4.out`, ra cảnh `power3.in` và ngắn hơn lúc vào 40–50%. Độ trong suốt và màu không được nảy quá đà. Tiếng động khớp đúng khung sự kiện, được trễ 1 khung nhưng không được sớm hơn hình. Riêng kênh ATT NEWS chỉ giữ tiếng laser (xem phiếu chốt).
6. **Cổng giao** `phieu_chot.py do kenh/du-an/<ten> ra/BAN.mp4`, rồi `giao`. Kết quả chấm **gắn với đúng file vừa đo**: render lại thì phải đo và chấm lại. Thêm vào các mục chấm tay:
   - Nghe lại lời bằng whisper, khớp kịch bản ≥ 80%; không mất câu, lặp câu, thừa chữ, không cắt giữa chữ.
   - Xem **ở tốc độ thường** mọi chỗ cắt và chỗ lớp vào/ra, kiểm tra tiếng nền có bị đứt không.
   - Chữ phụ đề cao ít nhất 1,8% chiều cao khung, đủ tương phản (nền sáng chữ trắng phải có viền hoặc nền lót).
   - Chỗ nào còn khác mẫu thì ghi rõ lý do thật: mẫu không có, thiếu công cụ (đã báo anh), hoặc anh yêu cầu. Không ghi "đã giản lược", "gần giống".

## Không làm

- Không dùng hình, nhạc, giọng của video mẫu trong sản phẩm. Mẫu chỉ để học cách dựng (xem luật tải video để học).
- Không vì thiếu công cụ hay thiếu tiền mà tự hạ chất lượng xuống thẻ chữ phẳng kiểu slide: dừng lại, báo anh, để anh chọn.

## Skill đáng xem thêm từ danh mục 662 (chưa cài)

Lọc ngày 24/12/2026 từ `resources/skills_catalog.json` (ảnh chụp ngày 11/12/2026): chỉ lấy kho đánh giá SAFE, có giấy phép rõ ràng, chưa có trên máy, hợp với bản tin hoặc phóng sự. Muốn cài kho nào cũng phải hỏi người dùng trước, rồi khai vào `scripts/skills-ngoai.json`.

| Kho | Sao | Giấy phép | Vì sao đáng xem |
|---|---|---|---|
| nexu-io/openmotion | 19,6k | Apache-2.0 | Biến video tham khảo thành chuyển động sửa được, chạy trên máy (thay phần `reverse-any-video` trả phí) |
| vincentsch/explainroo | 1,6k | MIT | Hạng 1 trong 16 bài thử, có tiếng, giọng đọc chạy trên máy |
| echris6/motion-video-kit | 1,5k | MIT | Có vòng "người chấm độc lập" trước khi giao, hợp với cổng giao ≥ 9 |
| nolangz/pixel2motion | 2,8k | MIT | Logo ảnh → SVG động: làm hoạt hình logo ATT NEWS mà không cắt mất màu |
| diffusionstudio/lottie | 5,9k | MIT | Thẻ Lottie, nhẹ máy |

Kho chỉ nên học, không chép vào repo vì không ghi rõ giấy phép: feitangyuan/onetake, vibe-motion/skills, hypit-ai/hypit (kho này còn có tráo mặt, không dùng). 22 kho đánh giá CAUTION thì không cài.
