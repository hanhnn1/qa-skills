"""Đối chiếu độ phủ cơ học: mã yêu cầu trong SRS (BR-, AC-, UC-, FR-… theo cấu hình req_prefixes) nào CHƯA xuất hiện
ở bất kỳ ô nào của bộ TC.

  python -I do_phu.py --tc <TC.xlsx> --srs <"ref:đường dẫn" | file SRS> [--srs ...] [--tien-to BR,AC,UC]
Đầu ra: tóm tắt theo tiền tố + danh sách mã SRS chưa có trong TC (kèm file:dòng và câu đầu) để reviewer đánh giá ĐIỂM THIẾU
thay vì đọc song song toàn bộ SRS và TC. Mã không xuất hiện CHƯA chắc là thiếu TC (TC có thể trích dẫn bằng lời / số mục khác),
reviewer phải kiểm từng mã bằng đọc đoạn SRS đó. SRS không dùng mã yêu cầu thì script không giúp được: đối chiếu bằng đọc.
Chỉ đọc."""
import os, re, sys
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CFG  # noqa: E402
from srs_dump import dump  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
a = sys.argv[1:]
if "--tc" not in a or "--srs" not in a: print(__doc__); sys.exit(1)
TC = a[a.index("--tc") + 1]
SRS = [a[i + 1] for i, x in enumerate(a) if x == "--srs"]
TT = a[a.index("--tien-to") + 1].split(",") if "--tien-to" in a else CFG["req_prefixes"]
RE = re.compile(r"\b(%s)[-_ ]?\d[0-9A-Za-z._-]*" % "|".join(map(re.escape, TT)))
norm = lambda s: re.sub(r"[\s_]+", "-", s.strip().upper()).rstrip(".-")

wb = openpyxl.load_workbook(TC, read_only=True, data_only=False)
text = [v for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for v in row if isinstance(v, str)]
trong_tc = {norm(m.group(0)) for t in text for m in RE.finditer(t)}
print("TC: %s | %d mã yêu cầu được nhắc trong TC | tiền tố: %s" % (os.path.basename(TC), len(trong_tc), ",".join(TT)))

for s in SRS:
    f = dump(s)
    thay, dinh_nghia = {}, set()
    for l in open(f, encoding="utf-8", errors="replace").read().splitlines():
        m = re.match(r"^(\d+)\| (.*)$", l)
        n, t = (int(m.group(1)), m.group(2)) if m else (0, l)
        for x in RE.finditer(t):
            k = norm(x.group(0))
            # ưu tiên dòng ĐỊNH NGHĨA (mã đứng đầu dòng/ô đầu bảng/tiêu đề) thay vì lần nhắc đầu tiên (vd bảng lịch sử phiên bản)
            dau = re.match(r"^[\s|*#>\-\d.]*\**\[?" + re.escape(x.group(0)), t) is not None
            if k not in thay or (dau and k not in dinh_nghia):
                thay[k] = (n, t.strip())
                if dau: dinh_nghia.add(k)
    chua = {k: v for k, v in thay.items() if k not in trong_tc}
    print("\n== %s: %d mã trong SRS, %d đã có trong TC, %d CHƯA ==" % (os.path.basename(f), len(thay), len(thay) - len(chua), len(chua)))
    if not thay:
        print("  SRS này không có mã yêu cầu theo các tiền tố trên (đổi req_prefixes trong cấu hình nếu SRS dùng tiền tố khác)."); continue
    by = {}
    for k in thay: by.setdefault(re.match(r"[A-Z]+", k).group(0), [0, 0])[0] += 1
    for k in chua: by[re.match(r"[A-Z]+", k).group(0)][1] += 1
    print("  theo tiền tố (tổng / chưa có):", ", ".join("%s %d/%d" % (p, v[0], v[1]) for p, v in sorted(by.items())))
    for k, (n, t) in sorted(chua.items(), key=lambda z: z[1][0]):
        print("  %-14s %s:%s  %s" % (k, os.path.basename(f), n, t[:110]))
