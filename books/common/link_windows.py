import os
from pathlib import Path

if os.name != "nt":
    raise SystemExit("This helper is only needed on Windows.")

books = Path(__file__).resolve().parents[1]
target = r"..\..\common\main.css"

for book in sorted(p for p in books.iterdir() if p.is_dir() and p.name != "common"):
    link = book / "OPS" / "main.css"
    if link.is_symlink() or link.exists():
        link.unlink()
    os.symlink(target, link)
    print(link)
