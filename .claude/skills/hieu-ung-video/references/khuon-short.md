# Khuôn video ngắn 9:16 (4 phong cách)

Một lệnh nối các công cụ có sẵn của repo thành một video ngắn dọc hoàn chỉnh. Agent không phải dựng lại từ đầu mỗi lần, nên đỡ tốn token và kết quả ổn định.

```
python skills/hieu-ung-video/scripts/khuon_short.py --ds
python skills/hieu-ung-video/scripts/khuon_short.py vao.mp4 -o ra.mp4 --phong-cach ban-tin-dai --tu 5 --den 40 \
    --tieu-de "TIN NÓNG|TRIỀU CƯỜNG DÂNG CAO" --banner "TIN TỨC|AN THẠNH THỦY: GIA CỐ BỜ BAO" \
    [--nhac nhac.mp3] [--kich-ban loi.txt] [--tu-khoa "triều cường,bờ bao"] [--anh-kiem kiem.jpg] [--xem]
```

## 4 phong cách

| Phong cách | Hợp khi | Màu (LUT) | Phụ đề | Tiêu đề | Banner |
|---|---|---|---|---|---|
| `ban-tin-dai` | Tin ngắn của đài xã | ban-tin, tu-nhien | ban-tin-hop, to-tu-vang | tin-nong, thong-bao, tam-diem | tin-xa (navy/đỏ/lá) |
| `mc-ke-chuyen` | Một người nói trước máy | chan-dung, am, mem-sang + **mờ nền** | karaoke-vang, nay-tu, to-tu-do, danh-dau | tai-sao, hap-dan, can-2, chia-khoa | phat-bieu |
| `phong-su-que-huong` | Phóng sự đời sống, cảnh quê | nang-chieu, phong-canh, tai-lieu | tai-lieu, mo-dan | que-huong, view-song, oc-dao, tinh-hoa | phong-su |
| `tuyen-truyen-trang-trong` | Thông báo, tuyên truyền | ban-tin, tu-nhien | ban-tin, ban-tin-hop | thong-bao, tam-diem, vinh-danh, an-toan | tin-xa đỏ |

Bảng nằm ở `assets/khuon-short/phong-cach.json`. Thêm phong cách: thêm một mục vào file này. Test `tests/test_khuon_short.py` kiểm mọi kiểu đều có thật.

## Các bước

| # | Bước | Công cụ | Ghi chú |
|---|---|---|---|
| 1 | cắt | ffmpeg | video dọc thì đưa luôn về 1080×1920; clip không tiếng thì thêm tiếng câm (bước kiểm sẽ báo) |
| 2 | khung | `khung_doc.py` | chỉ khi video ngang |
| 3 | mờ nền | `mo_nen.py` kiểu elip | chỉ `mc-ke-chuyen` |
| 4 | màu | `tai-nguyen/ap_lut.py` | |
| 5 | phụ đề | `phu_de_kieu.py` | faster-whisper `small` nghe mốc từng chữ; `--kich-ban` giữ mốc, thay bằng chữ đúng |
| 6 | tiêu đề | `bo_chu.py --doc --dat tren` | mép trên, tránh mặt; 0,3 s → 3,8 s |
| 7 | banner | `banner_dai.py --doc` | vào sau tiêu đề 0,3 s, dài 6 s |
| 8 | trộn | ffmpeg | chồng lớp, tiếng động của chữ/banner ở 50%, nhạc hạ khi có giọng (sidechain), loudnorm −14 LUFS |
| 9 | kiểm | ffprobe, ebur128 | 1080×1920, đúng độ dài, −14 ±1,5 LUFS, không câm |

Mỗi bước ghi vào `<ra>.khuon/NN-<bước>-<vân tay>`. Vân tay gồm kết quả bước trước và tham số của bước. Chạy lại với cùng tham số thì bước đã xong được dùng lại. Đổi kiểu phụ đề thì chỉ làm lại từ bước phụ đề trở đi.

## Xoay vòng

Mỗi lần chạy ghi một dòng vào `~/.tan-khuon-short/nhat-ky.jsonl` (phong cách, kiểu đã chọn, thời gian dựng, lỗi kiểm). Lần sau cùng phong cách, lệnh chọn kiểu chưa dùng hoặc lâu chưa dùng nhất. Muốn cố định một kiểu thì dùng `--kieu-tieu-de`, `--kieu-phu-de`, `--lut`.

## Lưu ý

- Chạy nhẹ: mỗi bước là một tiến trình riêng, ưu tiên thấp (BelowNormal), ffmpeg 2 luồng, HyperFrames 1 trình duyệt không GPU.
- Số mảnh chữ tiêu đề tùy kiểu (`bo_chu.py --ds`). Chạy `--xem` trước để biết kiểu nào được chọn.
- Vẫn phải xem ảnh `--anh-kiem` để chắc chữ không che mặt và phụ đề không đè banner.

## Đã đo (23/12/2026)

- Dựng thử `ban-tin-dai` trên clip c01 của kênh (6,07 s, không có lời): ra 1080×1920, −14 LUFS, bước kiểm **ĐẠT**. Chạy lại cùng tham số: cả 7 bước dùng lại, không làm lại bước nào. Đổi tham số trộn thì chỉ làm lại bước trộn (14 s).
- Agent mới nhận lời nhờ "làm video phóng sự quê hương từ clip…" và chỉ dùng khuôn, chạy khô `--xem`: 4 lần gọi lệnh, 24 giây, 88.759 token cho cả agent (phần lớn là phần nền của agent, không phải khuôn). Lần đầu sai số mảnh chữ, khuôn báo mẫu đúng ngay, lần sau chạy được.
- Chưa đo: đoạn có lời nói (phụ đề thật), phong cách `mc-ke-chuyen` (mờ nền), có nhạc nền.
