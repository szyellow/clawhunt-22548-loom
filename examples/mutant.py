"""Small original probes, only the named isolated rules are implemented here."""
import random
from collections import defaultdict
import pytest

cases = pytest.mark.parametrize("seed", range(64))

class Frame:
    def __init__(self, outer=None):
        self.outer, self.cells = outer, {}
    def declare(self, name, value):
        self.cells[name] = [value]
    def bind(self, name):
        env=self
        while env is not None:
            if name in env.cells:
                return env.cells[name].copy()
            env=env.outer
        raise NameError(name)

def pair(n):
    parent=Frame()
    parent.declare("n",n)
    a,b=Frame(parent),Frame(parent)
    write=a.bind("n")
    read=b.bind("n")
    a.declare("n",999)
    def inc():
        write[0]+=1
        return write[0]
    return inc,lambda:read[0],lambda:a.bind("n")[0]

@cases
def test_closure(seed):
    a,peek,shadow=pair(seed)
    b,other,_=pair(seed+10)
    assert (a(),peek(),b(),a(),other(),shadow())==(seed+1,seed+1,seed+11,seed+2,seed+11,999)
    with pytest.raises(NameError):
        Frame().bind("n")

