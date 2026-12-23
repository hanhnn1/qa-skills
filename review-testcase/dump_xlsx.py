"""Dump xlsx ra text gọn (mỗi dòng bắt đầu bằng SỐ DÒNG EXCEL, ô xuống dòng thay bằng ' ⏎ ') để đọc rẻ hơn Read trên xlsx.

  python -I dump_xlsx.py <file.xlsx> --tc [--ids TC-001:TC-030] [--notes] [--out f.txt]
        # bộ TC: mỗi TC một khối: ID | L1 / L2 / L3 | phân loại · ưu tiên | PRE | các bước | KQ | (ghi chú nếu --notes)
        # sheet/cột TC tự dò theo tiêu đề (kiểm bằng: python -I tc_doc.py <file.xlsx>); ép bằng cấu hình tc.*
  python -I dump_xlsx.py <file.xlsx> [--sheets "Sheet A,Sheet B"] [--out f.tsv]
        # dump mọi sheet (dùng cho file review của Lead)
Ghi chú dạng HYPERLINK chưa có giá trị cache được tái dựng từ chuỗi trong công thức."""
import os, re, sys
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CFG  # noqa: E402
from tc_doc import tim_khuon, la_id  # noqa: E402


def cell_text(c, cv):
    v = c.value
    if isinstance(v, str) and v.upper().startswith("=HYPERLINK") and cv is not None and cv.value:
        return str(cv.value)
    if isinstance(v, str) and v.upper().startswith("=HYPERLINK"):
        lits = [x.replace('""', '"') for x in re.findall(r'"((?:[^"]|"")*)"', v)]
        return "\n".join(lits[1:]) if len(lits) > 1 else ""   # bỏ literal đầu (URL)
    if isinstance(v, str) and v.startswith("="):            # công thức khác: lấy giá trị Excel đã tính (không có thì để trống)
        return "" if cv is None or cv.value is None else str(cv.value)
    if v is None: return ""
    return str(v)


def flat(s):
    return s.replace("\r", "").replace("\n", " ⏎ ")


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    f = a[0]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    wb = openpyxl.load_workbook(f)
    wv = openpyxl.load_workbook(f, data_only=True)
    out = []
    if "--tc" in a:
        ws, hr, dr, cot, nguon = tim_khuon(wb)
        wsv = wv[ws.title]
        out.append(f"# TC: {os.path.basename(f)} | sheet '{ws.title}' | tiêu đề dòng {hr} | cột: {nguon}")
        for r in range(1, hr):                                   # thông tin đầu sheet (mã tính năng, yêu cầu…)
            cells = [flat(cell_text(ws.cell(r, c), wsv.cell(r, c))) for c in range(1, min(ws.max_column, 12) + 1)]
            if any(cells): out.append(f"{r}\t" + " | ".join(x for x in cells if x))
        ids = opt("--ids"); lo, hi = (ids.split(":") + [None])[:2] if ids else (None, None)
        t = lambda r, k: cell_text(ws.cell(r, cot[k]), wsv.cell(r, cot[k])) if k in cot else ""
        for r in range(dr, ws.max_row + 1):
            id_ = ws.cell(r, cot["id"]).value
            if not id_: continue
            if not la_id(id_):
                out.append(f"\n## NHÓM (dòng {r}): {flat(str(id_))}"); continue
            id_ = str(id_).strip().strip("[]")
            if lo and id_ < lo: continue
            if hi and id_ > hi: continue
            mota = " / ".join(x for x in (t(r, "l1"), t(r, "l2"), t(r, "l3")) if x) or "(như trên)"
            pl = " · ".join(x for x in (t(r, "type"), t(r, "priority")) if x)
            out.append(f"\n### [{r}] {id_} | {flat(mota)} | {pl}")
            out.append("PRE: " + flat(t(r, "pre")))
            if "data" in cot: out.append("DỮ LIỆU: " + flat(t(r, "data")))
            out.append("BƯỚC: " + flat(t(r, "steps")))
            out.append("KQ: " + flat(t(r, "expected")))
            if "--notes" in a: out.append("GHI CHÚ: " + flat(t(r, "notes")))
        cc = CFG["tc"].get("can_confirm_sheet")
        if cc and cc in wb.sheetnames:
            out.append(f"\n## SHEET {cc}")
            for r in wb[cc].iter_rows(min_row=2, values_only=True):
                if any(r): out.append(" | ".join(flat(str(x or "")) for x in r[:6]))
    else:
        want = opt("--sheets"); want = [s.strip() for s in want.split(",")] if want else None
        for ws, wsv in zip(wb.worksheets, wv.worksheets):
            if want and ws.title not in want: continue
            out.append(f"\n##### SHEET: {ws.title} ({ws.max_row} dòng)")
            for r in range(1, ws.max_row + 1):
                cells = [flat(cell_text(ws.cell(r, c), wsv.cell(r, c))) for c in range(1, ws.max_column + 1)]
                if any(cells): out.append(f"{r}\t" + "\t".join(cells))
    txt = "\n".join(out)
    o = opt("--out")
    if o: open(o, "w", encoding="utf-8").write(txt); print(f"OK {o}: {len(txt):,} ký tự")
    else: print(txt)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
