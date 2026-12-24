# Học từ blotato/contentskills (MIT)

Nguồn: <https://github.com/blotato/contentskills>. Học ngày 24/12/2026, chỉ đọc phần chữ (luật, skill, theme editorial/newsprint), **không cài**.
Mỗi ý ghi file:dòng trong repo gốc. Chữ viết tắt: VR = `docs/VIDEO-RULES.md`, REF = `docs/REFERENCE.md`,
MV = `skills/make-video`, QC = `skills/quality-check`, EFD = `skills/edit-first-draft`, SD = `skills/sound-design`,
AG = `skills/apply-graphics`, RE = `skills/reverse-engineer`, VH = `skills/viral-hooks`,
ED = `library/themes/editorial/RULES.md`, NP = `library/themes/newsprint/RULES.md`, BT = `docs/BUILDING-A-THEME.md`.

Mọi con số là số **ghi trong repo**, chưa đo trên video của kênh. Phần lớn luật viết cho video dọc 9:16;
riêng EFD, SD, AG viết cho video ngang 16:9 dài. Repo không có vùng an toàn cho bản 16:9 phát sóng,
không có giới hạn số chữ mỗi dòng phụ đề, không có luật cho tiếng thật hiện trường.

## 1. Những thứ nên dùng ngay

| Luật | Con số | Nguồn | Kênh mình dùng thế nào |
|---|---|---|---|
| Không cắt chỉ theo transcript | Quét âm thanh: khoảng hở ≥ 0,3 s và đoạn gần im ≥ 0,26 s, rồi siết xuống 0,15 s. Cuối câu đợi 80 ms ở mức nền, chừa ≥ 120 ms sau từ cuối. Từ lặp thì giữ lần sau | EFD:16-71 | Khi cắt lời phỏng vấn, MC: cắt theo độ to, transcript chỉ để tham khảo. Quét lại tới khi sạch |
| Không cảnh nào đứng yên lâu | Không gì mới quá 3 s là lỗi; chỉ người nói quá 4 s là lỗi; không gì chuyển động ≥ 2 s là cảnh báo | VR:304-305, QC:53, AG:42, AG:50 | Ảnh tĩnh dài > 3 s phải có zoom chậm hoặc máy quay 2.5D (`may-quay-anh`) |
| Không lặp loại cảnh | Không để một loại cảnh chạy 3 lần liền. Hai cảnh kề nhau phải khác bố cục, cỡ, màu hoặc hướng | VR:275-276, VR:334-335 | Bổ sung cho `kiem_lap_canh.py` (hiện chỉ bắt cảnh trùng hình) |
| Một clip tối đa ~2 lần | Cùng một clip hoặc một tài liệu xuất hiện tối đa khoảng 2 lần mỗi video | AG:107 | Khớp luật không lặp cảnh của kênh |
| Nhạc nền dưới giọng ~18 dB | Thấp hơn 12–14 dB bị chê to; từ 20 dB trở lên thì như không có nhạc. Trên bất kỳ 3 s lời nào nhạc cũng cách giọng ≥ 16 dB. Không để nhạc to dần trong một đoạn | SD:25-26, SD:64 | Thêm vào bước trộn: đo chênh giọng/nhạc, không chỉ đo tổng −14 LUFS |
| Đạt −14 LUFS mà không hụt | `loudnorm` hai lượt trên giọng thô bị hụt (~−14,7). Dùng `volume=<G>dB,alimiter=limit=0.71:attack=5:release=80:level=false`, đo `ebur128=peak=true`, chỉnh G tới khi lệch ≤ 0,2 LU | AG:233 | Thử khi `video_qa.py` báo lệch độ to |
| Tiếng hiệu ứng thưa | Hai tiếng không cách nhau dưới 0,25 s; trung bình 1 tiếng mỗi 1,5–2 s; thấp hơn giọng 14–22 dB; whoosh đặt 0,12 s trước điểm cắt | VR:514-532 | Kênh đã chốt "tiếng đồ họa chỉ laser": chỉ lấy luật khoảng cách và mức to |
| Kiểm nhanh trên bản nhỏ | Xuất 960x540, 20 fps. Đo độ khác khung của vùng thẻ trong 45–92% thời lượng mỗi lớp đồ họa (gần 0 = đứng hình). Chạy thêm `blackdetect`, `freezedetect` | AG:55-64 | Nhẹ máy, hợp luật "một việc nặng một lúc" |
| Lỗi nháy 1 khung ở chỗ nối | Xem khung ngay trước và sau mỗi mép lớp đồ họa. Hai thẻ toàn màn hình kề nhau: thẻ đầu chỉ mờ ra, thẻ sau chỉ hiện vào, hai đoạn chạm nhau | AG:55, AG:64 | Thêm vào danh sách soi khung trước khi giao |
| Mở tờ ảnh kể cả khi đạt | Máy báo đạt vẫn phải xem tờ ảnh tổng để tìm lỗi máy không thấy. Sau 5 vòng chưa đạt thì dừng, đưa 2–3 lựa chọn | QC:26-33 | Khớp cổng giao ≥ 9 của kênh |

## 2. Ngưỡng bộ kiểm chất lượng của họ (để so với `video_qa.py`)

| Mục | Lỗi khi | Nguồn |
|---|---|---|
| Phụ đề che mặt | Che > 3% khung mặt ở bất kỳ khung nào | QC:39 |
| Phụ đề đè đồ họa | > 8% diện tích phụ đề | QC:43 |
| Nghe lại bản cuối | Lệch với phụ đề > 8% | QC:45 |
| Cỡ chữ phụ đề | < 28 px là lỗi, < 34 px là cảnh báo (khung 1080x1920) | QC:47 |
| Tương phản phụ đề | < 3:1 là lỗi, < 4,5:1 là cảnh báo | QC:48 |
| Đồ họa che mặt | > 25% mặt trong ≥ 0,5 s là cảnh báo | QC:49 |
| Âm thanh | Thấp hơn mức chuẩn > 7 LU hoặc cao hơn > 4 LU là lỗi; true peak > −0,5 dBFS, dải độ to > 10 LU, ngừng > 1,5 s là cảnh báo | QC:52, REF:572 |
| Phụ đề ở lâu | Còn hiện ≥ 1 s sau khi hết lời là cảnh báo | QC:46 |

Kênh mình chưa đo tương phản chữ và chưa đo phần trăm che mặt: đây là hai chỗ nên thêm vào bộ kiểm khi có dịp.

## 3. Mở đầu hợp với tin nghiêm túc

- Có thứ **thật** trên màn hình trước 0,5 s; khung đầu không được trống (AG:41, ED:104).
- Phép thử tắt tiếng: ý chính có hiểu được trong 1 giây trên điện thoại khi tắt tiếng không (VR:256-257).
- Từ mạnh nhất đứng đầu; bỏ "Vâng", "Hôm nay xin giới thiệu" (VH:57-66, VH:271-276).
- Cụ thể hơn chung chung: số thật, tên thật, khoảnh khắc thật. Một câu mở đầu chỉ một ý (VH:271-276).
- Khi nói về văn bản, bài báo: chiếu đúng văn bản đó, tô đúng câu, giữ tên nguồn trên màn hình (VR:341-359).

## 4. Học phong cách một video mẫu (bổ sung cho `quy-trinh-video-tham-khao.md`)

1. Tờ ảnh: cả video 2 khung/giây (`fps=2,scale=270:-1,tile=6x4`); 3 s đầu 10 khung/giây; mọi điểm cắt `select='gt(scene,0.3)'` (RE:66-70).
2. Đo: số cắt mỗi giây, độ dài cảnh trung vị, số từ mỗi giây, lúc từ đầu tiên vang, đoạn đứng yên dài nhất (RE:56-61).
3. Ghi **mọi** khung theo thứ tự có giờ trước khi tóm tắt (RE:77-78).
4. Đối chiếu bản mình: số cú đổi hình mỗi giây và đoạn đứng yên dài nhất lệch mẫu không quá khoảng 20% (RE:149-152).
5. Chỉ lấy đặc điểm chung (màu, cảm giác chữ, nhịp); không lấy hình, logo, nhạc, đồ họa dạng file của người khác (VR:416, RE:134-135).

## 5. Kỹ thuật thẻ tin (editorial, newsprint): chỉ học kỹ thuật

- Một màu nhấn mỗi cảnh; các màu phụ chỉ là sắc nhạt của chính màu đó (NP:129, ED:6-7).
- Tô sáng đúng 1 từ hoặc cụm mỗi dòng, không bao giờ hai chỗ (AG:170).
- Tiêu đề lớn ít nhất gấp 5 lần dòng chữ nhỏ phía trên; các phần hiện cách nhau 0,1–0,2 s (ED:88-90).
- Mỗi ý một vật thể nói được ý khi tắt tiếng: con số thành tờ hóa đơn, hạn chót thành lịch xé trang, trước/sau thành công tắc lật (NP:137-140, AG:46).
- Vật thể vào có độ nảy, đáp trong 0,3–0,45 s; không mờ dần phẳng (NP:132).
- Một nền chạy suốt, giống hệt qua điểm cắt; không mờ ra rồi hiện lại (ED:71-72).
- Hàm vẽ chỉ phụ thuộc thời gian t, không random, không Date.now (BT:44-47); khớp HyperFrames.

## 6. Vòng duyệt: ý hay mình chưa có

- Ghi chú chia loại **Sửa / Cắt / Giữ / Hỏi**; "Hỏi" thì trả lời, không sửa (MV:388-391).
- Gom hết ghi chú rồi sửa một lượt; chỉ dựng lại đoạn bị góp ý (VR:80-96).
- Giữ mọi phiên bản (`v1`, `v2`…), không ghi đè; bản cuối chỉ người dùng chốt (VR:99, VR:117-119).
- Duyệt tự mất hiệu lực khi kịch bản dựng đổi sau khi duyệt (VR:171-172). Phiếu chốt của kênh đã làm việc tương tự cho file video.
- Tách "gu lâu dài" ("phụ đề to quá" cho mọi video) khỏi sửa một lần: hỏi một dòng, đồng ý thì ghi vào bài học (VR:428-433).

## 7. Không dùng cho kênh tin

| Thứ trong repo | Vì sao |
|---|---|
| Mẫu mở đầu giật tít: Contrarian, Secret, Urgency/FOMO, "dừng lướt ngay" (VH:92-265) | Không hợp tin nghiêm túc |
| "≥ 1/2 số cảnh là hình vẽ giải thích" (VR:183-187) | Bản tin dùng cảnh thật; chỉ áp dụng cho thẻ số liệu |
| Clip AI minh họa, 6–10 cái mỗi video (AG:70-71) | Tin thật không dùng hình AI cho sự kiện |
| Meme, tiếng "boom", dừng nhạc 3 s (AG:102, SD:29) | Không nghiêm túc |
| Nhạc hồi hộp trả phí mỗi đoạn một bài (SD:22-24) | Dễ thành giật gân; chỉ học số mức |
| Theme hyper: giọng 1,3x, cảnh 0,48 s (ED:119) | Quá nhanh, tăng tốc giọng làm sai lời |
| Tải bài đăng để chiếu trong video (AG:69) | Trái `source_policy.json`: chỉ được tải để học |
| Riser ở mọi chương (AG:97, AG:204) | Kênh đã chốt tiếng đồ họa chỉ laser |
| Vùng an toàn 220/450/64 cho bản 16:9 | Chỉ đúng cho bản 9:16 |
| Đăng bài qua Blotato, giọng Kokoro/ElevenLabs, theme gta6 | Công cụ của họ; theme gta6 dùng hình thương hiệu người khác |
