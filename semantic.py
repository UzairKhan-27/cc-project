# src/semantic.py
from src.ast import *

class SemanticError(Exception):
    pass

class SemanticAnalyzer:
    def __init__(self):
        self.symbols = [{}]  # scope stack

    def enter_scope(self):
        self.symbols.append({})

    def exit_scope(self):
        self.symbols.pop()

    def declare(self, name):
        self.symbols[-1][name] = True

    def is_declared(self, name):
        return any(name in s for s in reversed(self.symbols))

    def analyze(self, node):
        if isinstance(node, Program):
            for stmt in node.statements: self.analyze(stmt)
        elif isinstance(node, Let):
            self.declare(node.name)
            self.analyze(node.value)
        elif isinstance(node, Assign):
            if not self.is_declared(node.name):
                raise SemanticError(f"Variable '{node.name}' used before declaration")
            self.analyze(node.value)
        elif isinstance(node, Print):
            for arg in node.args: self.analyze(arg)
        elif isinstance(node, If):
            self.analyze(node.cond)
            for s in node.then_body: self.analyze(s)
            for s in node.else_body: self.analyze(s)
        elif isinstance(node, For):
            self.analyze(node.start)
            self.analyze(node.end)
            self.analyze(node.step)
            self.enter_scope()
            self.declare(node.var)
            for s in node.body: self.analyze(s)
            self.exit_scope()
        elif isinstance(node, (BinOp, UnaryOp)):
            self.analyze(node.left) if hasattr(node,"left") else None
            self.analyze(node.right) if hasattr(node,"right") else None
            self.analyze(node.expr) if hasattr(node,"expr") else None
        elif isinstance(node, Var):
            if not self.is_declared(node.name):
                raise SemanticError(f"Variable '{node.name}' used before declaration")
        elif isinstance(node, (Number,String)):
            pass

