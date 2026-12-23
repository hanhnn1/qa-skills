"""Tìm SRS đúng cho bộ TC và (với SRS trong git) kiểm SRS có bản mới hơn bản TC đã trích dẫn không.
Chỉ liệt kê/so sánh, không đọc nội dung SRS (đọc bằng srs_dump.py).

  python -I find_srs.py --tc <file_tc.xlsx>      # SRS mà bộ TC trích dẫn (link git hoặc tên file SRS trong ô của TC)
  python -I find_srs.py --menu "<tên màn/tính năng>"   # liệt kê file SRS ứng viên theo tên
Nguồn SRS lấy từ cấu hình (srs.type = git | folder; xem cauhinh.py / review-testcase.json).
"""
import os, re, sys, subprocess, unicodedata
from urllib.parse import unquote
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CFG  # noqa: E402

S = CFG["srs"]
REPO, REF, LOAI = S["repo"], S["ref"], S["type"]
FILE_RX = re.compile(S["file_regex"], re.I)
PATH_RX = re.compile(S["path_regex"], re.I) if S.get("path_regex") else None
# link tới file trong git: Bitbucket /src/<sha>/<path>, GitHub /blob/<sha>/<path>, GitLab /-/blob/<sha>/<path>
LINK_RX = re.compile(r"/(?:src|blob|-/blob)/([0-9a-f]{7,40})/([^\"'\s)\]]+)")


def git(*a, timeout=120):
    r = subprocess.run(["git", "-c", "core.quotepath=false", "-C", REPO, *a], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def fetch():
    if not S.get("fetch", True):
        print("[git] không fetch (srs.fetch = false): bản đang có trên máy, CHƯA xác nhận là mới nhất")
    else:
        try:
            rc, _, err = git("fetch", "--quiet", REF.split("/")[0] if "/" in REF else "origin", timeout=90)
        except Exception as e:
            rc, err = 1, str(e)
        print("[git] FETCH OK" if rc == 0 else f"[git] FETCH LỖI (dùng bản đang có, CHƯA xác nhận là mới nhất): {err[:120]}")
    _, head, _ = git("log", "-1", "--format=%h %cs %s", REF)
    _, local, _ = git("log", "-1", "--format=%h %cs", "HEAD")
    print(f"[git] {REF}: {head}\n[git] HEAD trên máy: {local}")


def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def la_srs(p):
    return bool(FILE_RX.search(p)) and (PATH_RX is None or bool(PATH_RX.search(p.replace("\\", "/"))))


def ds_file():
    """Danh sách file SRS (đường dẫn trong repo, hoặc đường dẫn tuyệt đối trong thư mục)."""
    if LOAI == "git":
        _, files, _ = git("ls-tree", "-r", "--name-only", REF)
        return [f for f in files.splitlines() if la_srs(f)]
    if not S["folder"] or not os.path.isdir(S["folder"]):
        raise SystemExit(f"srs.type = folder nhưng thư mục SRS không có: '{S['folder']}' — khai báo srs.folder trong review-testcase.json.")
    out = []
    for d, _, fs in os.walk(S["folder"]):
        out += [os.path.join(d, f) for f in fs if la_srs(os.path.join(d, f)) and not f.startswith("~$")]
    return out


def chu_trong_tc(path):
    """Mọi chữ trong các ô của file TC (kể cả chuỗi trong công thức HYPERLINK)."""
    wb = openpyxl.load_workbook(path)
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for v in row:
                if isinstance(v, str): yield ws.title, v


def from_tc(path):
    print(f"[TC] {os.path.basename(path)}")
    if LOAI == "git":
        refs = {}
        for _, v in chu_trong_tc(path):
            for m in LINK_RX.finditer(v):
                p = unquote(m.group(2)).split("?")[0].split("#")[0]
                if not la_srs(p): continue
                k = (m.group(1)[:7], p)
                refs[k] = refs.get(k, 0) + 1
        if not refs:
            print("[TC] Không thấy link SRS (git) trong file TC -> dùng --menu theo tên tính năng, hoặc hỏi user."); return
        fetch()
        for (c, p), n in sorted(refs.items(), key=lambda x: -x[1]):
            rc, _, _ = git("cat-file", "-e", f"{REF}:{p}")
            print(f"\n[SRS] {p}\n      commit TC ghim: {c} ({n} ô dẫn) | có ở {REF}: {'có' if rc == 0 else 'KHÔNG (đã đổi tên/xoá?)'}")
            if rc != 0: continue
            _, d, _ = git("log", "-1", "--format=%h %cs", REF, "--", p)
            _, stat, _ = git("diff", "--shortstat", c, REF, "--", p)
            print(f"      sửa lần cuối: {d}\n      thay đổi từ {c}: {stat or 'KHÔNG ĐỔI'}")
            if stat:
                _, lg, _ = git("log", "--format=      %h %cs %s", f"{c}..{REF}", "--", p)
                print(lg[:800])
        print(f'\nĐọc bản mới nhất: python -I srs_dump.py "{REF}:<đường dẫn ở trên>"')
    else:
        files = ds_file()
        ten = {os.path.splitext(os.path.basename(f))[0]: f for f in files}
        gap = {}
        for _, v in chu_trong_tc(path):
            nv = norm(v)
            for t, f in ten.items():
                if len(norm(t)) > 4 and norm(t) in nv: gap[f] = gap.get(f, 0) + 1
        if not gap:
            print("[TC] TC không nhắc tên file SRS nào trong thư mục -> dùng --menu theo tên tính năng, hoặc hỏi user."); return
        for f, n in sorted(gap.items(), key=lambda x: -x[1]):
            print(f"[SRS] {f}  ({n} ô nhắc tên; sửa lần cuối {__import__('datetime').date.fromtimestamp(os.path.getmtime(f))})")
        print('\nĐọc: python -I srs_dump.py "<đường dẫn file ở trên>"')


def from_menu(q):
    if LOAI == "git": fetch()
    toks = [t for t in norm(q).split() if len(t) > 1]
    qc = norm(q).replace(" ", "")
    cands = []
    for f in ds_file():
        nf = norm(f); nc = nf.replace(" ", "")
        sc = sum((t in nf) or (t in nc) for t in toks) + (len(toks) if qc and qc in nc else 0)
        if sc: cands.append((sc, f))
    cands.sort(key=lambda x: (-x[0], x[1]))
    print(f"\n[MENU] '{q}' -> {len(cands)} file khớp (hiện tối đa 20; điểm cao = khớp nhiều từ khoá/khớp cả cụm):")
    for sc, f in cands[:20]:
        d = git("log", "-1", "--format=%h %cs", REF, "--", f)[1] if LOAI == "git" else ""
        print(f"  {sc}  {f}   {('[' + d + ']') if d else ''}")
    if not cands: print("  Không có ứng viên -> hỏi user.")
    print("\nNhiều ứng viên không phân biệt được: hỏi user. Nhớ đọc cả tài liệu SRS dùng chung mà SRS chính dẫn chiếu.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if "--tc" in a: from_tc(a[a.index("--tc") + 1])
    elif "--menu" in a: from_menu(a[a.index("--menu") + 1])
    else: print(__doc__)
