# Quy trình kỹ từng khâu: đạt hết rồi mới dựng

Áp dụng cho **mọi video** dựng từ kho clip thô. Lý do: video "Dấu ấn 2026" (26/12/2026) dài 5:23 mà mất hơn 10 tiếng,
vì cảnh lặp, cảnh rung, giọng sai chỉ lộ ra **sau khi ghép**, sửa chỗ nào cũng phải dựng và ghép lại.
Người dùng yêu cầu (27/12/2026): *"rà cắt ghép các cảnh theo kịch bản, lựa cảnh đẹp, không có cảnh lặp, luôn làm kỹ,
soi kỹ cảnh lặp, rung... rồi mới dựng, và nghiêm túc thực hiện"*.

**Khâu trước chưa đạt thì không sang khâu sau.** Không báo "đạt" khi chưa có số đo hoặc chưa mở ra xem.

| Khâu | Làm gì | Đạt khi |
|---|---|---|
| 1. Kịch bản | Chuẩn hóa lời đọc bằng `chuan_loi.py`: số, ngày, viết tắt thành chữ; chẻ câu dài thành vế dưới 100 ký tự; từ khó đọc ghi vào `cach-doc.txt` | Máy ra `ĐẠT`, người dùng duyệt lời |
| 2. Xem kho clip | Xem **hết** clip thô, ghi khúc đẹp (giây vào–ra), clip nào có phụ đề cũ, clip nào người dùng bắt buộc dùng. File người dùng gửi: kiểm là phim hay ảnh, không đoán | Có danh sách khúc đẹp |
| 3. Chọn cảnh theo lời | Mỗi câu một cảnh **đúng ý câu đó**, chọn khúc đẹp nhất. Mỗi khúc chỉ dùng một lần. Thiếu cảnh thì dùng đồ họa hoặc hỏi, không lấy cảnh không liên quan | Bảng câu ↔ cảnh đủ mọi câu |
| 4. Giọng | Đọc từng câu, nghe chép lại (whisper) so kịch bản; câu nào sai sửa câu đó. Nghe lại trên bản trộn nhạc | Mọi câu khớp lời |
| 5. **Soi cảnh** | `khuon.py soi <dự án>`: lặp, rung, hết clip. Rồi **mở `thu/soi-canh.jpg` xem mắt từng khúc**: mặt bị cắt, người phía sau làm điều kỳ, phụ đề cũ, cảnh xấu | Máy ra `SOI: ĐẠT` và đã xem bảng ảnh |
| 6. Xem khung | `khuon.py khung` mỗi cảnh một khung: chữ không che mặt, không đè nhau, giữ khung gốc | Đã xem hết khung |
| 7. Duyệt nháp | `khuon.py nhap` (ghép thẳng clip thô, trước khi dựng; dự án không dùng khuôn: `phieu_chot.py nhap`): người dùng xem cả phim bản nháp, gom góp ý **một lượt** | Người dùng đồng ý |
| 8. Dựng, ghép | Dựng một lần, ghép một lần | Giải mã trọn, không lỗi |
| 9. Kiểm bản thật | Lặp, rung, đứng hình, tiếng lạ trên file đã ghép, **trước** khi gửi | Có số đo từng mục |

## Hai cổng và chốt dừng (28/12/2026)

Video "Dấu ấn 2026" đã duyệt phiếu đầu, nhưng bản nháp chưa ai duyệt, bảng chấm trống, mà file vẫn ra Desktop.
Từ nay máy chặn ngay trong lệnh, mở phiên ở thư mục nào cũng vậy:

- **Cổng 1:** `khuon.py dung | tron | ghep | tat-ca` không chạy khi `chot.json` chưa có hoặc người dùng chưa duyệt.
- **Cổng duyệt mẫu** (28/12/2026): `khuon.py dung | tron | ghep | tat-ca` cũng không chạy khi người dùng chưa duyệt gói mẫu.
  Video gia cố đê dựng xong cả phim mới đưa nghe giọng, phải đọc lại 24 câu và dựng lại 20 cảnh.
  1. Làm mẫu: giọng 10–30 s đọc từ **chính kịch bản này**; tiêu đề, thẻ, banner đặt trên **khung hình thật**; bảng cảnh đã chọn.
  2. `phieu_chot.py mau <dự án> --giong … --tieu-de … --the … --banner … --hieu-ung … --bang-canh … --diem 9 --yeu "<chỗ yếu nhất>"`
     (video không có tiêu đề, thẻ hay banner thì ghi `khong`), rồi gửi người dùng và **chờ**.
  3. `phieu_chot.py duyet-mau <dự án> "<nguyên văn lời họ>"`. Lời kiểu "giữ giọng đó" khi chưa nghe mẫu **không** tính là duyệt.
  4. Đổi giọng (cả trong Excel), kiểu chữ, banner, hoặc sửa file mẫu thì lời duyệt hết hiệu lực, phải gửi lại.
  Máy không biết lời duyệt có thật hay không: tự ghi thay người dùng là vi phạm luật.
- **Cổng 2:** giao video chỉ bằng `phieu_chot.py xuat <dự án>`. Lệnh này đòi bản nháp đã duyệt, bảng chấm đủ và đạt,
  soi cảnh đạt và khớp lịch đang dùng, file chưa đổi sau khi chấm. Không tự chép `.mp4` ra Desktop bằng lệnh khác.
- **Sửa quá 2 lần thì dừng:** mỗi lần một chỗ bị lỗi, ghi `phieu_chot.py sua <dự án> "<chỗ>" "<lỗi>"`. Sửa 2 lần vẫn lỗi
  thì máy khóa dựng và giao: nêu nguyên nhân, đưa lựa chọn, người dùng chọn rồi ghi `phieu_chot.py quyet` bằng nguyên văn lời họ.
- Người dùng tự bấm nút trong cửa sổ là người quyết: máy chỉ **nhắc** mục còn thiếu. Cờ `--nguoi-bam` dành riêng cho cửa sổ đó,
  trợ lý AI không được dùng.
- Dừng hỏi ngay khi: thiếu dữ liệu, vượt quyền được giao, hoặc thấy kế hoạch đã duyệt không còn đúng.

## Máy chặn gì, mắt phải xem gì

- `khuon.py dung` tự soi và **từ chối dựng** khi còn lỗi. Đổi cảnh sau khi soi thì phải soi lại; sửa chữ, sửa tiếng thì không.
- Lặp = hai cảnh rõ lấy cùng clip, chồng nhau hoặc cách nhau dưới 1 giây. Khác clip hoặc cách xa mà hình giống từ 0,80 trở lên
  (máy quay đứng yên, cùng một chỗ) cũng là lặp. Nền mờ sau thẻ trùng cảnh khác chỉ nhắc.
- Rung = từ 1,5 px trở lên trên khung rộng 320 (khoảng 9 px ở 1920), đo từng khúc sẽ dùng. Lia máy đều không tính. Flycam có thể bị báo nhầm: xem lại khúc đó rồi hỏi người dùng.
- Chỉ dùng `--cho-qua` khi **người dùng đã xem và đồng ý giữ**; không tự cho qua để dựng cho nhanh.
- Máy không biết cảnh đẹp hay xấu, đúng ý câu hay không, người trong nền làm gì. Các việc đó phải xem bảng ảnh.

## Chuẩn hóa lời đọc

`chuan_loi.py` nằm trong skill `tan-giong-doc-ban-tin`. Cả `khuon.py giong` (nút Đọc giọng) và `scripts/doc_giong_nhe.py`
tự chạy nó và **không đọc** khi còn chữ số, chữ viết tắt, ký hiệu hoặc vế quá dài. Kịch bản gốc và phụ đề giữ nguyên.

- Đổi được: `40%`, `74,2`, `9-10%`, `22-5-2026`, `2.215 ha`, `UBND`, `lần thứ XIV`, `quý I`.
- Máy không đoán, bắt sửa tay: `15/15` ("mười lăm trên mười lăm"), `đồng/người/năm`, `OCOP`.
- Từ riêng, tên riêng máy đọc sai: thêm một dòng vào `cach-doc.txt` cạnh kịch bản, dạng `OCOP = ô cốp`.
- Chuẩn hóa đạt chưa có nghĩa là đọc đúng: vẫn phải nghe chép lại từng câu ở khâu 4.

## Luật hình đã chốt

- Phim để động, tốc độ thường. Chỉ ảnh thật mới zoom. Flycam giữ như gốc.
- Clip cũ có phụ đề: **xóa phụ đề, giữ nguyên khung**, không phóng to để cắt.
- Thay cảnh thì chỉ thay cảnh, không đọc lại giọng.

## Khi không nên áp dụng nguyên bảng

Sửa một chữ hoặc một câu tiếng trong video đã duyệt: chỉ làm lại khâu liên quan và khâu 9.
