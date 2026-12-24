"""Parse a deliberately small Python-shaped grammar. Never execute host code."""

import ast


class LoomError(Exception):
    def __init__(self, kind, node, detail):
        self.kind = kind
        self.line = node.lineno
        self.column = node.col_offset + 1
        self.detail = detail
        super().__init__(f"{kind} at {self.line}:{self.column}: {detail}")


ALLOWED = (
    ast.Module,
    ast.FunctionDef,
    ast.arguments,
    ast.arg,
    ast.Return,
    ast.AnnAssign,
    ast.Assign,
    ast.Expr,
    ast.Name,
    ast.Load,
    ast.Store,
    ast.Tuple,
    ast.Subscript,
    ast.If,
    ast.BinOp,
    ast.UnaryOp,
    ast.USub,
    ast.Compare,
    ast.Constant,
    ast.Call,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.FloorDiv,
    ast.Mod,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.Eq,
    ast.NotEq,
    ast.Raise,
    ast.Try,
    ast.ExceptHandler,
    ast.Pass,
)


def parse(text):
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            raise LoomError("syntax", node, type(node).__name__)
        if isinstance(node, ast.FunctionDef):
            p = node.args
            if (
                p.posonlyargs
                or p.kwonlyargs
                or p.vararg
                or p.kwarg
                or p.defaults
                or node.decorator_list
                or node.returns
                or node.type_params
                or any(a.annotation for a in p.args)
                or len({a.arg for a in p.args}) != len(p.args)
            ):
                raise LoomError("syntax", node, "plain positional arguments only")
        if isinstance(node, ast.Assign):
            if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                raise LoomError("syntax", node, "single name expected")
        if isinstance(node, ast.AnnAssign):
            if (
                not isinstance(node.target, ast.Name)
                or not isinstance(node.annotation, ast.Name)
                or node.annotation.id != "local"
                or node.value is None
            ):
                raise LoomError("syntax", node, "use x: local = value")
        if isinstance(node, ast.Compare) and len(node.ops) != 1:
            raise LoomError("syntax", node, "one comparison only")
        if isinstance(node, ast.Try) and (
            node.orelse
            or node.finalbody
            or len(node.handlers) != 1
            or node.handlers[0].type
            or node.handlers[0].name
        ):
            raise LoomError("syntax", node, "try / bare except only")
        if isinstance(node, ast.Raise) and (node.cause or not node.exc):
            raise LoomError("syntax", node, "raise a value")
        if isinstance(node, ast.Constant) and type(node.value) not in (
            int,
            bool,
            type(None),
            str,
        ):
            raise LoomError("syntax", node, "literal not supported")
    return tree
