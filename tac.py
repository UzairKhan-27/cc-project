# src/tac.py
from src.ast import *

class TACEmitter:
    def __init__(self):
        self.temp_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def emit(self, node):
        """Emit TAC for the whole program."""
        return self.gen(node)

    def gen(self, node):
        if isinstance(node, Program):
            tac = []
            for stmt in node.statements:
                tac.extend(self.gen(stmt))
            return tac

        elif isinstance(node, Let):
            value = self.gen_expr(node.value)
            return [("assign", node.name, value)]

        elif isinstance(node, Assign):
            value = self.gen_expr(node.value)
            return [("assign", node.name, value)]

        elif isinstance(node, Print):
            args = [self.gen_expr(a) for a in node.args]
            return [("print", args)]

        elif isinstance(node, If):
            cond = self.gen_expr(node.cond)
            then_tac = []
            for stmt in node.then_body:
                then_tac.extend(self.gen(stmt))
            else_tac = []
            if node.else_body:
                for stmt in node.else_body:
                    else_tac.extend(self.gen(stmt))
            return [("if", cond, then_tac, else_tac)]

        elif isinstance(node, For):
            start = self.gen_expr(node.start)
            end = self.gen_expr(node.end)
            step = self.gen_expr(node.step)
            body_tac = []
            for stmt in node.body:
                body_tac.extend(self.gen(stmt))
            return [("for", node.var, start, end, step, body_tac)]

    def gen_expr(self, node):
        if isinstance(node, Number):
            return str(node.value)
        if isinstance(node, String):
            return f'"{node.value}"'
        if isinstance(node, Var):
            return node.name
        if isinstance(node, BinOp):
            left = self.gen_expr(node.left)
            right = self.gen_expr(node.right)
            return f"({left} {node.op} {right})"
        if isinstance(node, UnaryOp):
            expr = self.gen_expr(node.expr)
            if node.op == "neg":
                return f"-{expr}"
            if node.op == "not":
                return f"not {expr}"

