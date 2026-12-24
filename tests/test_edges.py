import pytest
from loom import VM, LoomError, run


def test_unwind():
    assert run("""save: local = None
def arm(n):
    def inc():
        n = n + 1
        return n
    def peek():
        return n
    save = (inc, peek)
    raise 42
try:
    arm(3)
except:
    pass
(save[1](), save[0](), save[1]())""") == (3, 4, 4)


def test_recursive_generations():
    assert run("""def descend(n):
    def step():
        n = n + 10
        return n
    def peek():
        return n
    if n == 0:
        return (step, peek)
    return (step, peek, descend(n-1))
p: local = descend(2)
q: local = p[2]
r: local = q[2]
(p[0](), q[0](), r[0](), q[1](), p[1](), r[1]())""") == (12, 11, 10, 11, 12, 10)


def test_escaped_recursion():
    vm = VM()
    fn = vm.load("""def build(offset):
    def rec(n):
        if n == 0:
            return offset
        return rec(n-1) + 1
    return rec
build(7)""")
    assert vm.call(fn, 5) == 12


@pytest.mark.parametrize(
    ("expr", "column"), [("return missing", 16), ("missing = 3", 9)]
)
def test_unbound(expr, column):
    vm = VM()
    callback = vm.load(f"""def f(flag):
    if flag:
        {expr}
    return 5
missing: local = 10
f""")
    assert vm.call(callback, False) == 5
    with pytest.raises(LoomError) as err:
        vm.call(callback, True)
    x = err.value
    assert (x.kind, x.detail, x.line, x.column) == ("unbound", "missing", 3, column)


def test_caller_shadow():
    assert (
        run("""x: local = 31
def f():
    return x
def call(x):
    return f()
call(50)""")
        == 31
    )


def test_handler_does_not_mask_errors():
    with pytest.raises(LoomError, match="unbound"):
        run("""try:
    lost = 5
except:
    pass""")


def test_declaration_conflict():
    with pytest.raises(LoomError, match="duplicate"):
        run("a: local = 1\na: local = 2")
