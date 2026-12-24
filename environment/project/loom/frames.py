"""Frames, upvalues and function construction."""

from dataclasses import dataclass

from .syntax import LoomError


@dataclass
class Cell:
    value: object


@dataclass
class Function:
    node: object
    plan: object
    captures: dict


class Frame:
    def __init__(self, captures=None):
        self.local = {}
        self.captures = {} if captures is None else captures
        self.exports = []

    def slot(self, ref, node):
        if ref is not None:
            depth, name = ref
            cell = self.local.get(name) if depth == 0 else self.captures.get(ref)
            if cell is not None:
                return cell
        spelling = getattr(node, "id", getattr(node, "name", "?"))
        raise LoomError("unbound", node, spelling)

    def make(self, node, plan):
        own = self.local[node.name] = Cell(None)
        table = {}
        for depth, name in plan.free[node]:
            key = (depth, name)
            table[key] = self.slot((depth - 1, name), node)
            self.exports.append((table, key))
        own.value = Function(node, plan, table)

    def close(self):
        for table, key in self.exports:
            table[key] = Cell(table[key].value)
        self.exports.clear()
        self.local.clear()
