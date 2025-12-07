# src/parser.py
from src.ast import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ("EOF","",-1)

    def lookahead(self, n):
        pos = self.pos + n
        return self.tokens[pos] if pos < len(self.tokens) else ("EOF","",-1)

    def eat(self, expected_type=None):
        tok = self.current()
        if expected_type and tok[0]!=expected_type:
            raise SyntaxError(f"Expected {expected_type}, got {tok}")
        self.pos += 1
        return tok

    def parse(self):
        statements=[]
        while self.current()[0] != "EOF":
            statements.append(self.statement())
        return Program(statements)

    # --------------------
    # STATEMENTS
    # --------------------
    def statement(self):
        tok = self.current()
        if tok[0]=="LET":
            return self.let_stmt()
        if tok[0]=="ID" and self.lookahead(1)[0]=="ASSIGN":
            return self.assign_stmt()
        if tok[0]=="PRINT":
            return self.print_stmt()
        if tok[0]=="IF":
            return self.if_stmt()
        if tok[0]=="FOR":
            return self.for_stmt()
        raise SyntaxError(f"Unexpected token in statement: {tok}")

    def let_stmt(self):
        self.eat("LET")
        name = self.eat("ID")[1]
        self.eat("ASSIGN")
        expr = self.expr()
        self.eat("SEMI")
        return Let(name, expr)

    def assign_stmt(self):
        name = self.eat("ID")[1]
        self.eat("ASSIGN")
        value = self.expr()
        self.eat("SEMI")
        return Assign(name, value)

    def print_stmt(self):
        self.eat("PRINT")
        self.eat("LPAREN")
        args=[self.expr()]
        while self.current()[0]=="COMMA":
            self.eat("COMMA")
            args.append(self.expr())
        self.eat("RPAREN")
        self.eat("SEMI")
        return Print(args)

    def if_stmt(self):
        self.eat("IF")
        self.eat("LPAREN")
        cond=self.expr()
        self.eat("RPAREN")
        self.eat("LBRACE")
        then_body=[]
        while self.current()[0]!="RBRACE":
            then_body.append(self.statement())
        self.eat("RBRACE")
        else_body=[]
        if self.current()[0]=="ELSE":
            self.eat("ELSE")
            self.eat("LBRACE")
            while self.current()[0]!="RBRACE":
                else_body.append(self.statement())
            self.eat("RBRACE")
        return If(cond, then_body, else_body)

    def for_stmt(self):
        self.eat("FOR")
        var=self.eat("ID")[1]
        self.eat("IN")
        self.eat("SEQ")
        self.eat("LPAREN")
        start=self.expr()
        self.eat("TO")
        end=self.expr()
        step=Number(1)
        if self.current()[0]=="BY":
            self.eat("BY")
            step=self.expr()
        self.eat("RPAREN")
        self.eat("LBRACE")
        body=[]
        while self.current()[0]!="RBRACE":
            body.append(self.statement())
        self.eat("RBRACE")
        self.eat("END")
        return For(var,start,end,step,body)

    # --------------------
    # EXPRESSIONS
    # --------------------
    def expr(self): return self.logical_or()
    def logical_or(self):
        node=self.logical_and()
        while self.current()[0]=="OR":
            self.eat()
            node=BinOp(node,"or",self.logical_and())
        return node
    def logical_and(self):
        node=self.equality()
        while self.current()[0]=="AND":
            self.eat()
            node=BinOp(node,"and",self.equality())
        return node
    def equality(self):
        node=self.relational()
        while self.current()[0] in ("EQEQ","NEQ"):
            tok=self.eat()[0]
            op="==" if tok=="EQEQ" else "!="
            node=BinOp(node,op,self.relational())
        return node
    def relational(self):
        node=self.additive()
        while self.current()[0] in ("LT","LE","GT","GE"):
            tok=self.eat()[0]
            op="<" if tok=="LT" else "<=" if tok=="LE" else ">" if tok=="GT" else ">="
            node=BinOp(node,op,self.additive())
        return node
    def additive(self):
        node=self.multiplicative()
        while self.current()[0] in ("PLUS","MINUS"):
            tok=self.eat()[0]
            op="+" if tok=="PLUS" else "-"
            node=BinOp(node,op,self.multiplicative())
        return node
    def multiplicative(self):
        node=self.unary()
        while self.current()[0] in ("MUL","DIV","MOD"):
            tok=self.eat()[0]
            op="*" if tok=="MUL" else "/" if tok=="DIV" else "%"
            node=BinOp(node,op,self.unary())
        return node
    def unary(self):
        if self.current()[0]=="MINUS":
            self.eat("MINUS")
            return UnaryOp("neg",self.unary())
        if self.current()[0]=="NOT":
            self.eat("NOT")
            return UnaryOp("not",self.unary())
        return self.primary()
    def primary(self):
        tok=self.current()
        if tok[0]=="NUMBER": self.eat("NUMBER"); return Number(int(tok[1]))
        if tok[0]=="STRING": self.eat("STRING"); return String(tok[1])
        if tok[0]=="ID": self.eat("ID"); return Var(tok[1])
        if tok[0]=="LPAREN": self.eat("LPAREN"); node=self.expr(); self.eat("RPAREN"); return node
        raise SyntaxError(f"Unexpected token in expression: {tok}")
