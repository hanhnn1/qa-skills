---
name: review-testcase
description: Review bộ testcase (xlsx) đối chiếu với SRS theo tư duy QA Lead (độc lập, khách quan), phản biện nhận xét của reviewer, và phân tích file review xlsx của Test Lead. Dùng khi user nhờ review/đánh giá chất lượng bộ TC, phản biện/kiểm tra một file review, hoặc phân tích file review của Lead. Không dùng để viết/sửa TC.
---

# review-testcase

Skill dùng được cho mọi dự án: SRS nằm trong repo git hoặc là file thường (.md, .docx, .pdf); file TC xlsx theo khuôn bất kỳ (script tự dò cột theo tiêu đề). Có 3 chế độ, chọn theo đầu vào user đưa:

| User đưa | Chế độ | Đọc file hướng dẫn | Đầu ra (trong `<output_dir>\<tên màn>\`) |
|---|---|---|---|
| Chỉ file TC (xlsx) | **1. Review** | `review-prompt.md` | `review_lan<N>.md` |
| File TC + file review (md/xlsx của user hoặc agent) cần xem đúng/sai | **2. Phản biện** | `rebuttal-guide.md` | `phanbien_lan<N>.md` |
| File review xlsx của Test Lead | **3. Phân tích review Lead** | `lead-analysis.md` | `phantich_lead_lan<N>.md` |

`$RV` = thư mục chứa file SKILL.md này. Chạy Python bằng `python -I` (cần `openpyxl`; SRS .pdf cần thêm `pypdf`). `<tên màn>` do user nói; chưa nói thì hỏi, hoặc lấy từ tên tính năng của file TC. `<N>` là số vòng tiếp theo (xem file đã có trong thư mục).

## Bước 0: cấu hình (lần đầu dùng trong một dự án)
1. `python -I $RV\cauhinh.py` để xem cấu hình đang dùng và file nguồn.
2. Chưa có `review-testcase.json` ở thư mục dự án (hoặc thư mục cha) thì **hỏi user một lượt** rồi tạo file theo mẫu `$RV\review-testcase.example.json`:
   - SRS ở đâu: repo git (đường dẫn repo, nhánh đọc bản mới nhất) hay thư mục file;
   - thư mục đầu ra review (mặc định `Review`);
   - SRS đánh mã yêu cầu bằng tiền tố nào (BR-, AC-, UC-, FR-…);
   - ngôn ngữ báo cáo.
   Ghi file chỉ khi user đồng ý; mọi đường dẫn tương đối tính từ chỗ đặt file cấu hình.
3. `python -I $RV\tc_doc.py <file_tc.xlsx>` để kiểm script nhận đúng sheet, dòng tiêu đề và các cột (ID, tiền điều kiện, các bước, kết quả mong đợi, ghi chú…). Nhận sai thì khai báo `tc.sheet`, `tc.header_row`, `tc.columns` trong cấu hình rồi chạy lại.

## Việc chung cho cả 3 chế độ
1. **Tìm SRS (không hỏi user đường dẫn nếu tìm được):** `python -I $RV\find_srs.py --tc <file_tc.xlsx>`:
   - SRS trong git: script đọc link SRS (Bitbucket/GitHub/GitLab) trong các ô của TC, fetch và báo SRS đã đổi gì từ commit TC ghim.
   - SRS là thư mục file: script tìm tên file SRS được nhắc trong TC.
   Không tìm được thì `python -I $RV\find_srs.py --menu "<tên màn>"`; nhiều ứng viên không phân biệt được thì **hỏi user**.
   Đọc nội dung SRS **một lần** bằng `python -I $RV\srs_dump.py "<ref>:<đường dẫn>"` (git) hoặc `python -I $RV\srs_dump.py "<file SRS>"`. Script ra file text có số dòng, cache theo nội dung; trích dẫn file:dòng dùng đúng số này. Sau đó tra bằng Grep/đọc đoạn, không đọc lại cả SRS. Fetch lỗi (mạng/quyền) thì dùng bản trên máy và ghi rõ "chưa xác nhận là mới nhất".
2. **Đọc TC bằng dump, không Read xlsx cả file:** `python -I $RV\dump_xlsx.py <file.xlsx> --tc [--ids A:B] [--notes] [--out f.txt]`. File review của Lead: `python -I $RV\dump_xlsx.py <file.xlsx> --out f.tsv`.
3. **Đối chiếu độ phủ cơ học trước khi đọc sâu (chế độ 1 và 2):** `python -I $RV\do_phu.py --tc <file_tc.xlsx> --srs "<SRS như ở bước 1>" [--srs ...]`. Script liệt kê mã yêu cầu SRS (theo `req_prefixes`) chưa xuất hiện ở ô nào của TC, kèm file:dòng. Dùng làm danh sách điểm cần kiểm đầu tiên. Mã chưa có chưa chắc là thiếu (TC có thể trích dẫn bằng lời/số mục) nên phải đọc đoạn SRS đó rồi mới kết luận. SRS không dùng mã yêu cầu thì bỏ bước này, đối chiếu bằng đọc.
4. **Đầu báo cáo luôn ghi:** SRS đã dùng (file, phiên bản, commit hoặc ngày sửa, ngày), nguồn TC (file, phiên bản), SRS có đổi sau bản TC dẫn không.
5. **Mọi kết luận về SRS kèm file:dòng; về TC kèm ID.** Không suy diễn nghiệp vụ khi SRS không nói: ghi vào Can confirm/nhóm D, không tự đáp thay BA/PO.
6. Chỉ **đọc**: không sửa TC/SRS, không push git, không ghi lên hệ thống quản lý lỗi. File TC baseline giữ nguyên.
7. **TC lớn (trên ~100 TC):** có thể chia review song song, mỗi agent con một nhóm TC (theo nhóm/Level 1), tối đa 3–4 agent cùng lúc.
   - Dùng model rẻ hơn phiên chính cho agent con nếu môi trường cho chọn. Agent con không thấy hội thoại, nên prompt phải chỉ rõ file bàn giao.
   - Điều phối viên viết file bàn giao: đường dẫn dump, SRS đã tìm, file hướng dẫn chế độ, định dạng đầu ra, phạm vi ID của agent.
   - Xong thì gộp, đếm lại bằng script và rà mẫu một số dòng trước khi báo user.
8. Báo user ≤ 15 dòng: số TC theo trạng thái, 5 vấn đề nặng nhất, điểm cần user/BA quyết, đường dẫn file kết quả.

## Độc lập (chế độ 1)
Chế độ 1 phải khách quan như QA Lead thật: **không đọc file quyết định đã chốt (`decisions_file`), không đọc các file `review_*`, `phanbien_*`, `phantich_*` đã có trong `<output_dir>\<tên màn>\`, không đọc các tóm tắt/ghi nhớ về quyết định của user.** Quyết định của BA/user chỉ vào ở chế độ 2 và 3.

## Sau khi xong
- Muốn cập nhật TC theo kết quả: dùng checklist việc cần sửa theo TC ID ở cuối file review/phản biện (đưa cho người viết TC hoặc skill viết TC của team).
- Khi user chốt một quyết định mới (hoặc BA trả lời), đề xuất ghi vào `<output_dir>\<tên màn>\<decisions_file>` (định dạng trong `rebuttal-guide.md`), và chỉ ghi khi user đồng ý.
