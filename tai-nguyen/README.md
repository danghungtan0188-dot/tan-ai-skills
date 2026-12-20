# Sổ tài nguyên chung và bộ lọc LUT

## 1. Sổ tài nguyên (`so_tai_nguyen.py`)

Một file `tai-nguyen.json` liệt kê mọi kiểu đang có trong repo, chia 8 nhóm như CapCut: chữ, sticker, hiệu ứng, chuyển cảnh, phụ đề, bộ lọc màu, chỉnh màu, mẫu video. Mỗi mục có tên, mô tả, thẻ tìm kiếm, file nguồn, giấy phép, lệnh dùng và ảnh xem thử (nếu có).

Số lượng được đếm từ chính các file dữ liệu (kieu.json, mau.json, chuyen_canh.py, danh-muc.json…), nên luôn khớp repo. Script chỉ đọc file, không chạy code của skill, không cần mạng.

```powershell
python tai-nguyen/so_tai_nguyen.py --ds                  # đếm theo nhóm
python tai-nguyen/so_tai_nguyen.py tim "tin nóng"        # tìm, có dấu hay không dấu đều được
python tai-nguyen/so_tai_nguyen.py tim am --nhom loc-mau
python tai-nguyen/so_tai_nguyen.py --dung                # dựng lại sau khi thêm kiểu mới
python tai-nguyen/so_tai_nguyen.py --kiem                # file có khớp repo không (test chạy lệnh này)
```

Thêm kiểu mới vào skill → chạy `--dung` → commit cả `tai-nguyen.json`. Test `test_so_tai_nguyen.py` báo lỗi nếu quên.

## 2. Bộ lọc LUT (`ap_lut.py`)

20 LUT tự làm (giấy phép CC0, không tải của ai): tự nhiên, tươi rực, bản tin, ấm, lạnh, nắng chiều, đêm xanh, điện ảnh teal-cam, tài liệu, phim cũ, hoài niệm, đen trắng (2 kiểu), tương phản cao, mềm sáng, chân dung, phong cảnh, món ăn, u trầm, mùa xuân. Bảng so sánh: [lut/xem/bang.jpg](lut/xem/bang.jpg).

- Công thức nằm trong `lut/cong-thuc.json` (chuỗi lọc màu ffmpeg). `--tao` đổi mỗi công thức thành file `.cube` 25×25×25 dùng được cả trong Premiere, DaVinci, CapCut.
- File `.cube` không lưu trong git (mỗi file ~0,4 MB). Lần đầu dùng sẽ tự tạo lại; kết quả lần nào cũng giống nhau.
- `--manh 0..1`: trộn ảnh gốc với ảnh đã lọc, như thanh "cường độ" của CapCut.

```powershell
python tai-nguyen/ap_lut.py --ds
python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut dien-anh --manh 0.7 --xem   # chạy khô: chỉ in lệnh
python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut dien-anh --manh 0.7
python tai-nguyen/ap_lut.py anh.jpg ra.jpg --lut nang-chieu
python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut D:/luts/cua-toi.cube         # LUT ngoài
python tai-nguyen/ap_lut.py --bang lut/xem/bang.jpg --nguon anh-that.jpg     # so sánh trên ảnh thật
```

Chạy nhẹ: ffmpeg `-threads 2`, x264 `faster`. Không ghi đè file vào.

**Kiểm:** test so màu sau LUT với bộ lọc gốc (lệch trung bình dưới 2,5/255), kiểm `--manh`, thứ tự `.cube`. **Chưa kiểm** trên video thật của kênh; bảng xem thử dùng ảnh thử tự vẽ.

**Thêm LUT tải về:** chưa có. Chỉ thêm khi người dùng đã duyệt nguồn, và nguồn đó có giấy phép cho dùng thương mại; ghi nguồn và giấy phép vào sổ.
