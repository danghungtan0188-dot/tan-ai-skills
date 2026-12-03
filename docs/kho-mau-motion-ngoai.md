# Kho mẫu motion graphics bên ngoài

Soát ngày 26/11/2026. **Chỉ ghi link và chỗ để bản tải trên máy, không chép mã vào repo này.** Muốn dùng một mẫu: đọc mã của họ, viết lại theo phong cách và màu của mình (`motion-graphics-tan`, `brand.json`), rồi ghi nguồn trong mẫu mới.

## Tải được, giấy phép cho dùng

| Kho | Có gì | Giấy phép | Bản trên máy | Dùng cho |
|---|---|---|---|---|
| [reactvideoeditor/remotion-templates](https://github.com/reactvideoeditor/remotion-templates) | 81 mẫu Remotion (mỗi mẫu 1 file `.tsx`): chữ động (glitch, bounce, typewriter), biểu đồ (cột, đường, tròn, so sánh), chuyển cảnh (iris, blinds, clock-wipe, film-burn), logo reveal, đếm ngược, end card, Ken Burns, carousel ảnh | MIT (README) | `D:\GitHub\mau-ngoai\remotion-templates` | Remotion (`do-hoa/`, `remotion-studio/`) |
| [Battlesquid/Animated-Lower-Thirds](https://github.com/Battlesquid/Animated-Lower-Thirds) | Lower-third động cho OBS kèm bảng điều khiển | MIT (file LICENSE) | `D:\GitHub\mau-ngoai\Animated-Lower-Thirds` | Phát trực tiếp OBS |

## Skill motion graphics bên ngoài (cài 29/11/2026)

| Nguồn | Skill đã cài | Giấy phép | Ghi chú |
|---|---|---|---|
| [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) (fork `danghungtan0188-dot`) | `vox-explainer`, `milestone-reveal`, `reference-to-motion`, `animated-chart` | MIT | Khai báo trong `scripts/skills-ngoai.json`. Bỏ `title-sequence-3d` (WebGL nặng) và các skill phim ra mắt sản phẩm |
| heygen-com/hyperframes `style-sampling` | **Không cài** | | Mẫu phong cách chỉ có ở gói HyperFrames Pro trả phí, tạo media tốn credits |
| cth9191/animate, onewave-ai animate, secondsky motion | Không cài | MIT | Trùng HyperFrames hoặc chỉ làm hiệu ứng web React |
| OpenMontage | Không cài | AGPL-3.0 | Chỉ học, không đưa mã vào repo |
| [bangtutorial/bang-motion](https://github.com/bangtutorial/bang-motion) (fork `danghungtan0188-dot`, cài 02/12/2026) | `bang-motion` | MIT | Luật "video chứ không phải slide": máy quay đi tới chủ thể, một thế giới liền mạch, chữ sống trong cảnh, phong cách sinh từ thương hiệu. Tài liệu tiếng Indonesia. Font mẫu lấy Google Fonts — video tiếng Việt thay bằng font VN của repo. Bỏ script phụ cần puppeteer/OpenCV (render bằng HyperFrames). Dùng chung với `marketing-studio` (bước dựng) |
| [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) (fork `danghungtan0188-dot`, cài 02/12/2026; bản đủ ở `D:/GitHub/reanimate`) | `reanimate` | MIT | Vòng **quay bản gốc → bảng thông số → dựng → quay bản dựng → so từng khung** đến khi khớp (thời gian, đường cong, điểm ảnh). Mạnh nhất với hiệu ứng web; nhận cả mp4/gif. **Cần Bun** (chưa cài) và lần đầu tải ~250 MB (ffmpeg + Chromium) — hỏi người dùng trước. Tác giả chưa thử Windows. Thư mục `site/public/examples` có 18 bản dựng mẫu để học |

## Xem để học, không tải

| Nguồn | Học gì |
|---|---|
| [Danh sách tài nguyên Remotion](https://www.remotion.dev/docs/resources) | Onda (70 thành phần, 18 chuyển cảnh), Remocn, RemotionUI: kiểm giấy phép trước khi tải |
| [Remotion showcase](https://remotion.dev/showcase) | Video thật làm bằng Remotion |
| Behance, Dribbble (thẻ "kinetic typography", "news graphics package"), Motionographer | Bố cục, nhịp, màu. **Tác phẩm có bản quyền: chỉ học phong cách, không chép hình, chữ, thiết kế** |

## Không dùng

| Kho | Lý do |
|---|---|
| [cjdenio/casparcg-template-marketplace](https://github.com/cjdenio/casparcg-template-marketplace) | Không có giấy phép; chỉ 3 mẫu, 2 mẫu là Flash `.ft` cũ CasparCG 2.3 không còn chạy |

## Xu hướng 2026 (tổng hợp từ các bài viết)

- Chữ động là xu hướng được nhắc nhiều nhất (phần lớn video ngắn xem khi tắt tiếng), nhưng chữ phải đọc được khi đứng yên.
- Khổ dọc 9:16 thiết kế từ đầu, không cắt từ 16:9.
- Chất liệu tay làm: cắt dán, giấy, hạt phim, VHS.

## Đã có sẵn trên máy (không cần tải thêm)

`D:\GitHub\lemo-opuscar` (99 phong cách phim bằng code), `D:\GitHub\claude-motion-design`, `D:\GitHub\motion-skills`,
skill `motionmaxxing`, kho mẫu HyperFrames (`hyperframes-registry`), `D:\GitHub\SPX-GC` (điều khiển đồ họa phát sóng).
