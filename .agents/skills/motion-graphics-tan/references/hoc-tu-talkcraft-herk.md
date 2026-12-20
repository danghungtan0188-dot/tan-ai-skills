# Học từ Video Talkcraft và Herk Edit Kit (20/12/2026)

Đọc tài liệu công khai của hai bộ công cụ dựng video bằng AI được nhiều sao trên GitHub, rút ra luật dùng được cho video ATT NEWS. **Chỉ học ý, viết lại bằng lời mình, không chép code hay thẻ của họ.**

| Nguồn | Giấy phép | Cách dùng ở đây |
|---|---|---|
| Video Talkcraft (Vincentwei1021/video-talkcraft) | PolyForm Noncommercial: cấm dùng thương mại | Chỉ học nguyên tắc bố cục, không cài, không chép thẻ |
| Herk Edit Kit (nateherkai/herk-edit-kit) | Không ghi rõ | Chỉ học sổ tay dựng (con số đo được), không cài |

Không cài vào repo: cả hai cần bộ Node riêng khoảng 760 MB, máy mình dễ quá nhiệt, và repo đã có HyperFrames, Remotion, `may_quay.py`, `bo_chu.py`, `look.py` làm được phần lớn việc tương tự.

## 1. Mỗi lời góp ý thành một luật

Herk Edit Kit tốt lên vì mỗi lần người dùng chê ("phụ đề trắng trên nền sáng không đọc được", "cảnh nào cũng phải chuyển động") đều được viết thành luật, phép kiểm hoặc sửa script, để không phải nói lại lần hai. Repo mình đã làm đúng việc này bằng `rut-kinh-nghiem` và lessons; giữ thói quen: **sửa video xong thì sửa luôn skill**.

## 2. Nhịp video ngắn 9:16 (đo trên 27 reel của Herk, dùng làm điểm xuất phát, không phải luật cứng)

- Lời bắt đầu trong 0,1 s đầu; hết lời là hết video, không thẻ mở và thẻ kết thừa.
- Khoảng lặng giữa các cụm dưới khoảng 0,2 s; nhịp tự nhiên sau dấu phẩy, sau "Thứ nhất," giữ 0,2–0,4 s. **Không tăng tốc giọng.**
- Cắt **giữa các cụm hơi**, không cắt bên trong một cụm. Bỏ từ đệm chỉ khi hai bên nó đều có khoảng lặng.
- Mỗi cảnh trung bình 1,1–1,4 s, không cảnh nào quá khoảng 2,8 s; cú cắt đầu rơi ở 0,6–1,0 s, đúng chữ mạnh đầu tiên.
- Câu liệt kê: mỗi mục một cảnh.
- Bố cục: chia đôi (hình minh họa trên, người nói dưới) 30–42% thời lượng, hình minh họa toàn khung 50–55%, cận mặt nhấn mạnh 5–15%. Người nói không vắng mặt quá khoảng 3,5 s.

Với bản tin, phóng sự dài của đài: nhịp chậm hơn, nhưng hai luật "cắt giữa cụm hơi" và "không tăng tốc giọng" vẫn giữ.

## 3. Hình minh họa (B-roll)

Thứ tự ưu tiên: cảnh quay thật của đúng thứ được nói → quay màn hình thật, phóng vào chỗ đang nói, có con trỏ → giao diện mô phỏng (ghi nhãn "ví dụ") → video AI. Ảnh tĩnh phải có chuyển động (dùng `may_quay.py` hoặc skill `may-quay-anh`).

- Không bịa số liệu, kết quả để minh họa.
- Trang web thu nhỏ cả trang thì không đọc được: cắt sát cụm chữ và tô sáng đúng lúc nói.
- Giao diện nhỏ trôi giữa khoảng trống là dấu hiệu "dựng bằng AI": phóng cho đầy ô.
- Mỗi cảnh minh họa chỉ dùng một lần trong một video.

## 4. Phụ đề

- 1–3 chữ một cụm, tách theo cụm nghĩa; hiện sớm 2 khung trước chữ được nói; đổi cụm bằng cắt gọn, không nảy.
- **Một kiểu cho cả video** (ví dụ cùng một hộp tối viền mảnh); trộn phụ đề có hộp và không hộp trông rẻ tiền.
- Tô màu 25–45% số cụm, tô cả cụm: đỏ cho cái sai, cái mất; xanh ngọc cho khái niệm; xanh lá cho hành động, kết quả.
- Không bao giờ chữ trắng trên nền sáng: đo điểm ảnh phía sau.
- Không đè miệng, cằm, nhất là giây đầu; soi từng khung trong 2,5 s đầu.

## 5. Âm thanh

- Nhạc nền thấp hơn giọng khoảng 11 dB (9–14 dB), tự hạ khi có lời.
- Tiếng động đi theo **chuyển động nhìn thấy được**, không phải mỗi cú cắt một tiếng. Bảng tiếng mềm: gõ nhẹ, click khô, giấy, gió. Tránh tiếng laser, tiếng "bụp" tụt cao độ: nghe rẻ tiền.

## 6. Bố cục chữ và thẻ (nguyên tắc của Talkcraft, số cho khung 1920×1080)

- Lề an toàn 96 px bốn phía; chữ cách mép dưới 64 px là **dính mép** (lỗi).
- Lưới 12 cột; mép trái các phần tử cùng nhóm thẳng một đường, canh theo **mép chữ thật**, không theo mép hộp.
- Khoảng cách chỉ dùng các bậc 8, 16, 24, 32, 48, 64, 96, 160. Thứ bậc: lề ngoài ≥ khoảng giữa các nhóm ≥ khoảng trong nhóm. Ngược lại (trong rộng, ngoài chật) là lỗi.
- Cỡ chữ: tiêu đề lớn 96–120, tiêu đề cảnh 64–72, phụ đề 44, mục danh sách 40–44, chú thích 28–32; **nhỏ nhất 28**. Chữ lớn so với chữ thường ít nhất 2:1.
- Có người trong hình: nhóm chữ đặt ở nửa đối diện (tâm x = 480 hoặc 1440), không bao giờ vào vùng mặt. Khớp với luật cũ của repo về chữ không che mặt.
- Hai khối không được chồng lên nhau, trừ phụ đề, nhãn đè lên hình minh họa.
- Chữ tràn: **bớt chữ trước, rồi xuống dòng, cuối cùng mới thu cỡ chữ**. Tràn hơn 160 px thì đổi bố cục, đừng chỉnh lề cho vừa.
- Ba ý song song khi người nói vẫn trong hình: hiện từng ý theo lời, khoảng 0,6 s một ý; người luôn có mặt; nhãn to (≥ 52 px).

## 7. Chống "trình chiếu PowerPoint"

- Mỗi cảnh có một đường máy rất chậm (đẩy vào hoặc kéo ra), không có khung đứng chết. Repo có sẵn: `may_quay.py` (skill `hieu-ung-video`), `look.py` dò đoạn đứng im.
- Câu chỉ có chữ phải kèm một hình nét đơn giản (biểu tượng, hộp, mũi tên). Có thể dùng các kiểu "chữ kèm vật" trong `bo_chu.py`.
- Mỗi câu nói phải có ít nhất một thay đổi nhìn thấy được.

## 8. Kiểm trước khi giao

- Ghép ảnh chụp khung thành bảng 3×4 để xem cả video một lượt, đỡ tốn công hơn xem từng ảnh.
- Kiểm máy xong thì một vòng xem độc lập, sửa lỗi nặng rồi giao; hỏi người dùng có xem tiếp không, tối đa 3 vòng.
- Bảng kiểm bố cục 9 điểm: dính mép · khoảng cách ngược · không thẳng lề · nhóm lệch tâm hơn 48 px (khi không có người) · khung khoanh không ôm chữ (lệch > 8 px) · chữ dưới cỡ tối thiểu · hai khối chồng nhau · các mục cùng nhóm cùng màu nền · thu nhỏ còn 390 px chiều ngang thì không đọc được.
