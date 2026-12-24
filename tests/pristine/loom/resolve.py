"""Static links. Slots are addressed by (lexical distance, spelling)."""

import ast

from .syntax import LoomError


class Resolver(ast.NodeVisitor):
    def __init__(self, globals_):
        self.scopes = [set(globals_)]
        self.functions = []
        self.bindings = {}
        self.free = {}

    def declare(self, name, node):
        if name in self.scopes[-1]:
            raise LoomError("duplicate", node, name)
        self.scopes[-1].add(name)

    def visit_FunctionDef(self, node):
        self.declare(node.name, node)
        self.scopes.append({x.arg for x in node.args.args})
        self.functions.append(node)
        self.free[node] = set()
        for line in node.body:
            self.visit(line)
        self.functions.pop()
        self.scopes.pop()

    def visit_AnnAssign(self, node):
        self.visit(node.value)
        self.declare(node.target.id, node.target)

    def visit_Name(self, node):
        for depth, scope in enumerate(reversed(self.scopes)):
            if node.id in scope:
                slot = (depth, node.id)
                self.bindings[node] = slot
                if depth:
                    self.free[self.functions[-1]].add(slot)
                return
        self.bindings[node] = None
