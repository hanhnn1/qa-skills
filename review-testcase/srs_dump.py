"""Đọc SRS MỘT lần ra file text có số dòng (cache theo nội dung) để tra bằng Grep/Read, không đọc lại nhiều lần.

  python -I srs_dump.py "<ref>:<đường dẫn trong repo>" [--repo <repo git>]     # SRS trong git (vd "origin/main:srs/Dang nhap.md")
  python -I srs_dump.py "<file SRS>"                                          # file thường: .md .txt .docx .pdf
In ra đường dẫn file cache trong <cache_dir> (mỗi dòng "NNNNN| nội dung"; trích dẫn SRS dạng file:dòng dùng đúng số này).
Cùng nội dung thì dùng lại cache. .docx đọc bằng python-docx nếu có, không thì tự tách chữ từ XML; .pdf cần pypdf."""
import hashlib, html, os, re, subprocess, sys, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cauhinh import CFG  # noqa: E402

REPO = CFG["srs"]["repo"]
CACHE = CFG["cache_dir"]


def _docx_text(p):
    try:
        import docx  # python-docx
    except ImportError:
        xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")
        out = ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", para)) for para in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)]
        return html.unescape("\n".join(out))
    d = docx.Document(p)
    out = [x.text for x in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            out.append(" | ".join(c.text.strip() for c in r.cells))
    return "\n".join(out)


def _pdf_text(p):
    try:
        from pypdf import PdfReader
    except ImportError:
        raise SystemExit("Đọc PDF cần thư viện pypdf (pip install pypdf), hoặc chuyển SRS sang .md/.docx.")
    return "\n".join((pg.extract_text() or "") for pg in PdfReader(p).pages)


def _ghi(text, key, ten):
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, "%s_%s.txt" % (key[:7], re.sub(r"[^\w.-]+", "_", ten)))
    if not os.path.exists(out):
        with open(out, "w", encoding="utf-8") as f:
            for i, l in enumerate(text.splitlines(), 1):
                f.write("%05d| %s\n" % (i, l))
    return out


def _tach(raw_or_path, ext, is_path):
    if ext == ".docx": return _docx_text(raw_or_path)
    if ext == ".pdf": return _pdf_text(raw_or_path)
    return (open(raw_or_path, "rb").read() if is_path else raw_or_path).decode("utf-8", "replace")


def dump(spec, repo=REPO):
    """spec = đường dẫn file có thật, hoặc '<ref>:<đường dẫn trong repo git>'."""
    if os.path.isfile(spec):
        raw = open(spec, "rb").read()
        return _ghi(_tach(spec, os.path.splitext(spec)[1].lower(), True), hashlib.sha1(raw).hexdigest(), os.path.basename(spec))
    if ":" not in spec:
        raise SystemExit(f"Không thấy file '{spec}' (và không phải dạng <ref>:<đường dẫn> của git).")
    blob = subprocess.run(["git", "-C", repo, "rev-parse", spec], capture_output=True, text=True, encoding="utf-8")
    if blob.returncode != 0:
        raise SystemExit("git rev-parse lỗi: " + blob.stderr.strip()[:200])
    p = spec.split(":", 1)[1]
    key, ten = blob.stdout.strip(), p.rsplit("/", 1)[-1]
    cache = os.path.join(CACHE, "%s_%s.txt" % (key[:7], re.sub(r"[^\w.-]+", "_", ten)))
    if os.path.exists(cache): return cache
    r = subprocess.run(["git", "-C", repo, "show", spec], capture_output=True)
    if r.returncode != 0:
        raise SystemExit("git show lỗi: " + r.stderr.decode("utf-8", "replace").strip()[:200])
    ext = os.path.splitext(p)[1].lower()
    if ext in (".docx", ".pdf"):                       # file nhị phân trong git: ghi tạm rồi tách chữ
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as t:
            t.write(r.stdout); tmp = t.name
        try: text = _tach(tmp, ext, True)
        finally: os.remove(tmp)
    else:
        text = r.stdout.decode("utf-8", "replace")
    return _ghi(text, key, ten)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(1)
    repo = a[a.index("--repo") + 1] if "--repo" in a else REPO
    print(dump(a[0], repo))
