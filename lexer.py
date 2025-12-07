# src/lexer.py
import re

TOKEN_SPEC = [
    # Keywords
    ("LET",      r"\blet\b"),
    ("FOR",      r"\bfor\b"),
    ("IN",       r"\bin\b"),
    ("SEQ",      r"\bseq\b"),
    ("TO",       r"\bto\b"),
    ("BY",       r"\bby\b"),
    ("IF",       r"\bif\b"),
    ("ELSE",     r"\belse\b"),
    ("END",      r"\bend\b"),
    ("PRINT",    r"\bprint\b"),

    # Literals
    ("NUMBER",   r"\d+"),
    ("STRING",   r'"[^"\n]*"'),

    # Identifiers
    ("ID",       r"[A-Za-z_][A-Za-z0-9_]*"),

    # Operators (multi-char first)
    ("EQEQ",     r"=="),
    ("NEQ",      r"!="),
    ("LE",       r"<="),
    ("GE",       r">="),
    ("AND",      r"&&"),
    ("OR",       r"\|\|"),
    ("NOT",      r"!"),

    ("LT",       r"<"),
    ("GT",       r">"),
    ("PLUS",     r"\+"),
    ("MINUS",    r"-"),
    ("MUL",      r"\*"),
    ("DIV",      r"/"),
    ("MOD",      r"%"),
    ("ASSIGN",   r"="),

    # Punctuation
    ("LPAREN",   r"\("),
    ("RPAREN",   r"\)"),
    ("LBRACE",   r"\{"),
    ("RBRACE",   r"\}"),
    ("COMMA",    r","),
    ("SEMI",     r";"),

    # Whitespace & newline
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t\r]+"),
    ("MISMATCH", r"."),
]

master_regex = "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC)
_master_re = re.compile(master_regex)

def tokenize(code: str):
    tokens = []
    line = 1
    for mo in _master_re.finditer(code):
        kind = mo.lastgroup
        val = mo.group()
        if kind == "NUMBER":
            tokens.append(("NUMBER", val, line))
        elif kind == "STRING":
            tokens.append(("STRING", val[1:-1], line))
        elif kind in {"LET","FOR","IN","SEQ","TO","BY","IF","ELSE","END","PRINT"}:
            tokens.append((kind, val, line))
        elif kind == "ID":
            tokens.append(("ID", val, line))
        elif kind in {"EQEQ","NEQ","LE","GE","LT","GT","PLUS","MINUS","MUL","DIV","MOD","AND","OR","NOT","ASSIGN",
                      "LPAREN","RPAREN","LBRACE","RBRACE","COMMA","SEMI"}:
            tokens.append((kind, val, line))
        elif kind == "NEWLINE":
            line += 1
        elif kind == "SKIP":
            continue
        elif kind == "MISMATCH":
            raise SyntaxError(f"Illegal character {val!r} on line {line}")
    tokens.append(("EOF", "", line))
    return tokens

