"""Check every file in the distribution without touching newly generated runs."""
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parent
lines = (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
for line in lines:
    expected, name = line.split("  ", 1)
    if sha256((root / name).read_bytes()).hexdigest() != expected:
        raise SystemExit("Mismatch: " + name)
print("Verified", len(lines), "files")
