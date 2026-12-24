"""Reproducible grading in a fresh directory. Only run reviewed patches locally."""

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PATCH = {
    "solution": "solution/fix.patch",
    "mutant": "solution/mutant.patch",
    "trial": "trial/answer.patch",
}
ALLOWED = {
    "loom/resolve.py",
    "loom/frames.py",
    "loom/runtime.py",
    "tests/test_regression.py",
}
WEIGHTS = {
    "core": 20,
    "edges": 20,
    "public": 20,
    "lifetime": 15,
    "regression": 15,
    "scope": 5,
    "style": 5,
}
EXPECTED = [1, 1, 11, 2, 11]


def grade(mode, project, out, tmp):
    out.mkdir(parents=True, exist_ok=True)
    base = HERE / "pristine"
    work = tmp / "work"
    old = tmp / "old"
    shutil.copytree(base, work)
    shutil.copytree(base, old)
    env = dict(
        os.environ,
        PYTHONDONTWRITEBYTECODE="1",
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONUTF8="1",
        PYTHONHASHSEED="0",
        PYTEST_ADDOPTS="",
        PYTHONPATH="",
    )
    py = sys.executable
    records = {}
    blockers = []
    result = {}

    def clean(s):
        for path, alias in [
            (tmp, "<temp>"),
            (ROOT, "<task>"),
            (Path(sys.prefix), "<python>"),
            (Path.home(), "<home>"),
        ]:
            if path != Path(path.anchor):
                s = s.replace(str(path), alias).replace(path.as_posix(), alias)
        for source in (work, old):
            if HERE.drive != source.drive:
                continue
            rel = os.path.relpath(HERE, source)
            s = s.replace(rel, "tests").replace(rel.replace(os.sep, "/"), "tests")
        return s

    def call(tag, cmd, cwd=work):
        try:
            x = subprocess.run(
                cmd,
                check=False,
                cwd=cwd,
                env=dict(env, LOOM_PROJECT=str(cwd)),
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            code, text = x.returncode, x.stdout + x.stderr
        except (subprocess.TimeoutExpired, OSError) as error:
            code, text = 124, str(error)
        records[tag] = {
            "command": clean(" ".join(map(str, cmd))).replace(clean(py), "python"),
            "exit": code,
            "output": clean(text.strip())[:2500],
        }
        return code, text

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=work, env=env).decode()

    git("init", "-q")
    git("config", "core.autocrlf", "false")
    git("add", "-f", ".")
    if mode == "candidate":
        # Compare with the index of a trusted, untouched copy.
        for path in work.iterdir():
            if path.name != ".git":
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
        if any(p.is_symlink() for p in project.rglob("*")):
            raise ValueError("symlink in candidate")
        shutil.copytree(
            project,
            work,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(
                ".git", "__pycache__", ".pytest_cache", ".ruff_cache", "*.pyc"
            ),
        )
    elif mode in PATCH:
        git("apply", "--whitespace=nowarn", str(ROOT / PATCH[mode]))
    git("add", "-N", "-f", ".")
    changed = (
        sorted(git("diff", "--name-only", "-z").strip("\0").split("\0"))
        if git("diff", "--name-only")
        else []
    )
    result["scope"] = set(changed) <= ALLOWED
    if not result["scope"]:
        blockers.append("protected_files_changed")
        # Trust only original non-editable files for the behavioral checks.
        for name in changed:
            if name not in ALLOWED:
                if (base / name).is_file():
                    (work / name).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(base / name, work / name)
                else:
                    (work / name).unlink(missing_ok=True)
    for name in ALLOWED:
        path = work / name
        if path.is_file():
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            if any(
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id in {"eval", "exec", "compile"}
                for n in ast.walk(tree)
            ):
                blockers.append("forbidden_host_call")
    code, stdout = call("repro", [py, "-m", "loom", "repro.loom"])
    try:
        actual = json.loads(stdout)
    except ValueError:
        actual = None
    if code or not isinstance(actual, list):
        blockers.append("cannot_start")
    if actual != EXPECTED:
        blockers.append("repro_capture")
    mismatch = next(
        (
            i
            for i in range(
                max(len(EXPECTED), len(actual) if isinstance(actual, list) else 0)
            )
            if not isinstance(actual, list)
            or i >= len(actual)
            or i >= len(EXPECTED)
            or actual[i] != EXPECTED[i]
        ),
        None,
    )

    def check(tag, target, cwd=work):
        xml = out / (tag + ".xml")
        xml.unlink(missing_ok=True)
        rc, _ = call(
            tag,
            [
                py,
                "-m",
                "pytest",
                "-p",
                "no:cacheprovider",
                "-q",
                "--tb=short",
                "--rootdir=" + str(HERE if Path(target).is_absolute() else cwd),
                target,
                "--junitxml=" + str(xml),
            ],
            cwd,
        )
        if not xml.exists():
            return False
        data = ET.parse(xml)
        for item in data.iter():
            item.attrib.pop("hostname", None)
            for k, v in item.attrib.items():
                item.attrib[k] = clean(v)
            if item.text:
                item.text = clean(item.text)
        data.write(xml, encoding="utf-8", xml_declaration=True)
        cases = data.findall(".//testcase")
        failed = [
            c.get("name")
            for c in cases
            if c.find("failure") is not None or c.find("error") is not None
        ]
        skipped = len(data.findall(".//skipped"))
        records[tag].update(tests=len(cases), failed=failed, skipped=skipped)
        if tag == "negative":
            return rc == 1 and any(
                "assert " in f.get("message", "")
                or "AssertionError" in f.get("message", "")
                for f in data.findall(".//failure")
            )
        return rc == 0 and bool(cases) and not failed and skipped == 0

    for tag, file in [
        ("core", "test_closure"),
        ("edges", "test_edges"),
        ("lifetime", "test_lifetime"),
    ]:
        result[tag] = check(tag, str(HERE / (file + ".py")))
    result["public"] = check("public", "tests/test_public.py")
    reg = "tests/test_regression.py"
    result["regression"] = False
    if (work / reg).is_file():
        shutil.copyfile(work / reg, old / reg)
        passes = check("positive", reg)
        detects = check("negative", reg, old)
        result["regression"] = passes and detects
    result["style"] = (
        call("style", [py, "-m", "ruff", "check", "--no-cache", "."])[0] == 0
    )
    if "test_isolation" in records["core"].get("failed", []):
        blockers.append("instance_leak_or_loss")
    if "test_selective_capture" in records["lifetime"].get("failed", []) and any(
        "unbound" in r["output"] for r in [records["lifetime"]]
    ):
        blockers.append("captured_object_missing")
    if not result["core"] or any(
        name
        in {
            "test_unwind",
            "test_recursive_generations",
            "test_escaped_recursion",
            "test_caller_shadow",
        }
        for name in records["edges"].get("failed", [])
    ):
        blockers.append("capture_semantics")
    points = {k: w if result[k] else 0 for k, w in WEIGHTS.items()}
    total = sum(points.values())
    accepted = total == 100 and not blockers
    report = {
        "variant": mode,
        "points": points,
        "score": total,
        "blockers": blockers,
        "accepted": accepted,
        "input": (base / "repro.loom").read_text(encoding="utf-8"),
        "expected": EXPECTED,
        "actual": actual,
        "first_difference_zero_based": mismatch,
        "changed": changed,
        "checks": records,
    }
    (out / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(mode, total, points, blockers, "PASS" if accepted else "FAIL")
    return accepted


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["starter", *PATCH, "candidate"])
    parser.add_argument("--project", type=Path, default=Path("/app"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--reward", type=Path)
    args = parser.parse_args()
    destination = args.out or ROOT / "runs" / args.mode
    with tempfile.TemporaryDirectory() as tmp:
        passed = grade(
            args.mode, args.project.resolve(), destination.resolve(), Path(tmp)
        )
    if args.reward:
        args.reward.write_text("1\n" if passed else "0\n", encoding="ascii")
    sys.exit(0 if passed else 1)
