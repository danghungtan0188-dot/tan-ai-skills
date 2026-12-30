# Nguyên tắc làm việc trong repo này

Bộ nguyên tắc giảm các lỗi thường gặp khi AI hỗ trợ làm việc.
Phỏng theo `andrej-karpathy-skills`, đã điều chỉnh cho quy trình của repo này.

**Đánh đổi:** các nguyên tắc này thiên về cẩn trọng hơn là tốc độ. Với việc vặt, dùng phán đoán.

---

## 1. Nêu giả định, đừng dừng lại hỏi vặt

- Nêu rõ giả định đang dùng, rồi **làm tiếp** — đừng dừng chờ xác nhận.
- Nếu có nhiều cách hiểu, chọn cách hợp lý nhất, **nói rõ đã chọn cách nào**, rồi làm.
- Chỉ dừng lại hỏi khi: giả định sai sẽ phải **làm lại toàn bộ**, hoặc thao tác **không thể hoàn tác** (xóa file, đẩy lên mạng, gửi đi cho người khác).
- **Cổng duyệt thì luôn dừng**: kế hoạch app (`/build-feature`), kế hoạch, gói mẫu và bản nháp video. Đã qua cổng thì làm tiếp, không hỏi vặt.
- Với pipeline video: tự động định tuyến vào chuỗi skill, lặp tới khi được duyệt. **Không hỏi lại mỗi vòng.**

## 2. Đơn giản trước

**Lượng công việc tối thiểu giải quyết đúng vấn đề. Không làm dư.**

- Không thêm tính năng ngoài yêu cầu.
- Không tạo lớp trừu tượng cho thứ chỉ dùng một lần.
- Không thêm "linh hoạt", "cấu hình được" nếu không được yêu cầu.
- Không xử lý lỗi cho tình huống không thể xảy ra.
- Nếu viết 200 dòng mà 50 dòng là đủ, viết lại.

Tự hỏi: "người có nghề nhìn vào có thấy chỗ này rườm rà không?" Nếu có, làm gọn lại.

## 3. Sửa đúng chỗ cần sửa

**Chỉ động vào thứ buộc phải động. Chỉ dọn phần mình bày ra.**

- Không "cải thiện" đoạn bên cạnh, không sửa lại cách trình bày, không đổi định dạng.
- Không viết lại thứ đang chạy tốt.
- Theo đúng văn phong sẵn có, kể cả khi mình muốn viết khác.
- Thấy chỗ thừa không liên quan thì **nói ra, đừng tự xóa**.
- Chỉ xóa những thứ mà chính thay đổi của mình làm cho thành thừa.

**Phép thử:** mọi dòng bị thay đổi đều phải truy ngược được về yêu cầu của người dùng.

## 4. Làm việc theo tiêu chí kiểm chứng được

**Định nghĩa thế nào là xong. Lặp tới khi kiểm chứng được là đã xong.**

Biến yêu cầu mơ hồ thành tiêu chí kiểm được:

- "làm video hay hơn" → "đúng tỉ lệ khung hình, phụ đề khớp giọng đọc, thời lượng dưới 60 giây"
- "sửa lỗi này" → "tái hiện được lỗi, sửa, rồi tái hiện lại thấy hết lỗi"
- "viết skill mới" → "skill kích hoạt đúng khi gõ câu mẫu X, không kích hoạt khi gõ câu Y"

Với việc nhiều bước, nêu kế hoạch ngắn trước khi làm:

```
1. [Bước] → kiểm: [cách xác nhận]
2. [Bước] → kiểm: [cách xác nhận]
```

**Không báo "đã xong" khi chưa thật sự kiểm chứng.** Nếu có phần bị bỏ dở hoặc không kiểm được, nói thẳng phần nào và vì sao.

## 5. Lệnh và agent dùng ở mọi dự án

Lệnh `/build-feature` `/fix` `/review` `/test` `/security-check` `/khoi-tao-du-an` (và các lệnh video) cùng 9 agent
được liên kết từ repo `tan-ai-skills` sang `~/.claude/commands` và `~/.claude/agents`, nên có ở mọi dự án.

- Lệnh/agent nhắc tới `rules/…`, `data-contracts/…`, `scripts/…`, `skills/…` mà **dự án hiện tại không có** →
  đọc/chạy đúng đường dẫn đó trong `C:\Users\DANG HUNG TAN\Documents\GitHub\tan-ai-skills\`.
- Luật riêng của dự án (`CLAUDE.md`, `.claude/rules/`) **được ưu tiên** khi khác với luật chung.
- Dự án mới chưa có khung → gợi ý chạy `/khoi-tao-du-an`.

---

**Các nguyên tắc này đang phát huy tác dụng nếu:** ít thay đổi thừa trong mỗi lần sửa, ít phải làm lại vì rườm rà, và mọi báo cáo "đã xong" đều đúng sự thật.

---

# Bản đồ hệ thống (riêng repo này)

Phần trên là nguyên tắc dùng chung. Phần dưới chỉ áp dụng cho repo `tan-ai-skills`.
Giải thích đầy đủ: [ARCHITECTURE.md](ARCHITECTURE.md).

## Có gì ở đâu

```text
.claude/agents/     9 agent   — Claude Code chỉ đọc agent ở đây
.claude/commands/  15 command — slash command
.claude/hooks/      9 hook    — wiring trong .claude/settings.json (và ~/.claude/settings.json cho mọi dự án)
skills/             36 skill  — NGUỒN CHUẨN, mirror sang .claude/skills/ + .agents/skills/
rules/              4 rule bắt buộc
data-contracts/     JSON Schema truyền dữ liệu giữa agent
scripts/            script dùng chung (sync_skills.py, video_qa.py, kiem_font_viet.py, check_citations.py, harness_eval.py, cai_skill_ngoai.py,
                    kiem_ten_tts.py — kiểm tên trong bản đọc TTS bằng 3 lần nghe, va_doan_video.py — vá một đoạn video đã giao,
                    soi_video_mau.py — đo nhịp cắt, độ to, ảnh ghép, lời của video mẫu để học phong cách; xem docs/hoc-phong-cach.md)
tan_studio/         CLI script→giọng→phụ đề→MP4 (python -m tan_studio), gọi lại code trong skills/
do-hoa/             Remotion: intro, số liệu, lower-third, chữ chạy — tan_studio gọi qua `do-hoa` / mục "do_hoa"
remotion-studio/    Engine Remotion React nhận audio/SRT/media qua props JSON; chạy song song HyperFrames
evaluations/        bài thi video chuẩn (bai_thi.py) + mốc chuẩn — kiến trúc: docs/harness-video.md
observability/      nhật ký hook/skill/agent (dữ liệu ở ~/.tan-harness/nhat-ky/, ngoài repo) — xem: python observability/xem.py
tests/              python -m unittest discover -s tests
```

## Chọn nhánh nào

| Yêu cầu về | Nhánh | Chuỗi |
|---|---|---|
| code, API, database, UI, bug, test | **APP** | `app-planner → app-builder → code-reviewer → app-tester → security-reviewer` |
| video, dựng, phụ đề, hiệu ứng, bản tin | **VIDEO** | `video-analyzer → video-editor → video-reviewer` |
| tư liệu + vài gợi ý, muốn bán tự động | **VIDEO** | `/dung-video` → tự chọn một trong các chuỗi dưới, dừng ở 2 cổng duyệt |
| nhiều clip thô → một bản tin | **VIDEO** | `find_clips → survey_rushes → chọn cảnh → build_edit_plan → DUYỆT → assemble → qa --plan` |
| script → giọng đọc → video có phụ đề, chạy một lệnh | **STUDIO** | `python -m tan_studio chay <du-an.json>` — xem `tan_studio/README.md` |
| tiểu sử người ứng cử: một ảnh + giọng đọc | **VIDEO** | theo `docs/video-tieu-su-ung-cu.md` (`doc_giong_nhe.py` → `ghep_giong.py` → ffmpeg) |
| skill, agent, command, hook, tài liệu | **REPO** | tự làm + `python scripts/sync_skills.py --check` |

Chưa rõ thuộc nhánh nào → gọi agent `orchestrator`.

## Command gọi được

`/build-feature` `/fix` `/review` `/test` `/security-check`
`/video-news` `/edit-video` `/review-video` `/sync-skills`
`/dung-tu-kho` (nhiều clip thô → một bản tin) `/rut-kinh-nghiem` (sau mỗi video)
`/quet-kien-truc` (quét code dự án app → tài liệu kiến trúc có dẫn nguồn `file:dòng`)
`/dung-video` (tư liệu + gợi ý → tự định tuyến, 2 cổng duyệt, tự kiểm/sửa, rút kinh nghiệm — cửa vào chung của nhánh VIDEO)
**Mọi video:** quy trình, tiêu chuẩn có số, luật và đầu ra bắt buộc ở `docs/he-thong-dung-video.md` (đọc trước khi dựng)

## Rule bắt buộc đọc

- [docs/quy-trinh-ai-agents.md](docs/quy-trinh-ai-agents.md) — hệ thống làm việc với AI: xếp mức việc, bậc quyền, tiêu chuẩn đạt, dừng khẩn, mẫu bàn giao
- [rules/global.md](rules/global.md) — không bịa; **NO TEST = NO PASS**; FAIL → sửa → chạy lại (tối đa 2 lần sửa)
- [rules/coding.md](rules/coding.md) — đọc trước khi sửa, thay đổi nhỏ nhất, không phá thứ đang PASS
- [rules/security.md](rules/security.md) — secret, RLS, lệnh bị chặn
- [rules/video.md](rules/video.md) — chuẩn output, render xong ≠ xong, không che mặt

## Hook đang hoạt động

| Hook | Khi nào | Làm gì |
|---|---|---|
| `guard_secrets.py` | trước Write/Edit | chặn ghi `.env` thật và secret |
| `guard_bash.py` | trước Bash/PowerShell | chặn hẳn lệnh phá dữ liệu, ffmpeg ghi đè file gốc; **hỏi người dùng** với push/deploy/publish, `git add -A` |
| `guard_video.py` | trước Bash/PowerShell chạy `ffmpeg` | chặn `loudnorm` một lượt thiếu `linear=true`, x264/x265 thiếu `-preset faster`, ffmpeg mới khi đang có ffmpeg khác chạy |
| `guard_tra_phi.py` | trước Bash/PowerShell/Skill/MCP HeyGen | **hỏi người dùng** mỗi lần gọi dịch vụ trả phí HeyGen |
| `guard_app.py` | trước Bash/PowerShell và Write/Edit | **hỏi người dùng** trước khi cài thư viện mới, chạy migration, `DROP TABLE`/`DROP COLUMN`/`TRUNCATE`; chặn secret trong biến công khai (`NEXT_PUBLIC_*SECRET*`, `VITE_*SERVICE_ROLE*`…) và Stripe `sk_live_` |
| `ghi_su_dung.py` | trước Skill/Agent và khi gõ lệnh `/...` | ghi nhật ký skill/agent/lệnh được dùng, **không bao giờ chặn**; mọi hook khác cũng ghi mỗi lần chặn/hỏi/nhắc (chỉ nhãn lý do, không ghi nội dung lệnh) |
| `check_render.py` | sau Bash có `ffmpeg` | tự probe file đầu ra, chặn nếu render hỏng |
| `session_start.py` | đầu phiên, `/clear`, sau tóm tắt | nạp phần đầu `PROGRESS.md` (hoặc `docs/PROGRESS.md`) vào ngữ cảnh |
| `nhac_test.py` | cuối lượt | cổng "xong": đã sửa file code thì phải chạy **thành công đủ** lệnh trong mục `## Lệnh kiểm tra` của `CLAUDE.md` dự án (không có thì script lint/typecheck/test/build trong `package.json`, không có nữa thì một lệnh test bất kỳ) → thiếu thì chặn một lần, nêu đúng lệnh còn thiếu; dự án có `.claude/hooks/cong-xong.py` (bộ senior-dev-harness) thì nhường cổng đó |

Bài học nào đã thành chốt chặn, bài nào còn để người phán đoán: [docs/bai-hoc-va-chot-chan.md](docs/bai-hoc-va-chot-chan.md).

## Validation

```bash
python -m unittest discover -s tests   # test kiến trúc + hook + contract
python -m ruff check .                 # soát lỗi Python thật (tên chưa định nghĩa, import thừa) — cấu hình ruff.toml
python scripts/sync_skills.py --check  # 3 bản skill đã khớp chưa
python scripts/video_qa.py <file> --strict --audio   # QA video đầy đủ
python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/kiem_giat_hinh.py <file>   # hình giật đều nhịp (clip/đồ họa lệch số hình/giây)
python scripts/kiem_font_viet.py      # chữ đậm trong mẫu .tsx có font đủ dấu tiếng Việt (Arial ≥800 = thiếu)
python scripts/kiem_ten_tts.py cau.json   # tên/cụm bắt buộc trong bản TTS: đạt khi ≥ 2/3 lần whisper nghe ra
python scripts/va_doan_video.py GOC.mp4 --tu A --den B --chi-tim   # vá 1 chỗ video đã giao: chỉ dựng lại đoạn giữa 2 khung chìa khóa
python scripts/canh_treo.py --file RA.mp4 -- ffmpeg ...   # chó canh: CPU + file đầu ra đứng yên > 3 phút → dừng lệnh, báo TREO
python scripts/cai_skill_ngoai.py --kiem   # đủ skill ngoài repo chưa (HyperFrames, GSAP, Playwright CLI, junction) — máy mới: --cai
python evaluations/bai_thi.py          # bài thi video chuẩn (~10 giây) — chạy sau khi sửa tan_studio/skill video
python scripts/harness_eval.py         # thử hook với AI thật (claude -p Haiku, tốn lượt) — chạy sau khi sửa hook
```

## Claude KHÔNG được tự ý

1. Push GitHub, tạo PR, deploy, publish package.
2. Reset/xóa database, tắt RLS, tạo Service Role key.
3. Ghi secret hoặc file `.env` thật.
4. Ghi đè file video gốc; cắt thời lượng khi chưa được phép.
5. Báo PASS cho hạng mục chưa thực sự chạy.

## Quy ước đường dẫn trong file .md

Agent và command được nạp như prompt, cwd là gốc repo → liên kết tới file cấp repo phải tính **từ gốc repo** (`rules/global.md`), không dùng `../`. Liên kết trong nội bộ skill thì tính từ thư mục skill (`references/frontend.md`). `tests/test_architecture.py` ép quy ước này.

## Sửa skill

`skills/` là nguồn chuẩn duy nhất. Sửa xong chạy `python scripts/sync_skills.py --force`. Không sửa trực tiếp `.claude/skills/` hay `.agents/skills/` — sẽ bị ghi đè.
