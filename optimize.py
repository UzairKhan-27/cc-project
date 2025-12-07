# src/optimize.py
from src.ast import *

def fold_program(node):
    if isinstance(node, Program):
        node.statements = [fold_program(s) for s in node.statements]
    elif isinstance(node, Let):
        node.value = fold_program(node.value)
    elif isinstance(node, Assign):
        node.value = fold_program(node.value)
    elif isinstance(node, Print):
        node.args = [fold_program(a) for a in node.args]
    elif isinstance(node, If):
        node.cond = fold_program(node.cond)
        node.then_body = [fold_program(s) for s in node.then_body]
        node.else_body = [fold_program(s) for s in node.else_body]
    elif isinstance(node, For):
        node.start = fold_program(node.start)
        node.end = fold_program(node.end)
        node.step = fold_program(node.step)
        node.body = [fold_program(s) for s in node.body]
    elif isinstance(node, BinOp):
        node.left = fold_program(node.left)
        node.right = fold_program(node.right)
        # Constant folding
        if isinstance(node.left, Number) and isinstance(node.right, Number):
            v = eval(f"{node.left.value}{node.op}{node.right.value}")
            return Number(v)
    elif isinstance(node, UnaryOp):
        node.expr = fold_program(node.expr)
        if isinstance(node.expr, Number):
            return Number(-node.expr.value) if node.op=="neg" else Number(int(not node.expr.value))
    return node
