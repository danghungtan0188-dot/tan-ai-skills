# AI đang dùng, xu hướng và lịch soát

Phần **hay thay đổi** của [quy trình làm việc với AI agents](quy-trinh-ai-agents.md). Công cụ đổi thì chỉ sửa trang này.
Cập nhật: 28/12/2026. **Soát lại: 28/03/2027**, sau đó 3 tháng một lần.

## 1. Xu hướng 2027–2028 và việc phải làm

Cột "Có nguồn" là số liệu đã công bố. Cột "Suy ra" là nhận định, có thể sai.

| Có nguồn | Suy ra cho mình | Đã đưa vào quy trình |
|---|---|---|
| Độ dài việc AI làm được (mốc thành công 50%) đang gấp đôi khoảng mỗi 3,6 tháng, khoảng tin cậy còn rộng [1] | AI sẽ nhận việc dài hơn; càng dài càng khó thấy sai ở giữa | Lưu từng phần, nhật ký, bậc quyền |
| Ở việc cần phán đoán mà không có phản hồi rõ, AI còn kém chuyên gia; AI chấm bài AI có xu hướng cho điểm cao [1] | Gu thẩm mỹ, chọn tin, chọn cảnh vẫn cần người | Máy đo trước, AI khác kiểm, người quyết |
| Dự báo 2028: ít nhất 15% quyết định công việc hằng ngày do AI tự làm; trên 40% dự án AI agents bị bỏ trước hết 2027 vì chi phí, giá trị mơ hồ, kiểm soát yếu [2] | Dùng AI ở chỗ có lợi rõ, không chạy theo phong trào | Xếp mức việc, chi phí tối đa, thi AI trước khi đổi |
| Rủi ro hàng đầu của agents: bị lái mục tiêu, dùng sai công cụ, lạm quyền, đầu độc trí nhớ, lỗi dây chuyền, người tin AI quá mức [3] | AI càng nối nhiều tài khoản thì càng phải bó quyền | Quyền vừa đủ, chữ bên ngoài là dữ liệu, dừng khẩn |
| Chuẩn chung MCP và AGENTS.md đã về một quỹ độc lập có nhiều hãng lớn [4] | Đổi AI sẽ dễ hơn nếu tài sản của mình ở dạng mở | Luật, bài học, đề thi để bằng file chữ trong repo |
| Việt Nam: Luật Trí tuệ nhân tạo hiệu lực 01/03/2026; Nghị định 142/2026 Điều 18 buộc gắn nhãn âm thanh, hình, video AI **mô phỏng người thật hoặc tái hiện sự kiện thật** [5] | **Giọng nhân bản từ người thật** và cảnh AI dựng lại sự kiện nhiều khả năng phải gắn nhãn; không thấy miễn cho cơ quan nhà nước hay tuyên truyền | Luật số 8; máy tự ghi nhãn trên thẻ kết và nhắc dán vào mô tả |

**Điều có thể làm bảng này sai:** AI chững lại, giá tăng mạnh, luật đổi, hoặc phép đo không phản ánh việc thật.

## 2. Vai trò trong repo hiện nay

| Vai | Đang dùng |
|---|---|
| Điều phối | `.claude/agents/orchestrator.md` |
| Làm code | `.claude/agents/app-planner.md` → `.claude/agents/app-builder.md` |
| Làm video | `.claude/agents/video-analyzer.md` → `.claude/agents/video-editor.md` |
| Kiểm độc lập | `.claude/agents/app-tester.md`, `.claude/agents/code-reviewer.md`, `.claude/agents/security-reviewer.md`, `.claude/agents/video-reviewer.md` |
| Chốt chặn bằng máy | `.claude/hooks/`, `tests/`, `scripts/video_qa.py` |
| Bài học | `docs/bai-hoc-va-chot-chan.md` |

## 3. Thi AI mới trước khi đổi

1. Lấy 5–10 việc cũ đã biết kết quả đúng làm đề. Giữ kín đề, không đưa vào luật hay ví dụ.
2. AI mới và AI đang dùng làm cùng đề, cùng tài liệu.
3. So số việc đạt, lỗi nặng, thời gian, chi phí. Người chấm không biết bài của AI nào.
4. Có lỗi nặng mới thì không đổi. Hơn rõ mới đổi, và giữ cách cũ 1 tháng để quay lại được.

Bộ đề chung: **chưa có**. Video đã có bài thi máy ở `evaluations/bai_thi.py`.

## 4. Sổ theo dõi năm số và bậc quyền

Video ghi tự động vào `kenh/du-an/so-theo-doi.csv` (lệnh `phieu_chot.py xuat` và `loi-lot`). Bảng dưới dành cho việc khác.

| Ngày | Việc, loại việc | AI | Bậc | Lỗi lọt | Làm lại | Đạt lần đầu | Giờ thật / báo | Chi phí |
|---|---|---|---|---|---|---|---|---|
| _(chưa ghi việc nào)_ | | | | | | | | |

## 5. Soát 3 tháng một lần

- Luật nào chưa bắt được lỗi nào? Bỏ hoặc gộp. **Giữ luật an toàn.**
- Lỗi nào lặp lại mà chưa có chốt chặn? Thêm.
- Lần duyệt nào luôn qua ngay? Cân nhắc hạ mức việc.
- Nguồn ở mục 1 có bản mới chưa? Suy đoán nào đã sai?
- Thêm một luật thì thử bỏ một luật, để quy trình không phình ra.

## Nguồn

1. METR, 20/11/2026: <https://metr.org/blog/2026-11-20-q4-2026-capability-update/> (đã đọc trang gốc)
2. Gartner, 25/06/2025: <https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027> (đọc qua kết quả tìm kiếm)
3. OWASP Agentic Top 10, 09/12/2025: <https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/> (đã đọc trang gốc)
4. Linux Foundation, 09/12/2025: <https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation> (đọc qua kết quả tìm kiếm)
5. Nghị định 142/2026/NĐ-CP: <https://phapluat.gov.vn/legal-documents/002f2310-f938-11f1-8069-9d09a255f3ac> (đã đọc Điều 2, 17, 18 trên cổng chính thức ngày 28/12/2026; chưa đọc nguyên văn Luật 134/2025, không phải tư vấn pháp lý)
