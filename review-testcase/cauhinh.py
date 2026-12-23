"""Cấu hình của skill review-testcase (dùng chung cho mọi script).

Thứ tự tìm file cấu hình (lấy file đầu tiên thấy):
  1. biến môi trường REVIEW_TC_CONFIG (đường dẫn file .json)
  2. review-testcase.json ở thư mục hiện tại, rồi các thư mục cha
  3. review-testcase.json cạnh file này (thư mục skill)
Không có file nào → dùng MAC_DINH bên dưới. Mẫu: review-testcase.example.json.

  python -I cauhinh.py        # in cấu hình đang dùng + file nguồn
"""
import json, os, sys

TEN = "review-testcase.json"
SKILL = os.path.dirname(os.path.abspath(__file__))

MAC_DINH = {
    # Nguồn SRS:
    #   "git"    : SRS nằm trong một repo git; đọc bản ở `ref` (vd origin/main), có kiểm SRS đổi sau commit TC ghim.
    #   "folder" : SRS là file thường (.md .txt .docx .pdf) trong một thư mục.
    "srs": {
        "type": "git",
        "repo": "",                 # repo git chứa SRS (type git). Trống = thư mục hiện tại
        "ref": "origin/main",       # nhánh/ref đọc bản mới nhất
        "fetch": True,              # git fetch trước khi so (tắt nếu không có mạng/quyền)
        "folder": "",               # thư mục SRS (type folder)
        "file_regex": r"\.(md|markdown|txt|docx|pdf)$",   # file nào được coi là SRS khi tìm theo tên màn
        "path_regex": "",           # (tuỳ chọn) chỉ lấy file có đường dẫn khớp, vd "/srs/"
    },
    "output_dir": "Review",         # kết quả: <output_dir>/<tên màn>/review_lan<N>.md (tương đối thư mục hiện tại)
    "cache_dir": ".review-cache",   # bản text có số dòng của SRS (tương đối thư mục hiện tại)
    # Tiền tố mã yêu cầu trong SRS dùng để đối chiếu độ phủ (do_phu.py)
    "req_prefixes": ["BR", "AC", "POP", "SCR", "UC", "TK", "MSG", "BC", "FR", "NFR", "REQ", "US"],
    # Khuôn file TC. Để trống/null thì script tự dò theo tiêu đề cột.
    "tc": {
        "sheet": None,              # tên sheet chứa TC
        "header_row": None,         # dòng tiêu đề
        "id_regex": r"^[A-Za-z0-9_.]+(?:-[A-Za-z0-9_.]+)*-\d{2,}[a-z]?$",
        "columns": {},              # ép cột: {"id": "A", "steps": "F", "expected": "G", "notes": "K", ...}
        "can_confirm_sheet": "Can confirm",
        "rtm_sheet": "RTM_Coverage",
    },
    "tc_rules": "",                 # (tuỳ chọn) file quy ước viết TC của team, reviewer đọc ở chế độ 1
    "decisions_file": "quyet-dinh-da-chot.md",   # file quyết định đã chốt trong <output_dir>/<tên màn>/
    "language": "vi",               # ngôn ngữ báo cáo: vi | en
}


def _tim():
    p = os.environ.get("REVIEW_TC_CONFIG")
    if p and os.path.exists(p): return os.path.abspath(p)
    d = os.getcwd()
    while True:
        f = os.path.join(d, TEN)
        if os.path.exists(f): return f
        cha = os.path.dirname(d)
        if cha == d: break
        d = cha
    f = os.path.join(SKILL, TEN)
    return f if os.path.exists(f) else None


def _tron(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _tron(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out


def doc():
    f = _tim()
    cfg = dict(MAC_DINH)
    if f:
        try:
            cfg = _tron(MAC_DINH, json.load(open(f, encoding="utf-8")))
        except Exception as e:
            raise SystemExit(f"Lỗi đọc cấu hình {f}: {e}")
    cfg["_file"] = f
    goc = os.path.dirname(f) if f else os.getcwd()          # đường dẫn tương đối tính từ chỗ đặt file cấu hình
    abs_ = lambda p: (p if os.path.isabs(p) else os.path.normpath(os.path.join(goc, p))) if p else p
    cfg["srs"]["repo"] = abs_(cfg["srs"]["repo"]) or goc
    cfg["srs"]["folder"] = abs_(cfg["srs"]["folder"])
    cfg["output_dir"] = abs_(cfg["output_dir"])
    cfg["cache_dir"] = abs_(cfg["cache_dir"])
    cfg["tc_rules"] = abs_(cfg["tc_rules"])
    return cfg


CFG = doc()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("File cấu hình:", CFG["_file"] or "(không có — dùng mặc định)")
    print(json.dumps({k: v for k, v in CFG.items() if k != "_file"}, ensure_ascii=False, indent=1))
