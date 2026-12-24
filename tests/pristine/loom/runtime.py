"""Tree-walk evaluator. Execution of each function creates one activation."""

import ast
import operator as op

from .frames import Cell, Frame, Function
from .resolve import Resolver
from .syntax import LoomError, parse

OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Lt: op.lt,
    ast.LtE: op.le,
    ast.Gt: op.gt,
    ast.GtE: op.ge,
    ast.Eq: op.eq,
    ast.NotEq: op.ne,
}


class ReturnSignal(Exception):
    pass


class UserSignal(Exception):
    pass


class VM:
    def load(self, text, initial=None):
        tree = parse(text)
        plan = Resolver(initial or {})
        plan.visit(tree)
        scope = Frame()
        for k, v in (initial or {}).items():
            scope.local[k] = Cell(v)
        try:
            return self.block(tree.body, scope, plan)
        finally:
            scope.close()

    def call(self, fn, *args):
        if not isinstance(fn, Function):
            raise TypeError("not a Loom function")
        params = fn.node.args.args
        if len(args) != len(params):
            raise LoomError("arity", fn.node, fn.node.name)
        scope = Frame(fn.captures)
        for name, value in zip(params, args):
            scope.local[name.arg] = Cell(value)
        try:
            self.block(fn.node.body, scope, fn.plan)
        except ReturnSignal as result:
            return result.args[0]
        finally:
            scope.close()
        return None

    def block(self, body, scope, plan):
        result = None

        def expr(node):
            return self.eval(node, scope, plan)

        for node in body:
            result = None
            if isinstance(node, ast.AnnAssign):
                scope.local[node.target.id] = Cell(expr(node.value))
            elif isinstance(node, ast.Assign):
                value = expr(node.value)
                target = node.targets[0]
                scope.slot(plan.bindings[target], target).value = value
            elif isinstance(node, ast.FunctionDef):
                scope.make(node, plan)
            elif isinstance(node, ast.Return):
                raise ReturnSignal(expr(node.value) if node.value else None)
            elif isinstance(node, ast.Expr):
                result = expr(node.value)
            elif isinstance(node, ast.If):
                arm = node.body if expr(node.test) else node.orelse
                self.block(arm, scope, plan)
            elif isinstance(node, ast.Raise):
                raise UserSignal(expr(node.exc))
            elif isinstance(node, ast.Try):
                try:
                    self.block(node.body, scope, plan)
                except UserSignal:
                    self.block(node.handlers[0].body, scope, plan)
            elif not isinstance(node, ast.Pass):
                raise LoomError("syntax", node, "bad statement")
        return result

    def eval(self, node, scope, plan):
        def sub(child):
            return self.eval(child, scope, plan)

        if isinstance(node, ast.Name):
            return scope.slot(plan.bindings[node], node).value
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Tuple):
            return tuple(sub(x) for x in node.elts)
        if isinstance(node, ast.Call):
            return self.call(sub(node.func), *(sub(a) for a in node.args))
        if isinstance(node, ast.Subscript):
            return sub(node.value)[sub(node.slice)]
        if isinstance(node, ast.UnaryOp):
            return -sub(node.operand)
        if isinstance(node, ast.BinOp):
            return OPS[type(node.op)](sub(node.left), sub(node.right))
        if isinstance(node, ast.Compare):
            return OPS[type(node.ops[0])](sub(node.left), sub(node.comparators[0]))
        raise LoomError("syntax", node, "bad expression")


def run(source, initial=None):
    return VM().load(source, initial)
