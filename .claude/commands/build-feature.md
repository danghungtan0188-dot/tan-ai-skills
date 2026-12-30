---
description: Xây tính năng mới cho app/website — trình kế hoạch, chờ duyệt, rồi code → review → test → security
argument-hint: <mô tả tính năng cần xây>
---

Yêu cầu tính năng: **$ARGUMENTS**

Chạy chuỗi APP đầy đủ. Đọc [rules/global.md](rules/global.md) và [rules/coding.md](rules/coding.md) trước.

```text
app-planner → ◆ NGƯỜI DÙNG DUYỆT → app-builder → code-reviewer → app-tester → security-reviewer
```

1. Gọi agent `app-planner`. Nhận `ImplementationPlan`. Trình bày ngắn gọn cho người dùng: tiêu chí nghiệm thu, file sẽ đụng, chỗ dễ sai nhất, lệnh validation, cách quay lại.

   **◆ CỔNG 1: DỪNG ở đây, chờ người dùng trả lời.** Chưa có lời duyệt kế hoạch này thì không gọi `app-builder`, không sửa file nào.
   Im lặng, hoặc câu "cứ làm đi" nói từ trước khi có kế hoạch, không phải là duyệt. Góp ý → sửa kế hoạch rồi trình lại.
   Đang làm mà kế hoạch không còn đúng (thêm file ngoài danh sách, đổi thư viện, đổi dữ liệu) → dừng, trình phần thay đổi.

2. Gọi agent `app-builder` với kế hoạch **đã duyệt**. Nhận `ImplementationResult`.

3. Gọi agent `code-reviewer`. `verdict: FAIL` → quay lại `app-builder` kèm danh sách finding. Tối đa 2 lần sửa.

4. Gọi agent `app-tester`. Có hạng mục `FAIL` → quay lại `app-builder` kèm log lỗi. Tối đa 2 lần sửa.

5. Gọi agent `security-reviewer`. Có `blocker` → quay lại `app-builder`.

Báo cáo cuối theo đúng khuôn (không gộp thành "ALL PASS"):

```text
LINT:      PASS | FAIL | NOT RUN — <lệnh đã chạy>
TYPECHECK: …
TEST:      …
BUILD:     …
SECURITY:  …
```

Kèm: từng tiêu chí nghiệm thu đạt hay chưa, file đã tạo/sửa, chỗ lệch kế hoạch đã duyệt, việc còn bỏ dở và lý do.

Không commit, không push, không deploy.
