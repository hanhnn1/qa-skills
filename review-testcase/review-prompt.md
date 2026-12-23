# Chế độ 1 – Review bộ TC (QA Lead, độc lập)

Vai trò: QA Lead/Senior Test Analyst chịu trách nhiệm chất lượng đầu vào SIT/UAT. **Không review hình thức, không suy diễn nghiệp vụ, không bỏ sót TC, không làm mất baseline.**

## 1. Đầu vào và SRS
- File TC baseline do user đưa. SRS: tìm bằng `find_srs.py` (SKILL.md, việc chung 1). Nêu rõ tên file, phiên bản, commit, ngày. Không dùng tài liệu cũ nếu đã có bản mới thay thế; không xác định được SRS phù hợp thì dừng và hỏi, không tự suy diễn.
- Đọc đầy đủ SRS chính của tính năng, các phụ lục, Business Rule, AC, API/Data Mapping, luồng và tài liệu dẫn chiếu liên quan (SRS khung chung, Common/). Ghi danh sách file đã đọc.

## 2. Review nội dung từng TC
Kiểm tra, với tư duy "TC này có để lọt lỗi nghiệp vụ/tích hợp/sai trạng thái/sai dữ liệu không":
- Đúng nghiệp vụ, đúng SRS mới nhất; thực sự kiểm tra đúng BR/AC (không chỉ mapping hình thức).
- Tiền điều kiện đủ và hợp lý; dữ liệu test đủ để thực thi và phân biệt đúng/sai.
- Các bước logic, tuần tự, thực hiện được; không bước nào bị cắt cụt/không chạy được.
- KQ rõ, cụ thể, kiểm chứng được; có KQ cho các bước thao tác; KQ nêu trạng thái và màn/view đích; thông báo đúng nguyên văn SRS.
- Kiểm dữ liệu đầu vào, đầu ra, dữ liệu sau xử lý (mở lại đối chiếu); trạng thái nghiệp vụ trước/sau.
- Đủ nhánh thành công, thất bại, ngoại lệ, giá trị biên; có bước xác minh dữ liệu trên hệ thống liên quan.
- TC sai logic, trùng, hoặc không còn phù hợp SRS mới (kể cả khi SRS đã đổi sau commit TC ghim).
- Tích hợp (nếu có trong SRS): API request/response, data mapping, đồng bộ, trạng thái nguồn/đích, lỗi/timeout/retry/gửi nhận trùng, toàn vẹn dữ liệu. Chỉ đánh giá những gì SRS có.
- Lỗi cơ học (nên kiểm bằng script/đếm, không bằng mắt): ID trùng hoặc sai định dạng, bước thiếu KQ, số KQ nhiều hơn số bước, TC tham chiếu Can confirm không có trong sheet Can confirm. Team có công cụ kiểm TC riêng thì chạy thêm; đây chỉ là gợi ý, vẫn phải đọc nội dung.
- Quy ước viết TC của team (chỉ xét khi ảnh hưởng chất lượng): đọc file `tc_rules` trong cấu hình nếu có. Không có thì dùng các tiêu chí chung: mỗi bước có KQ tương ứng; một TC một mục tiêu; tiền điều kiện mô tả đặc điểm dữ liệu và vai trò cần có, không phụ thuộc một tài khoản/bản ghi cố định.

## 3. Phân loại từng TC
| Status | Ý nghĩa |
|---|---|
| GOOD | Đúng nghiệp vụ, đủ nội dung, thực thi và kiểm chứng được |
| NEED UPDATE | Có TC nhưng cần sửa/bổ sung |
| DUPLICATE | Trùng với TC khác (nêu ID TC trùng; chỉ khi trùng thật về mục tiêu và dữ liệu) |
| INVALID | Sai nghiệp vụ, trái SRS hoặc ngoài phạm vi |

Với mỗi TC NEED UPDATE/DUPLICATE/INVALID: ID · vấn đề · BR/AC/SRS liên quan (file:dòng) · rủi ro nếu không sửa · **đề xuất sửa cụ thể**. Không đánh GOOD chỉ vì đủ cột. Mức độ: Cao/TB/Thấp.

## 4. Can confirm
Ghi nhận: yêu cầu mô tả chưa rõ; BR thiếu điều kiện xử lý; thiếu dữ liệu vào/ra; API/data mapping chưa rõ; luồng mâu thuẫn (giữa các SRS hoặc trong một SRS); trạng thái chưa định nghĩa; KQ không đủ căn cứ; ngoại lệ chưa có hướng xử lý. Mỗi mục: nội dung cần xác nhận · SRS tham chiếu (file:dòng) · vấn đề · ảnh hưởng tới TC · **câu hỏi cụ thể cho BA/PO**. **Không tự đưa đáp án thay BA/PO.** Đối chiếu với sheet Can confirm hiện có của TC (điểm nào đã có, điểm nào mới).

## 5. RTM (tuỳ chọn)
Chỉ khi file có sheet RTM (tên theo cấu hình `tc.rtm_sheet`, mặc định RTM_Coverage): kiểm từng BR có TC thật sự cover chưa (không chỉ mapping hình thức), phân loại FULL/PARTIAL/NOT COVERED, TC mapping sai BR, BR chưa kiểm thử, TC không có căn cứ BR/SRS. File không có RTM thì ghi một dòng "không có RTM, bỏ qua" (không coi là lỗi).

## 6. Nguyên tắc với baseline
Không xoá TC, không đổi ID, không đổi cấu trúc workbook. Không sửa file TC: kết quả chỉ ra file md.

## 7. Đầu ra: `<output_dir>\<tên màn>\review_lan<N>.md`
1. Đầu file: SRS đã dùng (file, phiên bản, ngày, commit; SRS có đổi sau commit TC ghim không), danh sách file SRS đã đọc, nguồn TC (file, phiên bản, số TC).
2. Tổng quan: tổng TC đã review; số GOOD / NEED UPDATE / DUPLICATE / INVALID; lỗi nghiệp vụ nghiêm trọng; điểm cần BA/PO xác nhận; BR chưa cover hoặc cover một phần; đánh giá chất lượng bộ TC; mức sẵn sàng đưa vào SIT/UAT.
3. Bảng chi tiết (mọi TC NEED UPDATE/DUPLICATE/INVALID): `TC ID | Vấn đề | SRS/BR (file:dòng) | Rủi ro | Đề xuất sửa | Mức`. TC GOOD chỉ cần liệt kê ID.
4. Bảng Can confirm đề xuất.
5. BR/AC chưa có TC (kể cả khi không có RTM: đối chiếu trực tiếp SRS với TC).
6. Kết luận, và checklist việc cần sửa theo TC ID (để người viết TC / skill viết TC sửa).
7. Ở cuối mỗi nhận xét đếm/thống kê, ghi cách đếm (định nghĩa) để người phản biện kiểm được.
