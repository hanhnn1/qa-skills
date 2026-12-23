# review-testcase

Skill cho Claude Code: review bộ testcase (Excel) đối chiếu với SRS theo tư duy QA Lead.

## Skill làm gì

| Chế độ | Đầu vào | Đầu ra |
|---|---|---|
| 1. Review độc lập | File TC | `review_lan<N>.md`: phân loại từng TC (GOOD / NEED UPDATE / DUPLICATE / INVALID), Can confirm cho BA, yêu cầu SRS chưa có TC |
| 2. Phản biện | File TC + một file review | `phanbien_lan<N>.md`: mỗi nhận xét xếp A (đúng) / B (đã sửa, đọc nhầm) / C (sai, thiếu căn cứ) / D (cần BA quyết) |
| 3. Phân tích review của Lead | File review xlsx của Test Lead | `phantich_lead_lan<N>.md`: như chế độ 2, kèm kiểm số liệu Lead đếm |

Nguyên tắc chính:
- mọi kết luận kèm `file:dòng` của SRS hoặc ID TC;
- không suy diễn khi SRS không nói, đẩy sang Can confirm;
- chế độ 1 không đọc review cũ để giữ độc lập;
- đối chiếu độ phủ bằng script trước khi đọc sâu;
- chỉ đọc, không sửa TC hay SRS.

## Cài đặt

1. Chép thư mục `review-testcase` vào `~/.claude/skills/` (dùng cho mọi dự án) hoặc `<dự án>/.claude/skills/` (chỉ dự án đó).
2. Python 3.10+ và `pip install openpyxl`. Tuỳ chọn: `python-docx` (SRS .docx; không có vẫn đọc được), `pypdf` (SRS .pdf).
3. Tạo `review-testcase.json` ở thư mục gốc dự án, theo mẫu `review-testcase.example.json`. Có thể bỏ qua bước này: lần đầu dùng, Claude sẽ hỏi rồi tạo giúp.

## Cấu hình (`review-testcase.json`)

| Khoá | Ý nghĩa |
|---|---|
| `srs.type` | `git`: SRS trong repo git; `folder`: SRS là file trong một thư mục |
| `srs.repo`, `srs.ref`, `srs.fetch` | Repo git chứa SRS, nhánh đọc bản mới nhất (vd `origin/main`), có `git fetch` trước khi so không |
| `srs.folder` | Thư mục SRS (khi `type` = `folder`) |
| `srs.file_regex`, `srs.path_regex` | File nào được coi là SRS khi tìm theo tên màn |
| `output_dir` | Thư mục ghi kết quả review: `<output_dir>/<tên màn>/` |
| `cache_dir` | Nơi lưu bản text có số dòng của SRS |
| `req_prefixes` | Tiền tố mã yêu cầu trong SRS (BR, AC, UC, FR…) dùng để đối chiếu độ phủ |
| `tc.sheet`, `tc.header_row`, `tc.columns` | Để trống thì tự dò theo tiêu đề cột. Dò sai thì ép, vd `"columns": {"id": "A", "steps": "F", "expected": "G"}` |
| `tc.id_regex` | Định dạng ID TC (dòng không khớp được coi là dòng nhóm) |
| `tc.can_confirm_sheet`, `tc.rtm_sheet` | Tên sheet Can confirm / RTM nếu khuôn TC có |
| `tc_rules` | File quy ước viết TC của team (tuỳ chọn) |
| `decisions_file` | File ghi quyết định đã chốt với BA/user, mỗi màn một file |
| `language` | Ngôn ngữ báo cáo: `vi` hoặc `en` |

Đường dẫn tương đối tính từ chỗ đặt file cấu hình.

Các trường tự dò được: `id`, `l1`/`l2`/`l3` (nhóm, mô tả), `pre` (tiền điều kiện), `data`, `steps`, `expected`, `actual`, `type`, `priority`, `notes`.

Kiểm tra trước khi review:
```
python -I <skill>/cauhinh.py              # cấu hình đang dùng
python -I <skill>/tc_doc.py <TC.xlsx>     # sheet/cột TC nhận được
```

## Cách dùng

Nói với Claude, ví dụ:
- "Review bộ TC `Kich-ban-Dang-nhap.xlsx`"
- "Phản biện file review `review_lead.xlsx` cho bộ TC này"
- "Phân tích file review của Lead cho màn Đăng nhập"

## Script đi kèm

| Script | Việc |
|---|---|
| `find_srs.py` | Tìm SRS mà TC trích dẫn (link Bitbucket/GitHub/GitLab, hoặc tên file); báo SRS đổi gì so với bản TC dẫn |
| `srs_dump.py` | Đọc SRS (git, .md, .docx, .pdf) ra text có số dòng, có cache |
| `dump_xlsx.py` | Dump TC hoặc file review xlsx ra text gọn |
| `do_phu.py` | Liệt kê mã yêu cầu SRS chưa xuất hiện trong TC |
| `tc_doc.py` | Dò khuôn file TC |
| `cauhinh.py` | Đọc cấu hình |
