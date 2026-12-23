# Chế độ 2 – Phản biện một file review

Dùng khi user (hoặc agent) đã có file review và cần biết nhận xét nào đúng, nhận xét nào sai/đã sửa/cần quyết. Áp cho review của user, của agent review (chế độ 1) và của Lead.

## Đầu vào
- File TC hiện tại (bản mới nhất), file review (md hoặc xlsx), SRS (find_srs.py).
- File quyết định đã chốt `<output_dir>\<tên màn>\<decisions_file>` (mặc định `quyet-dinh-da-chot.md`, nếu có): ở chế độ này **được và nên đọc** để biết điểm nào user/BA đã quyết.
- Ghi rõ bản TC mà reviewer đã xem (phiên bản/số TC). Lệch bản thì ghi "lệch bản" ở dòng đó, đừng coi là lỗi TC hiện tại.

## Cách làm
1. Dump TC (`dump_xlsx.py --tc`) và file review; lập danh sách nhận xét (một dòng một nhận xét, gộp các dòng cùng bản chất nhưng nêu đủ ID/số dòng).
2. Với mỗi nhận xét: mở đúng TC trong bản hiện tại và đúng đoạn SRS reviewer dẫn (hoặc đoạn liên quan). **Grep toàn file TC trước khi kết luận "thiếu"** (nội dung có thể nằm ở TC khác).
3. Kiểm chứng số liệu reviewer đếm bằng script (nêu định nghĩa đếm); số liệu sai thì ghi rõ thực tế.
4. Phân loại:
   - **A – Đúng, cần update**: nêu cần sửa gì, ở TC nào.
   - **B – Đã sửa rồi / đọc nhầm / lệch bản**: chỉ ra chỗ đã có (TC ID, bước).
   - **C – Reviewer sai hoặc chưa có căn cứ**: nêu lập luận kèm SRS file:dòng.
   - **D – Cần user/BA quyết**: SRS mâu thuẫn hoặc đi ngược quyết định đã chốt; nêu các hướng và hệ quả. Không tự chọn.
5. Mức ảnh hưởng: Cao/TB/Thấp.

## Quy tắc phản biện
- Đánh giá khách quan, không suy diễn khi thiếu dữ liệu; mọi kết luận về SRS kèm file:dòng.
- **Không chọn phe** khi mâu thuẫn xuất phát từ SRS; không gọi "mâu thuẫn giữa TC" khi gốc ở SRS.
- TC đã ghi hai hướng và gắn Can confirm: không xếp mức Cao; không đề xuất "giữ KQ một phía".
- Mâu thuẫn **khung chung vs SRS chi tiết**: ghi hai hướng, không đóng theo một phía.
- Tài liệu bổ trợ (tài liệu dùng chung, as-built, CHANGELOG) không đủ làm căn cứ đóng Can confirm hay đòi KQ một hướng; câu trả lời phải nằm ở SRS của chính tính năng, hoặc user/BA quyết.
- Không vừa đòi tách vừa đòi gộp; không đếm "thiếu" bằng cách tách TC có sẵn.
- TC trùng thật mới là DUPLICATE; TC khung/danh sách chồng lấn nhóm khác không coi là trùng. Giữ ID.
- Đề xuất sửa phải khả thi với mục đích của nhóm TC.
- Trước khi đề xuất thêm nút/ô, đối chiếu bảng nút/cụm của chính SRS tính năng.
- SRS đã đổi sau commit TC ghim: phân biệt "TC sai" với "SRS đổi sau khi viết TC".

## Đầu ra: `<output_dir>\<tên màn>\phanbien_lan<N>.md`
1. Đầu file: SRS đã dùng (file, commit), bản TC đã đối chiếu, file review được phản biện, đã đọc file quyết định đã chốt hay không.
2. Tóm tắt: số nhận xét theo A/B/C/D; 5 việc nặng nhất.
3. Bảng: `Nguồn (sheet/dòng hoặc mục) | TC ID | Nội dung nhận xét | Kết quả verify (A/B/C/D) | Phân tích + căn cứ (SRS file:dòng, TC) | Mức | Việc cần làm`.
4. **Checklist việc A theo TC ID** (ID → sửa gì), sẵn để đưa cho người viết TC / skill viết TC sửa.
5. Danh sách nhóm D (câu hỏi cho user/BA, kèm các hướng và hệ quả).
6. Kết luận ngắn: còn cần update gì.

## File quyết định đã chốt (`decisions_file`, mỗi màn một file)
Định dạng, mỗi quyết định một mục, thêm xuống cuối:
```
## <dd/mm/yyyy> – <chủ đề ngắn>
- Quyết định: <một câu>
- Phạm vi: <TC ID / mục SRS bị ảnh hưởng>
- Căn cứ/Người chốt: <SRS file:dòng hoặc "user" / "BA <tên>">
- Ngoại lệ: <nếu có>
```
Chỉ ghi khi user xác nhận. Chế độ 1 không được đọc file này.
