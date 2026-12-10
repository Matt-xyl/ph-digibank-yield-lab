"""Build a deterministic, allowlisted static archive. No deployment and no network."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import hashlib, io, sys

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "docs"
MEMBERS = (".nojekyll", "README.md", "app.js", "data/rates.json",
           "data/rates.schema.json", "data/source-receipts.json", "guide.html",
           "index.html", "rates.js", "solver.js", "style.css")

def package():
    files = sorted(p.relative_to(WEB).as_posix() for p in WEB.rglob("*") if p.is_file())
    if files != sorted(MEMBERS):
        raise ValueError("The static folder differs from the public file allowlist.")
    buf = io.BytesIO()
    with ZipFile(buf, "w", compression=ZIP_STORED) as z:
        for name in sorted(MEMBERS):
            p = WEB / name
            if p.is_symlink() or not p.resolve().is_relative_to(WEB.resolve()):
                raise ValueError("Symlinks are not part of the static package.")
            info = ZipInfo(name, date_time=(2026,12,10,0,0,0))
            info.compress_type = ZIP_STORED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,p.read_bytes())
    return buf.getvalue()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python package.py OUTPUT.zip")
    out = Path(sys.argv[1]); data = package()
    if out.exists():
        if out.read_bytes() != data:
            raise SystemExit("Refusing to replace a different file; choose a new output filename.")
    else:
        with out.open("xb") as f: f.write(data)
    print(f"{out.name}  SHA-256 {hashlib.sha256(data).hexdigest()}  ({len(MEMBERS)} files)")
