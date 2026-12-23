"""Đọc file TC (xlsx) không phụ thuộc khuôn: tự dò sheet + dòng tiêu đề + cột theo tên tiêu đề.
Ép tay bằng cấu hình `tc.sheet`, `tc.header_row`, `tc.columns` (vd {"id": "A", "steps": "F"}).

  python -I tc_doc.py <TC.xlsx>      # in sheet/dòng tiêu đề/cột đã nhận ra (kiểm trước khi review)
"""
import os, re, sys, unicodedata
import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CFG  # noqa: E402

# tên trường → các cụm tiêu đề hay gặp (không dấu, chữ thường; khớp nếu tiêu đề CHỨA cụm)
TU_KHOA = {
    "id": ["test case id", "tc id", "ma tc", "ma test case", "ma kich ban", "ma testcase", "testcase id", "id"],
    "l1": ["level 1", "chuc nang", "module", "nhom"],
    "l2": ["level 2", "chuc nang con", "man hinh"],
    "l3": ["level 3", "muc dich", "tieu de", "title", "summary", "mo ta", "test case name", "ten test case", "ten tc"],
    "pre": ["tien dieu kien", "pre-condition", "precondition", "pre condition", "dieu kien"],
    "steps": ["cac buoc", "buoc thuc hien", "test steps", "steps", "step"],
    "expected": ["ket qua mong doi", "ket qua mong muon", "expected result", "expected"],
    "type": ["phan loai", "loai", "type", "category"],
    "priority": ["uu tien", "priority", "muc do"],
    "data": ["du lieu", "test data", "data"],
    "actual": ["ket qua hien tai", "ket qua thuc te", "actual result", "actual", "status", "trang thai"],
    "notes": ["ghi chu", "notes", "note", "remark", "comment"],
}
BO_QUA_SHEET = ("cover", "test report", "report", "can confirm", "rtm", "history", "lich su", "huong dan", "guide")


def khong_dau(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def _cot_theo_tieu_de(ws, r):
    tieu_de = {c: khong_dau(ws.cell(r, c).value) for c in range(1, min(ws.max_column, 60) + 1)}
    cot = {}
    for truong, kws in TU_KHOA.items():
        for kw in kws:                                   # cụm dài/đặc trưng đứng trước
            for c, t in tieu_de.items():
                if t and c not in cot.values() and (t == kw or (len(kw) > 3 and kw in t)):
                    cot[truong] = c; break
            if truong in cot: break
    return cot


def _tieu_de_phu(ws, r, cot):
    """Dòng ngay dưới tiêu đề có tiêu đề phụ (vd 'Mô tả' gộp ô, dòng dưới là Level 1/2/3) → bổ sung cột, dữ liệu bắt đầu sau đó."""
    if r + 1 > ws.max_row or ws.cell(r + 1, cot["id"]).value: return r + 1
    phu = {c: khong_dau(ws.cell(r + 1, c).value) for c in range(1, min(ws.max_column, 60) + 1)}
    if not any(phu.values()): return r + 1
    lv = [c for c, t in phu.items() if t and re.match(r"(level|cap|muc) ?\d", t)]
    for k, c in zip(("l1", "l2", "l3"), sorted(lv)):
        cot[k] = c
    for truong in ("pre", "steps", "expected", "notes", "actual"):
        if truong not in cot:
            for c, t in phu.items():
                if t and any(kw in t for kw in TU_KHOA[truong] if len(kw) > 3): cot[truong] = c; break
    return r + 2


def tim_khuon(wb):
    """→ (ws, header_row, data_row, {trường: cột}, nguồn) ; nguồn = 'cấu hình' | 'tự dò' | 'khuôn cũ'."""
    tc = CFG["tc"]
    sheets = [wb[tc["sheet"]]] if tc.get("sheet") else [w for w in wb.worksheets if not any(k in khong_dau(w.title) for k in BO_QUA_SHEET)] or wb.worksheets
    ep = {k: (column_index_from_string(v) if isinstance(v, str) else int(v)) for k, v in (tc.get("columns") or {}).items()}
    for ws in sheets:
        rows = [tc["header_row"]] if tc.get("header_row") else range(1, min(ws.max_row, 40) + 1)
        for r in rows:
            cot = _cot_theo_tieu_de(ws, r)
            if "id" in cot and ("steps" in cot or "expected" in cot):
                d = _tieu_de_phu(ws, r, cot)
                cot.update(ep)
                return ws, r, d, cot, "tự dò" if not ep else "tự dò + cấu hình"
        if ep and tc.get("header_row"):
            return ws, tc["header_row"], tc["header_row"] + 1, ep, "cấu hình"
    # khuôn cũ của skill gốc: sheet thứ 2, dữ liệu từ dòng 12, A=ID B/C/D=Level, E=PRE F=Bước G=KQ H/I/J=phân loại K=Ghi chú
    ws = wb.worksheets[1] if len(wb.worksheets) > 1 else wb.worksheets[0]
    cot = {"id": 1, "l1": 2, "l2": 3, "l3": 4, "pre": 5, "steps": 6, "expected": 7, "type": 8, "priority": 9, "actual": 10, "notes": 11}
    cot.update(ep)
    return ws, 11, 12, cot, "khuôn cũ (không dò được tiêu đề — kiểm lại hoặc khai báo tc.sheet/header_row/columns)"


ID_RX = re.compile(CFG["tc"]["id_regex"])


def la_id(v):
    return bool(v) and bool(ID_RX.match(str(v).strip().strip("[]")))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    wb = openpyxl.load_workbook(sys.argv[1], read_only=False)
    ws, r, d, cot, nguon = tim_khuon(wb)
    so = sum(1 for x in range(d, ws.max_row + 1) if la_id(ws.cell(x, cot["id"]).value))
    print(f"Sheet: '{ws.title}' | dòng tiêu đề: {r} | dữ liệu từ dòng: {d} | cách nhận: {nguon} | số TC (khớp id_regex): {so}")
    for k, c in sorted(cot.items(), key=lambda z: z[1]):
        print(f"  {k:9s} cột {get_column_letter(c):3s} '{ws.cell(r, c).value or ws.cell(r + 1, c).value}'")
