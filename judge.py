"""Rebuild a candidate and run the same checks as the container verifier."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
raise SystemExit(
    subprocess.call([sys.executable, str(root / "tests/judge_core.py"), *sys.argv[1:]])
)
