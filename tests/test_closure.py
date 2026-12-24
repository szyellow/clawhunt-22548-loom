"""Independent oracle. Python lexical nonlocals implement the specified state transitions."""

from random import Random

import pytest
from loom import VM, run

FACTORY = """def pair(n):
    def update(delta):
        n = n + delta
        return n
    def read():
        return n
    return (update, read)
pair"""


def oracle(n):
    def update(delta):
        nonlocal n
        n += delta
        return n

    return update, lambda: n


@pytest.mark.parametrize("seed", range(16))
def test_interleaved(seed):
    rng = Random(seed)
    vm = VM()
    factory = vm.load(FACTORY)
    starts = [seed, seed, -seed, 100]
    expected = [oracle(n) for n in starts]
    actual = [vm.call(factory, n) for n in starts]
    for step in range(24):
        i = rng.randrange(4)
        delta = rng.choice([-7, -1, 1, 3, 9])
        assert vm.call(actual[i][0], delta) == expected[i][0](delta)
        for j in range(4):
            assert vm.call(actual[j][1]) == expected[j][1](), (seed, step, i, delta, j)


def test_isolation():
    vm = VM()
    make = vm.load(FACTORY)
    a, b = vm.call(make, 2), vm.call(make, 2)
    assert [vm.call(p[0], 1) for p in [a, a, b, a, b]] == [3, 4, 3, 5, 4]


def test_assignment_only():
    assert (
        run("""def setup(x):
    def read():
        return x
    def write(y):
        x = y
    return (read, write)
p: local = setup(0)
alias: local = p[1]
alias(13)
p[0]()""")
        == 13
    )


def test_transitive():
    assert run("""x: local = 3
def a():
    def b():
        def c():
            def step(k):
                x = x + k
                return x
            return step
        return c
    return b
f: local = a()()()
g: local = a()()()
(f(1), g(2), f(4), x)""") == (4, 6, 10, 10)


def test_late_shadow():
    assert run("""def box(x):
    def build():
        def early():
            x = x + 1
            return x
        x: local = x + 990
        def late():
            return x
        return (early, late)
    return build
make: local = box(9)
p: local = make()
q: local = make()
(p[0](), p[1](), q[0](), p[1]())""") == (10, 999, 11, 999)
