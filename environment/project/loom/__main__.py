"""Run a .loom file and print its final expression as JSON."""

import json
import sys
from pathlib import Path

from . import run

if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]).read_text(encoding="utf-8")), ensure_ascii=False))
