# Chế độ 3 – Phân tích file review xlsx của Test Lead

Là chế độ 2 (xem `rebuttal-guide.md`, đọc trước) áp cho file review của Lead, thêm các bước sau.

## Chuẩn bị
1. Dump toàn bộ file Lead: `python $RV\dump_xlsx.py <file_lead.xlsx> --out <scratchpad>\lead.tsv`. Mỗi dòng bắt đầu bằng số dòng Excel; ô xuống dòng thay bằng ` ⏎ `. Xem sheet nào là gì (thường: Tổng quan, Kiểm tra từng TC, Đối chiếu lỗi lần trước, Lỗi mới, Can confirm đã có SRS, Mâu thuẫn SRS) và lấy đúng tên sheet để trích dẫn.
2. Xác định **Lead đã review bản TC nào** (phiên bản, số TC, ngày). So với bản TC hiện tại: lệch bản thì ghi rõ, và đối chiếu theo bản hiện tại.
3. `find_srs.py --tc <file_tc>` để biết SRS đã dùng và SRS có đổi sau commit TC ghim không.
4. Đọc file quyết định đã chốt `<output_dir>\<tên màn>\<decisions_file>` (nếu có).

## Điểm riêng khi phân tích review của Lead
- **Kiểm số liệu Lead đếm** bằng script (số TC có cờ lỗi theo từng tiêu chí, số TC theo trạng thái…); nêu định nghĩa đếm. Lead có thể đếm trùng, đếm tên tham số thành TC, hoặc áp định nghĩa không đều giữa các bộ.
- **Cột Ghi chú HYPERLINK chưa có giá trị cache:** nếu Lead nhận xét "thiếu căn cứ/lý do" mà TC thực ra có tham chiếu trong công thức, ghi nhận (file lưu bằng công cụ không tính lại công thức thì ô hiển thị trống khi đọc giá trị) và đề xuất mở file bằng Excel rồi lưu lại để tính lại công thức.
- **Lead đòi một hướng ở điểm SRS mâu thuẫn** hoặc đi ngược quyết định đã chốt → nhóm D (không tự chọn), nêu rõ SRS dòng nào mâu thuẫn và Lead có đưa chính điểm đó vào Câu hỏi BA hay không.
- **Nhận xét lặp lại điều đã phản biện/đã chốt ở vòng trước:** nêu vòng nào, kết luận cũ.
- Nhóm các nhận xét cùng bản chất thành một hàng (nêu đủ TC ID và số dòng của Lead).
- Phát hiện điểm Lead **bỏ sót** nếu có bằng chứng (đừng bịa).
- Kết luận chung của Lead (Đạt/Đạt có điều kiện/Không đạt) đối chiếu với kết quả phân tích: có thay đổi gì sau khi loại các nhận xét B/C không.

## Đầu ra: `<output_dir>\<tên màn>\phantich_lead_lan<N>.md`
Theo định dạng của chế độ 2, thêm: bảng tổng hợp theo sheet của Lead (số dòng đã xét, A/B/C/D), mục "Số liệu Lead đếm sai/đúng", và "Việc cần làm gộp theo TC" cuối file. Báo user ≤ 15 dòng: số hàng theo A/B/C/D, 5 việc nặng nhất, các điểm D cần quyết, đường dẫn file.

Khi bộ TC lớn hoặc file Lead có nhiều sheet, có thể chia agent con theo sheet/nhóm TC (xem SKILL.md, việc chung 7).
