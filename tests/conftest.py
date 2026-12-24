import os
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import copytree

root = Path(__file__).resolve().parents[1]
if "LOOM_PROJECT" in os.environ:
    project = Path(os.environ["LOOM_PROJECT"])
else:
    sandbox = tempfile.TemporaryDirectory()
    project = Path(sandbox.name) / "project"
    copytree(root / "environment/project", project)
    subprocess.run(
        ["git", "apply", str(root / "solution/fix.patch")], cwd=project, check=True
    )
sys.path.insert(0, str(project))
