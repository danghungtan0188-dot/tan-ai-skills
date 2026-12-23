# Học từ prompt video Opus 5.6 (cách dựng, edit, hiệu ứng của video viral)

Nguồn: [KinGao294/awesome-opus5-6-videos](https://github.com/KinGao294/awesome-opus5-6-videos) (MIT), bản fork [danghungtan0188-dot/awesome-opus5-6-videos](https://github.com/danghungtan0188-dot/awesome-opus5-6-videos). Có 2.313 video, ảnh chụp số liệu ngày 22/12/2026. Đọc ngày 24/12/2026, chỉ phần chữ (`data/videos.json`, `prompts/`), không tải video.
Lọc theo từ khóa thành 5 nhóm: đồ họa động 161, tiêu đề/chữ 1.018, số liệu/giải thích 1.034, tin tức/tài liệu 360, dựng/edit 1.506. Lấy 40 video nhiều lượt xem nhất mỗi nhóm, cộng 40 video viral nhất, bỏ trùng còn **141 prompt** để đọc kỹ.

**Đọc với dè dặt:** phần lớn là **prompt dịch ngược từ khung hình** (nhãn 反推, `prompt_inferred: true`), không phải lời tác giả. Giây, %, ms trong đó là số người dịch ngược ước ra, đã soi lại vài chỗ khớp với file nhưng **chưa đo trên video**. Prompt, video là của từng tác giả: ở đây chỉ rút cách làm, diễn đạt lại, không chép, không làm lại video của ai.
Những ý đã có trong [hoc-tu-prompt-opus.md](hoc-tu-prompt-opus.md) (khối "hỏi mình", danh sách cấm, xem ảnh trước khi render, dữ liệu thật, chữ cũ ra rồi chữ mới vào) không nhắc lại.

## Khung prompt hay gặp ở video top

| Khối | Viết gì |
|---|---|
| Định dạng | Độ dài, tỉ lệ, fps, "toàn bộ bằng code", không tư liệu có sẵn |
| Ý chính | Một câu ("gom 5 năm vào một con số") |
| Hệ hình | Bảng màu có **một màu dành riêng cho một nghĩa**; kiểu chữ; một vật lặp lại xuyên phim |
| Nhịp cảnh | Đánh số, có mốc giây, mỗi cảnh một ý |
| Máy quay | Chậm, có chủ đích; một đường máy liền, hoặc cắt đúng lúc đang chuyển động |
| Âm thanh | Tiếng gắn từng hành động, có khoảng lặng trước câu quan trọng |
| Sự thật | Số lấy từ dữ liệu, có dòng nguồn trên hình, tách thật / suy ra / đoán |
| Tự kiểm | Render → xem ảnh từng cảnh → liệt kê chỗ lộ "giả" → sửa |

Mẫu cho việc của mình: "Làm [x] giây, 16:9, bằng code. Ý chính: … Màu: nền …, chỉ dùng [đỏ] cho [con số chính]. Cảnh 1 (0–3 s): … Máy: đẩy vào 2–4%. Tiếng: [vật] đúng nhịp, lặng trước câu chốt. Số lấy từ [nguồn], ghi nguồn trên hình. Render, xem từng cảnh, sửa chữ cắt/chồng rồi mới xuất."

## Cách dựng theo nhóm

**Đồ họa động**
- Cảnh trước **trao một vật** cho cảnh sau thay vì mờ dần; khi dừng vẫn nhích nhẹ, không để khung chết (`whothefukboris-362227`).
- **Một vật giữ xuyên suốt** làm sợi chỉ nối cảnh (vòng tròn, con trỏ, logo), lệch nhịp ~40 ms, lò xo vượt ít (`damngruz-233978`).
- **Vòng tròn màu phình thành nền cảnh sau** (`josiahthobejane-996664`).
- **Logo giữ đúng tâm và cỡ** qua nhiều "thế giới": 5 nhịp nhanh rồi mỗi kiểu ~2 s; cảnh mới bắt đầu chuyển động trước điểm cắt (`rege_dev-611497`).
- Đột lớn 5–8% đúng phách; nháy sáng dưới 3 lần/giây (`beauthesetter-117441`).

**Tiêu đề, chữ**
- **Chữ máy đánh bạc:** một từ đứng yên, từ bên cạnh cuộn dọc trong khung cắt, chốt lò xo nhẹ, không phát sáng (`onuratakanulsy-727727`).
- Tiêu đề trồi từng dòng sau mặt nạ (`josiahthobejane-996664`); chữ viết tay tự vẽ từng nét (`theo-366451`, thư pháp `xxuln1-792047`).
- **Dấu mộc đập xuống, rung nhẹ**; thẻ bay vào nghiêng rồi thẳng, ~1,7 s mỗi thẻ, bộ đếm "06 / 15" kèm thanh 15 đoạn (`theozguratillay-726820`).
- **Lệch bản in** hồng/cam khi chạm, dấu căn bản in ở 4 góc (`yohakujpn-157643`).
- **Chữ đồng hồ cơ:** từng chữ số cuộn dọc khi đổi số (`youssef_aymanc-132916`).

**Số liệu, giải thích** (hợp bản tin nhất)
- **Biểu đồ kiểu báo chí:** màu nhấn chỉ cho đối tượng mới, cái cũ xám; thanh mọc từ trục mảnh, số đếm ở đầu thanh; vào 400–700 ms, lệch ~100 ms; giữ biểu đồ ≥ 2 s; máy đứng yên (`xpaliuha-723201`).
- **Bút dạ quang quét đúng chữ đang đọc** trên trích dẫn nguyên văn; mọi cảnh có dòng NGUỒN (trang, ngày); hai phía được thời lượng ngang nhau; giữ trích dẫn đủ đọc hai lần (`slavaops-132519`).
- **Số liệu đặt trên mặt bàn thật:** khối mọc cao đúng giá trị, số đếm theo; mỗi chèn 3–4 s; số viết theo kiểu nước đó, tức 1.400 chứ không 1,400 (`shiftdeletenet-995553`).
- **Một con số chi phối cả hình và nhạc**; số không kiểm được qua 2 nguồn thì bỏ; đen trắng + một màu đỏ (`ekremdesign-807689`).
- **Zoom vô hạn "bên trong một con số"**, thước độ sâu bên phải có vạch đỏ và tên tầng (`koziii-478491`).
- Mặt số vạch chia mở đầu → thu thành logo chương → vạch xếp thành biểu đồ (`naufaldi-447446`); thói quen cũ bị gạch, cái mới hiện từ chữ xáo trộn (`mr_buzzoni-546174`).

**Tin tức, tài liệu**
- **Kiểu phim tài liệu:** mở bằng một chi tiết lạ rồi tiêu đề lặng; ảnh lưu trữ viền trắng cắt tay, hiện ra từ khối khảm lớn; chú thích góc trên trái: ngày in đậm → tên, tuổi → nghề; số chính cực lớn ở giữa; mờ qua đen dài; **ảnh tĩnh không quá ~8 s**; một tông màu chung (`noahmorris-777176`).
- **Ba lớp trung thực:** còn thật / suy ra / đoán; phần dựng lại dùng nét xanh nhạt rồi trả về bản gốc (`deedydas-207301`). Phần hư cấu ghi nhãn rõ, có nhãn "làm bằng AI" (`original_ngv-049227`, `ceo_of_autism_-372227`).
- **Lộ trình trên bản đồ thật:** nhãn có đường dẫn, góc dưới trái ghi điểm kế tiếp, km, tốc độ; nhãn mờ đi trước khi đụng nhau; đổi tỉ lệ giấu trong cú nâng/hạ máy liền (`EARL_med_tw-210196`). Hợp tin giao thông, lộ trình đoàn.
- **Mốc năm ở góc dưới trái**, một đường máy tiến mãi qua các lần đổi tỉ lệ (`pinkmanakademi-887131`); tiểu sử không dựng mặt người thật, không bịa lời trích, "cảm xúc trước, con số sau" (`yousefrol-513695`).
- Cắt đen ngay trước câu then chốt (`original_ngv-049227`).

**Dựng, cắt**
- Cắt khi đang chuyển động (`pr0mptcat-534382`); với lời nói thì cắt theo câu, không theo phách (`naufaldi-447446`).
- Clip ngắn: 2–2,5 s có một thay đổi (`d4m1n-715292`); phim thương hiệu: cảnh 3–5 s (`shupeiman-615893`).
- Nhịp tăng dần: cắt 0,5–1 s rồi một cảnh dài lặng ở cuối (`chetaslua-588021`).
- **Nối vật tròn:** đẩy máy vào tâm vật này tới khi nó thành vật kế tiếp, khớp cỡ, vị trí, góc xoay (`minlibuilds-196023`).
- Máy quay về đúng chỗ mở đầu (`avenoxai-935986`); kết giả rồi mới vào đoạn cuối thật (`super_nius-038218`).
- Người nói: nhảy cắt xen kẽ khoảng 100% / 108% zoom (`masteroogwgay-097183`).
- **Không hợp tin tức:** nhịp "hype" 0,15–0,45 s mỗi cảnh, chớp 1–3 khung (`tkisrage-511298`); chia đôi màn hình so model.

## Vì sao video top được xem nhiều

1. Tài khoản lớn (claudeai, alexalbert): sức lan của tài khoản, không phải kỹ thuật.
2. So sánh trước/sau cùng một đề bài. Với ATT NEWS: **trước/sau của địa phương** (con đường, cây cầu, trường học).
3. **"Tất cả là code"** + hé lộ cách làm (khung dây, chi tiết bung rời) ở cuối (`emollick-383837`, `aimevzulari-206634`).
4. **Một cú máy liền** qua nhiều tỉ lệ: với ATT NEWS là bản đồ tỉnh → huyện → xã → công trình.
5. **Chủ đề địa phương, tiếng địa phương** đạt nhiều lượt xem so với nhóm tầm trung.
6. Câu móc trong 1–2 giây đầu; cảm xúc thay cho giải thích.

## Bảng hiệu ứng dùng được cho bản tin

| Hiệu ứng | Làm bằng code | Ví dụ |
|---|---|---|
| Thước tỉ lệ khi zoom | Zoom theo thang log; độ dài thước = đơn vị/tỉ lệ; nhãn nhảy đơn vị | `claudeai-949001` |
| Bộ đếm sự kiện / chương | "06 / 15" + thanh đoạn; nhãn chương trên thanh trên: chưa tới mờ, đang chiếu đỏ, xong vàng | `theozguratillay-726820`, `hiro_panketing-831181` |
| Hé lộ khung dây | Khớp góc hình thật → mờ chéo sang nét viền trắng → khung đỏ + đường dẫn + nhãn mono | `d4m1n-715292` |
| Bản vẽ mọc thành công trình | Lưới xanh → mặt bằng nét trắng → khối bay vào chốt, nảy nhẹ; xanh băng sang đá ấm | `makeai_ceo-573596` |
| Chi tiết bung rời rồi lắp lại | Nội suy từ vị trí bung về gốc theo thứ tự, kèm số đếm | `aimevzulari-206634` |
| Nhãn ghim | Đường dẫn bám điểm 3D chiếu ra màn hình, mờ khi sắp đụng nhau | `EARL_med_tw-210196` |
| Parallax 2.5D ảnh tĩnh | Tách 3 lớp, mỗi lớp trôi tốc độ khác (đã có `may-quay-anh`) | `realRORBC-819391` |
| Bụi lơ lửng, hạt film, vignette, một tông màu | Phủ cả phim để clip khác nguồn ăn khớp | `realRORBC-819391`, `noahmorris-777176` |
| Hiệu ứng tư liệu cũ | Hạt bạc, khung rung nhẹ, lóa, viền màu lệch | `hridyaagrawal-082203` |
| Ảnh hiện từ khối khảm | Ô to giảm dần về 1 px; ảnh nhạy cảm giữ ô (che mặt) | `noahmorris-777176` |
| Mép rèm lướt qua ống kính | Tấm mờ tiền cảnh trượt ngang làm chuyển cảnh | `theo-366451` |
| Ngày sang đêm không cắt | Nội suy màu trời, bật dần đèn, máy vẫn chạy | `mrtacticalx-452937` |
| Lao từ trên cao xuống địa phương | Nhòe hướng tâm khi xuyên mây | `greybtc-212174` |
| Quét trước / sau | Mặt nạ quét ngang, cảnh cũ tan thành vệt | `greybtc-212174` |
| Khối cầu quá khứ trong hiện tại | Vòng tròn mép sáng chứa cảnh "ngày xưa" | `maymunakli-461545` |
| Dải 4 mùa / 4 thời điểm | Các dải dọc mỗi dải một thời điểm, chủ thể liền qua đường biên | `vikktorrrre-824049` |
| Mực loang, chữ tự viết | Mực loang lộ cảnh; nét bút khép thành vòng | `xxuln1-792047` |
| Ánh sáng quét bề mặt / viền logo | Dải sáng lướt qua thân vật; vệt lóe trên viền logo | `pr0mptcat-534382` |
| Vệt sáng nối về trung tâm | Đường mạch mảnh, xung chạy về tâm rồi tắt ~1 s | `hancore_linux-673070` |
| Viền nhãn dán | Viền trắng quanh người/vật đã tách nền + bóng mềm | `realRORBC-819391` |
| Lóa sáng vừa phải, DOF | Hậu kỳ ngưỡng sáng; mất nét tiền/hậu cảnh | `envoldev-533202`, `rezait00-976608` |

**Luật kênh vẫn áp dụng:** tiếng đồ họa ATT NEWS chỉ giữ laser (phiếu chốt); không phủ mảng tối che hình; chữ không che mặt; không dựng mặt người thật bằng AI.

## Nên soi từng khung trước khi dùng thông số

`noahmorris-777176` (phim tài liệu), `slavaops-132519` (trích dẫn + nguồn), `xpaliuha-723201` (biểu đồ báo chí), `shiftdeletenet-995553` (bản tin: ident 2 s, số liệu 3D), `EARL_med_tw-210196` (bản đồ lộ trình), `realRORBC-819391` (ảnh tĩnh 2.5D), `greybtc-212174` (từ trên cao xuống, quét trước/sau), `koziii-478491` (zoom trong con số), `deedydas-207301` (ba lớp trung thực), `ekremdesign-807689` (một con số), `onuratakanulsy-727727` (chữ máy đánh bạc), `minlibuilds-196023` (nối vật tròn).
Video nằm trong `assets/videos/` của kho gốc. Muốn soi thì tải riêng từng file vào `Desktop\video\hoc-<ten>.mp4`, chỉ để học, rồi chạy `rea-video` offline (xem `quy-trinh-video-tham-khao.md`).
