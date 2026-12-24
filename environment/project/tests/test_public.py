from pathlib import Path

import pytest

from loom import VM, LoomError, run


def test_reproduction():
    script = Path(__file__).resolve().parents[1] / "repro.loom"
    assert run(script.read_text(encoding="utf-8")) == (1, 1, 11, 2, 11)


def test_single_counter():
    assert run("""def counter(n):
    def step():
        n = n + 1
        return n
    return step
f: local = counter(4)
(f(), f())""") == (5, 6)


def test_live_updates():
    assert (
        run("""x: local = 6
def read():
    return x
x = 9
read()""")
        == 9
    )


def test_recursive():
    assert (
        run("""def fact(n):
    if n <= 1:
        return 1
    return n * fact(n-1)
fact(6)""")
        == 720
    )


def test_name_error():
    with pytest.raises(LoomError) as exc:
        VM().load("x: local = 1\nmissing")
    assert (exc.value.line, exc.value.column) == (2, 1)
