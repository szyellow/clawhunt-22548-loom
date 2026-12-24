import gc
import weakref

from loom import VM


class Marker:
    pass


def test_module_release():
    vm = VM()
    junk = Marker()
    ref = weakref.ref(junk)
    f = vm.load(
        """def keep():
    return 1
keep""",
        {"unrelated": junk},
    )
    del junk
    gc.collect()
    assert ref() is None
    assert vm.call(f) == 1


def test_selective_capture():
    vm = VM()
    factory = vm.load("""def make(kept, discard):
    def dead():
        return discard
    def middle():
        def leaf():
            return kept
        return leaf
    return middle
make""")
    a, b = Marker(), Marker()
    ra, rb = weakref.ref(a), weakref.ref(b)
    middle = vm.call(factory, a, b)
    del a, b, factory
    gc.collect()
    assert rb() is None
    leaf = vm.call(middle)
    del middle
    gc.collect()
    assert ra() is not None and vm.call(leaf) is ra()
    del leaf
    gc.collect()
    assert ra() is None


def test_overwrite_release():
    vm = VM()
    obj = Marker()
    ref = weakref.ref(obj)
    put, get = vm.load(
        """def put(value):
    x = value
def get():
    return x
(put, get)""",
        {"x": obj},
    )
    del obj
    gc.collect()
    assert ref() is not None and vm.call(get) is ref()
    vm.call(put, 37)
    gc.collect()
    assert ref() is None and vm.call(get) == 37
